# Phase 4.5 — Native Lint Report (All 14 SystemVerilog Files)

**No RTL files were modified.** All results are verbatim from native tools.

## 1. Verilator 5.055 (`--lint-only -Wall --top-module m3d_memory_controller`)
Log: [verilator_lint.log](../../hardware/verification/logs/verilator_lint.log)

- **Syntax errors:** **0**
- **Missing module definitions:** **0**
- **Port mismatches:** **0**
- **Multiple drivers:** **0**
- **Latch inferences:** **0**
- **Clock/reset issues:** **0**
- **Total `-Wall` warnings:** **25**

| Warning Class | Files Affected | Exact Root Cause | Severity |
| :--- | :--- | :--- | :---: |
| **`WIDTHTRUNC`** | `spare_deck_remap.sv` (lines 25, 27, 28, 37, 38) | `bad_deck`/`req_deck` is 7-bit (`DECK_W` for 64+4 decks), indexing 64-entry `[63:0]` arrays expecting 6-bit index (guarded by `< NUM_DECKS`) | Low (style/lint) |
| **`WIDTHEXPAND`** | `wear_monitor.sv`, `spare_deck_remap.sv`, `pillar_mux.sv`, `m3d_memory_controller.sv` | Comparing 3-bit/7-bit signals against 32-bit `parameter int` constants (`NUM_DECKS`, `NUM_SPARE_DECKS`) | Low (style/lint) |
| **`PINCONNECTEMPTY`** | `m3d_memory_controller.sv:99` | Empty `.array_bus_wdata()` port connection on `u_pif` | Low |
| **`UNUSEDSIGNAL`** | `m3d_memory_controller.sv` (9 signals) | Behavioral wrapper signals not exported externally (`global_pillar_addr`, `wl_oh`, `bl_oh`, `sense_data`, `wr_done`, `periph_busy`, `arr_re`, `sel_deck_writes`, `diag_thr`, `latched_req[88]`) | Info |
| **`UNUSEDPARAM`** | `m3d_pkg.sv:14` | `CODE_WIDTH` defined for clarity, not referenced directly | Info |

## 2. `slang` (Strict IEEE 1800-2023 Check w/ `tb_m3d_top.sv`)
Log: [slang_check.log](../../hardware/verification/logs/slang_check.log)
- **0 syntax/type/port/elaboration errors** across all 15 files (`14 RTL + tb_m3d_top.sv`).
- **14 uniform errors (`TIMESCALEMOD`):** `tb_m3d_top.sv` defines `` `timescale 1ns/1ps `` while the 14 RTL files omit a timescale directive. (Verilator emitted the same 14 `TIMESCALEMOD` warnings during `--binary` build.)

## 3. Icarus Verilog 14.0 (`iverilog -g2012`)
Log: [iverilog_compile.log](../../hardware/verification/logs/iverilog_compile.log)
- **2 real elaboration errors in `m3d_memory_controller.sv`:**
  - Line 179: `next_state = (latched_req.cmd == CMD_READ) ? ST_ECC_CHECK : ST_IDLE;` → `error: This assignment requires an explicit cast.`
  - Line 182: `next_state = throttle_active ? ST_THROTTLE : ST_IDLE;` → `error: This assignment requires an explicit cast.`
- Cause: Strict Icarus Verilog enum-typing rejects ternary expressions assigned directly to `enum ctrl_state_e` without an explicit `ctrl_state_e'(...)` cast or `if/else`.
