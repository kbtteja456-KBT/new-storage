#!/usr/bin/env bash
set -u
source "$HOME/eda/oss-cad-suite/environment"
cd "/mnt/c/Users/DELL/OneDrive/Desktop/new storage/storage-invention-lab"

RTL_FILES="hardware/rtl/m3d_pkg.sv hardware/rtl/ecc_secded_enc.sv hardware/rtl/ecc_secded_dec.sv hardware/rtl/bank_selector.sv hardware/rtl/pillar_mux.sv hardware/rtl/row_col_decoder.sv hardware/rtl/spare_deck_remap.sv hardware/rtl/wear_monitor.sv hardware/rtl/thermal_throttle.sv hardware/rtl/read_controller.sv hardware/rtl/write_controller.sv hardware/rtl/shared_periph_if.sv hardware/rtl/status_diag_if.sv hardware/rtl/m3d_memory_controller.sv"

FAILS=0

echo "=== 1. VERILATOR LINT -Wall (PHASE 4.6) ===" | tee hardware/verification/logs/phase4_6_verilator_lint.log
verilator --lint-only -Wall --top-module m3d_memory_controller $RTL_FILES >> hardware/verification/logs/phase4_6_verilator_lint.log 2>&1
VL_RC=$?
echo "VERILATOR_EXIT=$VL_RC" | tee -a hardware/verification/logs/phase4_6_verilator_lint.log

echo "=== 2. SLANG IEEE 1800-2023 CHECK (PHASE 4.6) ===" | tee hardware/verification/logs/phase4_6_slang.log
slang --top tb_m3d_full_regression $RTL_FILES hardware/testbench/tb_m3d_full_regression.sv >> hardware/verification/logs/phase4_6_slang.log 2>&1
SL_RC=$?
echo "SLANG_EXIT=$SL_RC" | tee -a hardware/verification/logs/phase4_6_slang.log
[ "$SL_RC" -ne 0 ] && FAILS=$((FAILS+1))

echo "=== 3. ICARUS FULL SELF-CHECKING REGRESSION (PHASE 4.6) ===" | tee hardware/verification/logs/phase4_6_iverilog_full.log
iverilog -g2012 -o /tmp/tb_full_reg.vvp $RTL_FILES hardware/testbench/tb_m3d_full_regression.sv >> hardware/verification/logs/phase4_6_iverilog_full.log 2>&1
IV_C=$?
if [ "$IV_C" -eq 0 ]; then
  vvp /tmp/tb_full_reg.vvp >> hardware/verification/logs/phase4_6_iverilog_full.log 2>&1
  IV_R=${PIPESTATUS[0]}
else
  IV_R=$IV_C
fi
echo "ICARUS_FULL_EXIT=$IV_R" | tee -a hardware/verification/logs/phase4_6_iverilog_full.log
[ "$IV_R" -ne 0 ] && FAILS=$((FAILS+1))

echo "=== 4. ICARUS SECDED ALL 72 SBE + ALL 2,556 DBE ===" | tee hardware/verification/logs/phase4_6_secded_2556.log
iverilog -g2012 -o /tmp/tb_secded_2556.vvp hardware/rtl/ecc_secded_enc.sv hardware/rtl/ecc_secded_dec.sv hardware/verification/tb_secded_full_exhaustive.sv >> hardware/verification/logs/phase4_6_secded_2556.log 2>&1
SC_C=$?
if [ "$SC_C" -eq 0 ]; then
  vvp /tmp/tb_secded_2556.vvp >> hardware/verification/logs/phase4_6_secded_2556.log 2>&1
  SC_R=${PIPESTATUS[0]}
else
  SC_R=$SC_C
fi
echo "ICARUS_SECDED_EXIT=$SC_R" | tee -a hardware/verification/logs/phase4_6_secded_2556.log
[ "$SC_R" -ne 0 ] && FAILS=$((FAILS+1))

echo "=== 5. YOSYS SUBMODULES & TOP CHECK ===" | tee hardware/verification/logs/phase4_6_yosys_top.log
yosys -p "read_verilog -sv $RTL_FILES; hierarchy -check -top m3d_memory_controller" >> hardware/verification/logs/phase4_6_yosys_top.log 2>&1
YS_TOP_RC=$?
echo "YOSYS_TOP_EXIT=$YS_TOP_RC (documented blocker if nonzero)" | tee -a hardware/verification/logs/phase4_6_yosys_top.log

echo "PHASE_4_6_HARD_FAILS=$FAILS"
exit $FAILS
