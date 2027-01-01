# Phase 4.6 — Initial Independent Repository Audit

**Branch:** `phase4-6-verification-hardening` (branched from `main` at `86995a32bef9c8bd24cfbe95656ebcaaa09af9a2`)
**Audit Date:** 2027-01-01
**Rule:** Written **prior to any Phase 4.6 RTL edits**. All historical Phase 1–4.5 reports and logs remain preserved untouched.

---

## 1. Existing Architecture & Module Connections

`m3d_memory_controller.sv` instantiates 11 of the 12 submodules in `hardware/rtl/`:
- Instantiated: `ecc_secded_enc`, `ecc_secded_dec`, `spare_deck_remap`, `pillar_mux`, `row_col_decoder`, `write_controller`, `read_controller`, `shared_periph_if`, `wear_monitor`, `thermal_throttle`, `status_diag_if`.
- **NOT instantiated:** **`bank_selector.sv`** (orphan module; top-level accepts only a single `m3d_req_t req`).

## 2. Verified Baseline Test Results (at `86995a3`)

| Check | Reported Baseline | Independently Verified? |
| :--- | :--- | :--- |
| `slang` IEEE 1800-2023 (15 files) | `0 errors, 0 warnings` | Logged in `slang_check_after.log` |
| Icarus 14.0 (`tb_m3d_top.sv`) | Exit 0 (`writes=1 reads=1 remaps=1`) | **Weak test** — prints counters only, **no data-comparison assertions** |
| Icarus 14.0 (`tb_secded_exhaustive.sv`) | `82/82` golden+72-SBE; `103` DBE pairs | **Misnamed "exhaustive"** — tests only **103 of C(72,2) = 2,556** DBE pairs (4.0%)! |
| Verilator 5.055 `--lint-only -Wall` | `0 errors`, **25 warnings** | Logged in `verilator_lint_after.log` |
| Yosys `0.72+165` | Submodules synthesized; top-level **BLOCKED** | `bank_selector.sv:5` `unexpected TOK_IMPORT` |
| Python `pytest` | `24 passed` | Verified in Phase 4.5 |

## 3. Defects & Architectural Gaps Discovered by Source Inspection

| ID | Severity | File / Line | Defect |
| :--- | :---: | :--- | :--- |
| **D1** | **HIGH** | `m3d_memory_controller.sv:42,88,153` | **Row & Column Addressing Missing:** `sim_array` is indexed only by `[bank][phys_deck][pillar]`. `row_col_decoder` outputs `wl_oh`/`bl_oh` are unused, so different rows/columns at the same pillar **silently overwrite one another**. |
| **D2** | **HIGH** | `m3d_memory_controller.sv` | **Bank Arbitration Missing:** `bank_selector.sv` is never instantiated. Top-level supports only 1 request (`m3d_req_t`), not concurrent multi-bank requests. |
| **D3** | **MEDIUM** | `tb_m3d_top.sv` | **No Self-Checking Assertions:** Testbench never compares `resp.rdata` against written payload, never checks `resp.err_invalid` or `resp.remapped`, and always reaches `$finish`. |
| **D4** | **MEDIUM** | `tb_secded_exhaustive.sv` | **Incomplete DBE Coverage:** Only tests `103 / 2,556` possible double-bit pairs. |
| **D5** | **LOW** | `ecc_secded_dec.sv` / `_H_COLS` | **Even-weight columns `56..63`:** Code uses weight-2 columns (`0x03`–`0x12`) after exhausting weight-3 and weight-5 columns instead of a pure odd-weight Hsiao code. Needs full 2,556-pair proof of zero collisions and explicit 3-bit-error caveat. |
| **D6** | **LOW** | `spare_deck_remap.sv`, `wear_monitor.sv`, `pillar_mux.sv`, `m3d_memory_controller.sv` | **25 Verilator `-Wall` warnings:** 7-bit `DECK_W` indexing 64-entry arrays (`WIDTHTRUNC`), 32-bit parameter comparisons (`WIDTHEXPAND`), empty port `.array_bus_wdata()` (`PINCONNECTEMPTY`), 10 unused signals (`UNUSEDSIGNAL`), 1 unused param (`CODE_WIDTH`). |
| **D7** | **MEDIUM** | `m3d_memory_controller.sv` / Yosys | **Synthesis Blocker:** Yosys native `read_verilog -sv` rejects ANSI header `import m3d_pkg::*;`; `slang.so` and `sv2v` are absent locally. |
| **D8** | **INFO** | `spare_deck_remap.sv` | **No Data Migration on Remap:** Remapping points future reads/writes to a blank spare deck; data migration must be handled by controller/host firmware before declaring a deck retired. |

## 4. Scientific Boundaries (Explicit Non-Claims)
This audit addresses **digital RTL correctness only**. It does **not** prove physical fabrication yield, 64–80 BEOL deck manufacturability, 4,412.6 GB experimental smartphone capacity, retention/endurance in silicon, or patent novelty/FTO.
