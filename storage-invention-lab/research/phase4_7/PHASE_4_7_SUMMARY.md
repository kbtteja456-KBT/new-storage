# Phase 4.7 — Verification Integrity Summary

**Branch:** `phase4-7-verification-integrity` (from `phase4-6-verification-hardening` at `40b2a87`)
**Portable Gate:** [verify_phase4_7.sh](../../hardware/verification/verify_phase4_7.sh) (zero hardcoded absolute paths)

## 1. Gate & Regression Results

| Check | Status | Verified Result |
| :--- | :---: | :--- |
| **`Verilator_Lint_Wall`** | `PASS_WITH_DOC_WARNINGS` | `0 errors`, `6` documented wrapper warnings (zero suppressions) |
| **`Slang_IEEE1800`** | **`PASS`** | `0 errors, 0 warnings` |
| **`Icarus_Top_Regression`** | **`PASS`** | `22 / 22` self-checking assertions |
| **`Icarus_SECDED_Full`** | **`PASS`** | `133/133` clean, `72/72` SBE, `2,556/2,556` DBE |
| **`SECDED_Math_Ref`** *(no RTL parsing)* | **`PASS`** | `5/5` golden, `72/72` SBE, `2,556/2,556` DBE ([secded_math_reference.py](../../hardware/verification/secded_math_reference.py)) |
| **`Capacity_Audit`** | **`PASS`** | `4×68×16×16×16 = 1,114,112` words (`9.5625 MiB` raw, `8.0000 MiB` payload, **`83.66%`** net efficiency; [phase4_7_capacity_audit.json](../../hardware/verification/phase4_7_capacity_audit.json)) |
| **`Remap_Data_Preservation`** | **`KNOWN_DEFECT`** | LUT-only remap loses pre-remap data (`cafebabe12345678 → xxxxxxxxxxxxxxxx`); see [PHASE_4_7_REMAP_DATA_PRESERVATION.md](PHASE_4_7_REMAP_DATA_PRESERVATION.md) |
| **`Yosys_Top_Synth`** | **`BLOCKED`** | Native frontend rejects ANSI `import pkg::*;`; see [PHASE_4_7_SYNTHESIS_REPORT.md](PHASE_4_7_SYNTHESIS_REPORT.md) |
| **Python `pytest` (all phases)** | **`PASS`** | **`29 / 29` passed in `1.16s`** |

## 2. Scientific Integrity Note
No Phase 5 work or physical silicon claims were made. The remaining 6 Verilator warnings are reserved/diagnostic wrapper signals (`latched_req[88]`, `global_pillar_addr`, `wr_done`, `periph_busy`, `sel_deck_writes`, `diag_thr`).
