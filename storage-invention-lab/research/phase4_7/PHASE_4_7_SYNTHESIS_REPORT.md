# Phase 4.7 — Top-Level Yosys Synthesis Investigation

**Raw Log:** [phase4_7_yosys_top.log](../../hardware/verification/logs/phase4_7_yosys_top.log)

## 1. Status: **BLOCKED** (Honestly Classified — Not Silently Passed)
- **Exact blocker:** Yosys `0.72+165` native `read_verilog -sv` frontend rejects ANSI module-header `import m3d_pkg::*;` syntax (`bank_selector.sv:5: ERROR: syntax error, unexpected TOK_IMPORT`).
- **Missing local converters:** Neither `yosys-slang` (`slang.so`) nor `sv2v` is included in OSS CAD Suite `2027-01-01`.
- **Elevated-privilege rule honored:** No system-wide `sudo apt-get` packages (`build-essential`/`cmake`) were installed without approval.

## 2. Exact Unblocking Plan (Zero RTL Semantics Changes)
1. Install `build-essential` and `cmake` (or prebuilt `sv2v` binary) in WSL2 Ubuntu with approval.
2. Convert SystemVerilog → Verilog-2005 cleanly via `sv2v hardware/rtl/m3d_pkg.sv hardware/rtl/*.sv > /tmp/m3d_synth.v` (or build `yosys-slang`).
3. Run: `yosys -p "read_verilog /tmp/m3d_synth.v; hierarchy -check -top m3d_memory_controller; proc; opt; fsm; opt; memory; opt; stat"`.

## 3. Non-Claim Boundary
Generic Yosys cell counts (such as Phase 4.5's `206` cells for `ecc_secded_dec`) **must never** be interpreted as fabricated silicon area, foundry cell count, or BEOL density.
