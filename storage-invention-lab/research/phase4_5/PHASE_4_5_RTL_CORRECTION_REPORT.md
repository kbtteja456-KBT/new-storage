# Phase 4.5 — RTL Correction Before/After Report

**Date:** 2027-01-01 | **Original raw logs preserved untouched** under `hardware/verification/logs/`.
**Reminder:** Native simulation and generic Yosys cell counts prove **digital RTL correctness only** — **not** physical silicon validation.

---

## 1. Before / After Tool Results

| Check | Before (Phase 4.5 Initial) | After (RTL Corrections) | Log File |
| :--- | :---: | :---: | :--- |
| **`slang` IEEE 1800-2023 (15 files)** | `14 errors, 0 warnings` | **`0 errors, 0 warnings`** ✅ | [slang_check_after.log](../../hardware/verification/logs/slang_check_after.log) |
| **Icarus 14.0 (`tb_m3d_top.sv`)** | `2 elaboration errors` | **PASS** (`writes=1 reads=1 remaps=1 sbe=0 dbe=0`) ✅ | [iverilog_top_sim_after.log](../../hardware/verification/logs/iverilog_top_sim_after.log) |
| **Icarus 14.0 Exhaustive SECDED** | `ECC_1FLIP: data_eq=0` (placeholder) | **`82/82` golden+72-SBE pass, `0 fail`; `103/103` DBE detected, `0 fail`** ✅ | [iverilog_secded_exhaustive_after.log](../../hardware/verification/logs/iverilog_secded_exhaustive_after.log) |
| **Verilator 5.055 `--lint-only -Wall`** | `0 errors, 25 warnings` | `0 errors, 25 warnings` *(unsuppressed)* | [verilator_lint_after.log](../../hardware/verification/logs/verilator_lint_after.log) |
| **Yosys `0.72+165` (`ecc_secded_dec`)** | `13` cells (no corrector) | **`206` real cells** (`64 $eq`, `128 $mux`, `8 $reduce_xor`, etc.) ✅ | [yosys_synth_after.log](../../hardware/verification/logs/yosys_synth_after.log) |
| **Yosys `0.72+165` (top-level)** | `ERROR: unexpected TOK_IMPORT` | **`BLOCKED`** (same Yosys native SV frontend limit; no `slang.so`/`sv2v`) ⚠️ | [yosys_top_check_after.log](../../hardware/verification/logs/yosys_top_check_after.log) |
| **Full Python `pytest` regression** | `24 passed` | **`24 passed in 1.62s`** ✅ | — |

**New VCD waveform:** [secded_exhaustive_after.vcd](../../hardware/verification/waveforms/secded_exhaustive_after.vcd)

---

## 2. Exact Files Modified & Why

| File | Change | Reason |
| :--- | :--- | :--- |
| `hardware/rtl/ecc_secded_enc.sv` | Replaced simplified XOR masks with exact bijective `_H_COLS` masks + `` `timescale 1ns/1ps `` | Bit-exact match with Python RTL-twin 72-bit codewords |
| `hardware/rtl/ecc_secded_dec.sv` | Implemented full **64-bit column-syndrome correction gates** (`data_out = d_in ^ corr_mask`, gated by `err_single && syn != 0`) + `` `timescale 1ns/1ps `` | Eliminates placeholder; guarantees all 64 data + 8 check SBEs correct & DBEs never mis-correct |
| `hardware/rtl/m3d_memory_controller.sv` | Replaced 2 ternary enum assignments (lines 179, 182) with explicit `if/else` + `` `timescale 1ns/1ps `` | Fixes Icarus Verilog 14.0 strict enum-cast elaboration errors |
| Other 11 `hardware/rtl/*.sv` files | Added single line `` `timescale 1ns/1ps `` at line 1 only | Resolves all 14 `slang`/Verilator `TIMESCALEMOD` errors consistently without altering hardware behavior |

---

## 3. Remaining Warnings & Honest Blockers

1. **Verilator `-Wall` (25 warnings, intentionally NOT suppressed):** `WIDTHTRUNC` (5 in `spare_deck_remap.sv`), `WIDTHEXPAND` (7 across `wear_monitor`, `spare_deck_remap`, `pillar_mux`, `m3d_memory_controller`), `PINCONNECTEMPTY` (1), `UNUSEDSIGNAL` (10 wrapper telemetry signals), `UNUSEDPARAM` (`CODE_WIDTH`).
2. **Yosys top-level synthesis:** **Did NOT succeed** because Yosys `0.72+165` built-in `read_verilog -sv` rejects ANSI header `import m3d_pkg::*;` (`bank_selector.sv:5`), and neither `slang.so` nor `sv2v` is bundled in OSS CAD Suite `2027-01-01`. To synthesize the top-level cleanly later, install `yosys-slang` or `sv2v`, or refactor `m3d_pkg` to Verilog-2005 headers in a separate task.
3. **Verilator C++ binary (`--cc --exe --build`):** Still requires WSL2 `build-essential` (`make` + `g++`).
