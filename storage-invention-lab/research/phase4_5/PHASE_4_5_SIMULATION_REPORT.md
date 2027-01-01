# Phase 4.5 — Native Simulation Report & VCD Waveforms

## 1. Full Top-Level `tb_m3d_top.sv` Status
- **Icarus Verilog 14.0:** Blocked at elaboration by the 2 enum-ternary cast errors in `m3d_memory_controller.sv:179,182` (not silently modified per rules). Log: [iverilog_compile.log](../../hardware/verification/logs/iverilog_compile.log).
- **Verilator 5.055 (`--binary`):** Blocked by the 14 `TIMESCALEMOD` warnings (exit 1 without `-Wno-TIMESCALEMOD`). Log: [verilator_sim.log](../../hardware/verification/logs/verilator_sim.log).
- **Verilator 5.055 (`--cc --exe --build`):** C++ codegen succeeded; blocked by missing WSL2 `make` (`exit 127`). Log: [verilator_cpp_tb.log](../../hardware/verification/logs/verilator_cpp_tb.log).

## 2. Executed Native Simulation (`iverilog -g2012` + `vvp`) — Standalone RTL Submodules
Testbench: [tb_submodules_native.sv](../../hardware/verification/tb_submodules_native.sv)
Log: [iverilog_submodules_sim.log](../../hardware/verification/logs/iverilog_submodules_sim.log)
**VCD Waveform (GTKWave-ready):** [submodules_native.vcd](../../hardware/verification/waveforms/submodules_native.vcd) (`4.3 KB`)

| Test | Verbatim Native `vvp` Output | Result |
| :--- | :--- | :---: |
| Clean SECDED encode→decode | `ECC_CLEAN: sbe=0 dbe=0 match=1` | **PASS** |
| Single-bit error injection (bit 17) | `ECC_1FLIP: sbe=1 dbe=0 data_eq=0` | **DETECTED ONLY** *(see Cross-Validation!)* |
| Double-bit error injection (bits 3, 41) | `ECC_2FLIP: sbe=0 dbe=1` | **PASS** |
| Thermal throttle @ 76 °C | `THERM_76C: thr=1 sd=0` | **PASS** |
| Thermal shutdown @ 88 °C | `THERM_88C: thr=1 sd=1` | **PASS** |
| Thermal hysteresis resume @ 65 °C | `THERM_65C: thr=0 sd=0` | **PASS** |
| Diagnostic telemetry counters | `DIAG: r=1 w=1 sbe=1 dbe=0` | **PASS** |
| Simulation end | `$finish called at 155000 (1ps)` | **PASS** |
