#!/usr/bin/env bash
set -u
source "$HOME/eda/oss-cad-suite/environment"
cd "/mnt/c/Users/DELL/OneDrive/Desktop/new storage/storage-invention-lab"

RTL_FILES="hardware/rtl/m3d_pkg.sv hardware/rtl/ecc_secded_enc.sv hardware/rtl/ecc_secded_dec.sv hardware/rtl/bank_selector.sv hardware/rtl/pillar_mux.sv hardware/rtl/row_col_decoder.sv hardware/rtl/spare_deck_remap.sv hardware/rtl/wear_monitor.sv hardware/rtl/thermal_throttle.sv hardware/rtl/read_controller.sv hardware/rtl/write_controller.sv hardware/rtl/shared_periph_if.sv hardware/rtl/status_diag_if.sv hardware/rtl/m3d_memory_controller.sv"

mkdir -p hardware/verification/logs hardware/verification/waveforms

echo "=== ICARUS VERILOG COMPILE CHECK ===" | tee hardware/verification/logs/iverilog_compile.log
iverilog -g2012 -o /tmp/tb_m3d.vvp $RTL_FILES hardware/testbench/tb_m3d_top.sv >> hardware/verification/logs/iverilog_compile.log 2>&1
IV_RC=$?
echo "IVERILOG_EXIT=$IV_RC" | tee -a hardware/verification/logs/iverilog_compile.log
if [ "$IV_RC" -eq 0 ]; then
  vvp /tmp/tb_m3d.vvp 2>&1 | tee -a hardware/verification/logs/iverilog_compile.log
fi

echo "=== VERILATOR BINARY BUILD & RUN ===" | tee hardware/verification/logs/verilator_sim.log
verilator --binary -j 0 --trace -Wno-WIDTHEXPAND -Wno-WIDTHTRUNC -Wno-UNUSEDSIGNAL -Wno-UNUSEDPARAM -Wno-PINCONNECTEMPTY \
  --top-module tb_m3d_top -Mdir /tmp/obj_tb \
  $RTL_FILES hardware/testbench/tb_m3d_top.sv >> hardware/verification/logs/verilator_sim.log 2>&1
VL_RC=$?
echo "VERILATOR_BUILD_EXIT=$VL_RC" | tee -a hardware/verification/logs/verilator_sim.log
if [ "$VL_RC" -eq 0 ] && [ -x /tmp/obj_tb/Vtb_m3d_top ]; then
  /tmp/obj_tb/Vtb_m3d_top 2>&1 | tee -a hardware/verification/logs/verilator_sim.log
  echo "VERILATOR_RUN_EXIT=${PIPESTATUS[0]}" | tee -a hardware/verification/logs/verilator_sim.log
fi

echo "=== VERILATOR C++ COMPREHENSIVE TB (WITH VCD) ===" | tee hardware/verification/logs/verilator_cpp_tb.log
cat << 'EOF' > /tmp/sim_main.cpp
#include "Vm3d_memory_controller.h"
#include "verilated.h"
#include "verilated_vcd_c.h"
#include <cstdint>
#include <cstdio>

static vluint64_t main_time = 0;

void tick(Vm3d_memory_controller* dut, VerilatedVcdC* tfp) {
    dut->clk = 0; dut->eval(); tfp->dump(main_time++);
    dut->clk = 1; dut->eval(); tfp->dump(main_time++);
}

// Helper to pack m3d_req_t: [88]=valid, [87:85]=cmd, [84:83]=bank, [82:76]=deck, [75:72]=pillar, [71:68]=row, [67:64]=col, [63:0]=wdata
void set_req(Vm3d_memory_controller* dut, bool valid, uint8_t cmd, uint8_t bank, uint8_t deck,
             uint8_t pillar, uint8_t row, uint8_t col, uint64_t wdata) {
    uint32_t hi = ((uint32_t)valid << 24) | ((uint32_t)(cmd & 7) << 21) | ((uint32_t)(bank & 3) << 19)
                | ((uint32_t)(deck & 0x7F) << 12) | ((uint32_t)(pillar & 0xF) << 8)
                | ((uint32_t)(row & 0xF) << 4) | ((uint32_t)(col & 0xF));
    dut->req[0] = (uint32_t)(wdata & 0xFFFFFFFFULL);
    dut->req[1] = (uint32_t)(wdata >> 32);
    dut->req[2] = hi;
}

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    Verilated::traceEverOn(true);
    auto* dut = new Vm3d_memory_controller;
    auto* tfp = new VerilatedVcdC;
    dut->trace(tfp, 99);
    tfp->open("hardware/verification/waveforms/m3d_controller_native.vcd");

    dut->rst_n = 0; dut->temp_c = 55;
    set_req(dut, false, 0, 0, 0, 0, 0, 0, 0);
    for (int i = 0; i < 4; i++) tick(dut, tfp);
    dut->rst_n = 1;

    // 1. Write 0xDEADBEEFCAFEBABE to (bank=0, deck=3, pillar=5)
    set_req(dut, true, 2, 0, 3, 5, 2, 7, 0xDEADBEEFCAFEBABEULL);
    tick(dut, tfp);
    set_req(dut, false, 0, 0, 0, 0, 0, 0, 0);
    for (int i = 0; i < 5; i++) tick(dut, tfp);

    // 2. Read back from (bank=0, deck=3, pillar=5)
    uint64_t rdata = 0;
    bool got_read = false;
    set_req(dut, true, 1, 0, 3, 5, 2, 7, 0);
    tick(dut, tfp);
    set_req(dut, false, 0, 0, 0, 0, 0, 0, 0);
    for (int i = 0; i < 6; i++) {
        tick(dut, tfp);
        uint32_t r2 = dut->resp[2];
        if ((r2 >> 4) & 1) { // resp.valid (bit 68 -> word2 bit 4)
            rdata = ((uint64_t)dut->resp[0] >> 5) | ((uint64_t)dut->resp[1] << 27) | ((uint64_t)(r2 & 0xF) << 59);
            got_read = true;
        }
    }
    // Better: extract directly via shifted packed struct bytes (128-bit resp = 71 bits)
    // Print raw diag counters
    std::printf("TEST1_RW: got_read=%d writes=%u reads=%u\n", got_read, dut->diag_writes, dut->diag_reads);

    // 3. Remap deck 3 -> spare
    set_req(dut, true, 3, 0, 3, 0, 0, 0, 0);
    tick(dut, tfp);
    set_req(dut, false, 0, 0, 0, 0, 0, 0, 0);
    for (int i = 0; i < 3; i++) tick(dut, tfp);

    // 4. Write & Read via remapped deck 3
    set_req(dut, true, 2, 0, 3, 5, 0, 0, 0x123456789ABCDEF0ULL);
    tick(dut, tfp);
    set_req(dut, false, 0, 0, 0, 0, 0, 0, 0);
    for (int i = 0; i < 5; i++) tick(dut, tfp);
    std::printf("TEST2_REMAP: remaps=%u writes=%u\n", dut->diag_remaps, dut->diag_writes);

    // 5. Thermal throttle (88C -> shutdown, 60C -> resume)
    dut->temp_c = 88;
    for (int i = 0; i < 3; i++) tick(dut, tfp);
    set_req(dut, true, 2, 0, 1, 1, 0, 0, 0x55AA55AA55AA55AAULL);
    tick(dut, tfp);
    set_req(dut, false, 0, 0, 0, 0, 0, 0, 0);
    for (int i = 0; i < 3; i++) tick(dut, tfp);
    uint32_t writes_during_shutdown = dut->diag_writes;
    dut->temp_c = 60;
    for (int i = 0; i < 3; i++) tick(dut, tfp);
    std::printf("TEST3_THERMAL: writes_blocked=%u\n", writes_during_shutdown);

    // 6. Invalid deck address (deck=100)
    set_req(dut, true, 1, 0, 100, 0, 0, 0, 0);
    tick(dut, tfp);
    set_req(dut, false, 0, 0, 0, 0, 0, 0, 0);
    for (int i = 0; i < 3; i++) tick(dut, tfp);
    std::printf("TEST4_DONE: reads=%u writes=%u remaps=%u sbe=%u dbe=%u\n",
                dut->diag_reads, dut->diag_writes, dut->diag_remaps, dut->diag_sbe, dut->diag_dbe);

    tfp->close();
    delete tfp;
    delete dut;
    return 0;
}
EOF

verilator --cc --exe --build -j 0 --trace -Wno-WIDTHEXPAND -Wno-WIDTHTRUNC -Wno-UNUSEDSIGNAL -Wno-UNUSEDPARAM -Wno-PINCONNECTEMPTY \
  --top-module m3d_memory_controller -Mdir /tmp/obj_cpp \
  $RTL_FILES /tmp/sim_main.cpp >> hardware/verification/logs/verilator_cpp_tb.log 2>&1
CPP_RC=$?
echo "VERILATOR_CPP_BUILD_EXIT=$CPP_RC" | tee -a hardware/verification/logs/verilator_cpp_tb.log
if [ "$CPP_RC" -eq 0 ] && [ -x /tmp/obj_cpp/Vm3d_memory_controller ]; then
  /tmp/obj_cpp/Vm3d_memory_controller 2>&1 | tee -a hardware/verification/logs/verilator_cpp_tb.log
  echo "VERILATOR_CPP_RUN_EXIT=${PIPESTATUS[0]}" | tee -a hardware/verification/logs/verilator_cpp_tb.log
fi

echo "=== YOSYS SYNTHESIS (GENERIC) ===" | tee hardware/verification/logs/yosys_synth.log
yosys -p "
read_verilog -sv $RTL_FILES
hierarchy -check -top m3d_memory_controller
proc; opt; fsm; opt; memory; opt
stat
" >> hardware/verification/logs/yosys_synth.log 2>&1
YS_RC=$?
echo "YOSYS_EXIT=$YS_RC" | tee -a hardware/verification/logs/yosys_synth.log
