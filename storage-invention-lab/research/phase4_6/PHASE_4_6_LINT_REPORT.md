# Phase 4.6 — Verilator `-Wall` & `slang` Lint Report

**Raw Logs:** [phase4_6_verilator_lint.log](../../hardware/verification/logs/phase4_6_verilator_lint.log), [phase4_6_slang.log](../../hardware/verification/logs/phase4_6_slang.log)
**Rule:** **Zero** `/* verilator lint_off */` pragmas were added.

## 1. Before vs. After Warning Count

| Warning Category | Phase 4.5 | **Phase 4.6** | How Resolved |
| :--- | :---: | :---: | :--- |
| `WIDTHTRUNC` | 5 | **0** ✅ | Added `LOG_DECK_W = $clog2(NUM_DECKS)` (`6`-bit) for 64-entry LUT indexing |
| `WIDTHEXPAND` | 7 | **0** ✅ | Added width-matched `localparam` constants (`NUM_DECKS_W`, `TOTAL_DECKS_W`, `NUM_SPARES_CNT_W`) |
| `PINCONNECTEMPTY` | 1 | **0** ✅ | Wired `.array_bus_wdata(pif_wdata)` directly into `sim_array` writes |
| `UNUSEDPARAM` | 1 | **0** ✅ | Used `CODE_WIDTH` in `m3d_memory_controller.sv` |
| `UNUSEDSIGNAL` | 11 | **6** | Fixed `wl_oh`, `bl_oh`, `sense_data`, `arr_re` by integrating them into the 5D data path |
| **Total Verilator `-Wall`** | **25** | **6** | **76% reduction with zero suppressions** |
| **`slang` IEEE 1800-2023** | 0 *(tb_m3d_top)* | **`0 errors, 0 warnings`** ✅ | Full `tb_m3d_full_regression` passes clean |

## 2. Documented Justification for 6 Remaining `UNUSEDSIGNAL` Warnings
All 6 sit inside the top-level `m3d_memory_controller.sv` behavioral wrapper:
- `latched_req[88]` (`valid` bit latched alongside full struct for clean state debug)
- `global_pillar_addr` (reserved for physical BEOL pillar pad routing interface)
- `wr_done`, `periph_busy` (reserved for multi-cycle asynchronous array handshaking)
- `sel_deck_writes`, `diag_thr` (internal telemetry outputs reserved for future CSR register bank)
