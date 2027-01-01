# Phase 4.6 — Independent SECDED(72,64) Verification Report

**Independent Reference:** [secded_reference_independent.py](../../hardware/verification/secded_reference_independent.py) (parses the 7 hex parity masks verbatim from `ecc_secded_enc.sv`; does **not** import `rtl_twin_verify.py`).
**Test Suites:** [test_secded_full.py](../../hardware/verification/test_secded_full.py) & [tb_secded_full_exhaustive.sv](../../hardware/verification/tb_secded_full_exhaustive.sv)
**Raw Log:** [phase4_6_secded_2556.log](../../hardware/verification/logs/phase4_6_secded_2556.log)

## 1. Parity-Check Matrix Audit
- **Unique nonzero data-bit columns:** `64 / 64` (bits `0..63`)
- **Unique weight-1 check-bit columns:** `7 / 7` (bits `64..70`)
- **Data–check collisions:** `0`
- **Overall parity bit:** `bit 71`
- **Documented odd-weight note (`D5`):** Columns `56..63` use weight-2 patterns (`0x03`–`0x12`) rather than pure odd-weight Hsiao columns. Because `overall_err` detects all even-weight 2-bit errors and all 72 columns remain unique, **every single one of the `C(72, 2) = 2,556` double-bit error pairs is still uniquely detected**.

## 2. Exact Executed Coverage (Native Icarus Verilog 14.0 + Independent Python)

| Case Class | Count Executed | Passed | Failed | Result |
| :--- | :---: | :---: | :---: | :---: |
| Golden Python-vs-SV codeword vectors | 5 | 5 | 0 | **PASS** |
| Clean walking-one (`64`) + walking-zero (`64`) | 128 | 128 | 0 | **PASS** |
| **All single-bit errors (64 data + 7 check + 1 overall)** | **72** | **72** | **0** | **PASS** |
| **All double-bit error pairs `C(72, 2)`** | **2,556** | **2,556** | **0** | **PASS** |

Native summary output:
`SECDED_FULL_SUMMARY: clean=133/133 sbe=72/72 dbe=2556/2556 fail=0`

## 3. Triple-Bit Error Limitation (Explicitly Tested)
Ordinary SECDED(72,64) **cannot** reliably detect or correct 3+ bit errors: any 3-bit error produces odd parity (`sbe=1, dbe=0`) and aliases to a wrong correction. Confirmed empirically in `test_triple_bit_limitation_documented` (200 sampled 3-bit errors). For high-BER operating regimes, upgrade to BCH/LDPC.
