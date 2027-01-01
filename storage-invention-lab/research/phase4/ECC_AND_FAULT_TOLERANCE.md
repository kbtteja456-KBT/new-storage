# ECC & Fault-Tolerance Design

## 1. SECDED Hamming(72,64) Error Protection
- **Codeword:** 64 user data bits + 7 Hamming parity bits + 1 overall parity bit = **72 bits** (**11.11% raw parity overhead**).
- **Single-Bit Error (SBE):** Automatically corrected on read; increments `diag_sbe`.
- **Double-Bit Error (DBE):** Detected as uncorrectable; increments `diag_dbe` and asserts `resp.err_double`.
- **Implementation note:** The executed Python RTL-twin ([rtl_twin_verify.py](../../hardware/verification/rtl_twin_verify.py)) implements the **exact bijective odd-weight column H-matrix** and passed full SBE-correction & DBE-detection injection tests. The SystemVerilog `ecc_secded_dec.sv` file includes the parity/syndrome skeleton and flags insertion of the generated 64-bit column-syndrome correction gate netlist prior to tape-out synthesis.

## 2. Fault-Tolerance Layers
1. **Spare-Deck Remapping (`spare_deck_remap.sv`):** Maps failing logical decks to redundant physical BEOL decks (`NUM_SPARE_DECKS = 4` for 64 decks; `6.25%` overhead) and asserts `spare_exhausted` if all spares are consumed.
2. **Per-Deck Wear Monitoring (`wear_monitor.sv`):** Tracks write counts per physical deck and asserts `wear_warn` past threshold (`100,000` default) to trigger wear leveling/remapping.
3. **Thermal Throttling (`thermal_throttle.sv`):** Hysteresis FSM throttles at **≥75 °C**, inhibits writes at **≥85 °C**, and resumes at **≤68 °C**.
4. **Comparison to Phase 3 Overhead:** SECDED (`11.11%`) + spare decks (`6.25%`) aligns closely with Phase 3's `defect_redundancy (6%)` + `ECC/OP` assumptions; for harsh worst-case corners (`RBER > 10⁻³`), upgrade to stronger **BCH/LDPC** (e.g., 512B/4KB codeword) to keep UBER < 10⁻¹⁵.
