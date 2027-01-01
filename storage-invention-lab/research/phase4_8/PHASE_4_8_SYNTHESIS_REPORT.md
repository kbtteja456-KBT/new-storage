# Phase 4.8 — Top-Level Yosys Synthesis Report

**Status:** **`BLOCKED`** (`YOSYS_TOP_EXIT=1`, overall release gate returns **`GATE_EXIT=2`**)
**Raw Log:** [phase4_8_yosys_top.log](../../hardware/verification/logs/phase4_8_yosys_top.log)

- **Blocker:** Yosys `0.72+165` native `read_verilog -sv` rejects ANSI header `import m3d_pkg::*;` (`bank_selector.sv:5`), and neither `sv2v` nor `yosys-slang` (`slang.so`) is installed locally.
- **No RTL semantics were altered** to fake a synthesis pass, and no unapproved `sudo` packages were installed.
- **Unblocking step:** Install `sv2v` or build `yosys-slang` in WSL2 Ubuntu (requires `build-essential`/`cmake`), convert `hardware/rtl/*.sv` → Verilog-2005, and run `yosys` hierarchy/proc/fsm/memory/stat.
- **Non-claim:** Generic synthesis cell counts are **not** physical silicon area or BEOL density.
