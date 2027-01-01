# Phase 4.5 — Cross-Validation: Native EDA vs. Python RTL-Twin

**Reference:** Phase 4 Python RTL-twin ([rtl_twin_verify.py](../../hardware/verification/rtl_twin_verify.py)) preserved untouched.

## 1. Exact Agreement vs. Discrepancies Found

| Feature | Python RTL-Twin (Phase 4) | Native EDA Tools (Phase 4.5) | Status / Investigation |
| :--- | :--- | :--- | :--- |
| **Clean SECDED encode→decode** | `sbe=0, dbe=0, match=1` | `sbe=0, dbe=0, match=1` (`vvp`) | **MATCH** ✅ |
| **SECDED double-bit detection** | `sbe=0, dbe=1` | `sbe=0, dbe=1` (`vvp`) | **MATCH** ✅ |
| **SECDED single-bit *correction*** | **`data_eq=1` (corrected via bijective H-matrix)** | **`data_eq=0` (`sbe=1` detected, NOT flipped back)** | **REAL DISCREPANCY** ⚠️ — Known Phase 4 placeholder in `ecc_secded_dec.sv` (`data_out = d_in;`); full 64-bit column-syndrome XOR correction gate must be emitted into SV before Phase 5. |
| **Thermal throttle (76 / 88 / 65 °C)** | `(1,0) → (1,1) → (0,0)` | `(1,0) → (1,1) → (0,0)` (`vvp`) | **MATCH** ✅ |
| **Status diagnostic counters** | Increments accurately | `r=1 w=1 sbe=1 dbe=0` (`vvp`) | **MATCH** ✅ |
| **Top-level FSM syntax portability** | N/A | **Icarus 14.0 rejects lines 179 & 182** (`enum` ternary without cast); **Yosys rejects ANSI `import pkg::*;`**; **`slang`/Verilator flag missing `timescale`** | **PORTABILITY GAPS** ⚠️ — Documented cleanly; fix in Phase 4.6/5 cleanup once approved. |

## 2. Recommended Minimal Fixes (Before Starting Phase 5)
1. Replace ternary enum assignments on `m3d_memory_controller.sv:179,182` with explicit `if/else` (fixes Icarus Verilog 14.0).
2. Move `import m3d_pkg::*;` inside module bodies (or use standard Verilog-2005 style) so **Yosys** synthesizes all 14 modules natively.
3. Add `` `timescale 1ns/1ps `` to RTL files (or remove from `tb_m3d_top.sv` / use CLI flag) to silence all 14 `TIMESCALEMOD` errors/warnings in `slang` & Verilator.
4. Emit the **full 64-bit bijective Hamming(72,64) correction gates** into `ecc_secded_enc.sv` and `ecc_secded_dec.sv` so native SV matches the Python twin's `data_eq=1` SBE correction.
5. Install `build-essential` (`make` + `g++`) in WSL2 if full Verilator C++ top-level binary execution is desired.

> **Final Reminder:** Passing native RTL lint, simulation, and generic Yosys synthesis proves **digital hardware design integrity only**—it is **not** physical silicon validation.
