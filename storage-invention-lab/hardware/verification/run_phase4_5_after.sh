#!/usr/bin/env bash
set -u
source "$HOME/eda/oss-cad-suite/environment"
cd "/mnt/c/Users/DELL/OneDrive/Desktop/new storage/storage-invention-lab"

RTL_FILES="hardware/rtl/m3d_pkg.sv hardware/rtl/ecc_secded_enc.sv hardware/rtl/ecc_secded_dec.sv hardware/rtl/bank_selector.sv hardware/rtl/pillar_mux.sv hardware/rtl/row_col_decoder.sv hardware/rtl/spare_deck_remap.sv hardware/rtl/wear_monitor.sv hardware/rtl/thermal_throttle.sv hardware/rtl/read_controller.sv hardware/rtl/write_controller.sv hardware/rtl/shared_periph_if.sv hardware/rtl/status_diag_if.sv hardware/rtl/m3d_memory_controller.sv"

echo "=== 1. VERILATOR LINT (AFTER) ===" | tee hardware/verification/logs/verilator_lint_after.log
verilator --lint-only -Wall --top-module m3d_memory_controller $RTL_FILES >> hardware/verification/logs/verilator_lint_after.log 2>&1
echo "VERILATOR_LINT_EXIT=$?" | tee -a hardware/verification/logs/verilator_lint_after.log

echo "=== 2. SLANG IEEE 1800-2023 CHECK (AFTER) ===" | tee hardware/verification/logs/slang_check_after.log
slang --top tb_m3d_top $RTL_FILES hardware/testbench/tb_m3d_top.sv >> hardware/verification/logs/slang_check_after.log 2>&1
echo "SLANG_EXIT=$?" | tee -a hardware/verification/logs/slang_check_after.log

echo "=== 3. ICARUS FULL TOP-LEVEL tb_m3d_top.sv (AFTER) ===" | tee hardware/verification/logs/iverilog_top_sim_after.log
iverilog -g2012 -o /tmp/tb_m3d_after.vvp $RTL_FILES hardware/testbench/tb_m3d_top.sv >> hardware/verification/logs/iverilog_top_sim_after.log 2>&1
IV_TOP_RC=$?
echo "IVERILOG_TOP_COMPILE_EXIT=$IV_TOP_RC" | tee -a hardware/verification/logs/iverilog_top_sim_after.log
if [ "$IV_TOP_RC" -eq 0 ]; then
  vvp /tmp/tb_m3d_after.vvp >> hardware/verification/logs/iverilog_top_sim_after.log 2>&1
  echo "IVERILOG_TOP_RUN_EXIT=${PIPESTATUS[0]}" | tee -a hardware/verification/logs/iverilog_top_sim_after.log
fi

echo "=== 4. ICARUS EXHAUSTIVE SECDED 72/72 SBE + DBE (AFTER) ===" | tee hardware/verification/logs/iverilog_secded_exhaustive_after.log
iverilog -g2012 -o /tmp/tb_secded.vvp hardware/rtl/ecc_secded_enc.sv hardware/rtl/ecc_secded_dec.sv hardware/verification/tb_secded_exhaustive.sv >> hardware/verification/logs/iverilog_secded_exhaustive_after.log 2>&1
IV_ECC_RC=$?
echo "IVERILOG_ECC_COMPILE_EXIT=$IV_ECC_RC" | tee -a hardware/verification/logs/iverilog_secded_exhaustive_after.log
if [ "$IV_ECC_RC" -eq 0 ]; then
  vvp /tmp/tb_secded.vvp >> hardware/verification/logs/iverilog_secded_exhaustive_after.log 2>&1
  echo "IVERILOG_ECC_RUN_EXIT=${PIPESTATUS[0]}" | tee -a hardware/verification/logs/iverilog_secded_exhaustive_after.log
fi

echo "=== 5. YOSYS SUBMODULES + TOP CHECK (AFTER) ===" | tee hardware/verification/logs/yosys_synth_after.log
yosys -p "
read_verilog -sv hardware/rtl/ecc_secded_enc.sv hardware/rtl/ecc_secded_dec.sv hardware/rtl/thermal_throttle.sv hardware/rtl/status_diag_if.sv
hierarchy -check
proc; opt; fsm; opt
stat
" >> hardware/verification/logs/yosys_synth_after.log 2>&1
echo "YOSYS_SUBMODULES_EXIT=$?" | tee -a hardware/verification/logs/yosys_synth_after.log
yosys -p "
read_verilog -sv $RTL_FILES
hierarchy -check -top m3d_memory_controller
" >> hardware/verification/logs/yosys_top_check_after.log 2>&1
echo "YOSYS_TOP_EXIT=$?" | tee -a hardware/verification/logs/yosys_top_check_after.log
