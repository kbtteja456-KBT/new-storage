# Phase 4.6 — Yosys Synthesis Investigation Report

**Raw Log:** [phase4_6_yosys_top.log](../../hardware/verification/logs/phase4_6_yosys_top.log)

## 1. Current Status: Top-Level Synthesis **REMAINS BLOCKED** (Honest Report)
- **Exact error:** `hardware/rtl/bank_selector.sv:5: ERROR: syntax error, unexpected TOK_IMPORT, expecting '#' or '(' or ';'`
- **Root cause:** Yosys `0.72+165` built-in `read_verilog -sv` frontend does not parse ANSI module-header `import m3d_pkg::*;` syntax, and neither the `yosys-slang` plugin (`slang.so`) nor `sv2v` is installed in the local OSS CAD Suite `2027-01-01` bundle.
- **Standalone submodules** (`ecc_secded_enc`, `ecc_secded_dec` w/ `206` cells, `thermal_throttle`, `status_diag_if`) remain cleanly synthesizable.

## 2. Reproducible Setup Plan to Unblock Top-Level Synthesis (Requires Approval)
1. **Preferred (Zero RTL changes):** Build or install `yosys-slang` (`https://github.com/povik/yosys-slang`) or `sv2v` (`https://github.com/zachjs/sv2v`) inside WSL2 Ubuntu (requires `build-essential`/`cmake` via `sudo apt-get`).
2. **Command once installed:**
   ```bash
   sv2v hardware/rtl/m3d_pkg.sv hardware/rtl/*.sv > /tmp/m3d_synth.v
   yosys -p "read_verilog /tmp/m3d_synth.v; hierarchy -check -top m3d_memory_controller; proc; opt; fsm; opt; memory; opt; stat"
   ```
3. **Rule honored:** We did **not** flatten, gut, or alter the RTL architecture just to claim a fake top-level synthesis pass.
