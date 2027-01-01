# Phase 4.6 — Top-Level Controller Verification Report

**Testbench:** [tb_m3d_full_regression.sv](../../hardware/testbench/tb_m3d_full_regression.sv)
**Raw Log:** [phase4_6_iverilog_full.log](../../hardware/verification/logs/phase4_6_iverilog_full.log)

## 1. Critical Defects Fixed Before Re-Verification
1. **D1 — Full 5D Addressing Implemented:** Replaced 3D `sim_array[bank][deck][pillar]` with full 5D `sim_array[bank][phys_deck][pillar][row][col]` (`4 × 68 × 16 × 16 × 16 = 1,114,112` 72-bit SECDED words) gated by decoded one-hot `wl_oh`/`bl_oh` (`row_col_valid`).
2. **Read-Latch Pipeline Bug Fixed:** `u_dec` previously read the combinational `dec_code_in` wire gated off during `ST_ECC_CHECK`. Added `latched_read_code <= sense_data;` on `arr_re` during `ST_ARRAY_OP` so `u_dec` decodes the actual stored codeword in `ST_ECC_CHECK`.
3. **Scalar Fault Injection for `slang` + `Icarus`:** Switched testbench fault injection to `force dut.dec_code_in` (IEEE 1800-2023 legal) so both `slang` (`0 errors, 0 warnings`) and `Icarus 14.0` pass cleanly.
4. **D2 — `bank_selector.sv` Scope:** Left the single-request `m3d_req_t req` port contract intact (documented limitation: top-level serves 1 request at a time), and verified `bank_selector.sv` standalone inside the regression testbench.

## 2. Self-Checking Assertion Results (`22 / 22 PASS, 0 FAIL`)

| # | Assertion | Verified Behavior |
| :---: | :--- | :--- |
| 1 | `1_basic_rw_exact` | Exact 64-bit round-trip payload match |
| 2–3 | `2a_row_3_preserved`, `2b_row_5_exact` | Different rows never overwrite |
| 4–5 | `3a_col_4_preserved`, `3b_col_9_exact` | Different columns never overwrite |
| 6–7 | `4a_bank_0_intact`, `4b_bank_2_exact` | Independent banks |
| 8–9 | `5a_deck_1_intact`, `5b_deck_7_exact` | Independent decks |
| 10–12 | `6a_repeated_remap_no_dup_spare`, `6b_rw_after_remap`, `6c_spare_exhausted_asserted` | Spare-deck LUT & exhaustion |
| 13 | `7_invalid_deck_rejected` | `deck=100` sets `resp.err_invalid` |
| 14–16 | `8a_throttle_76C`, `8b_shutdown_blocks_write`, `8c_cooling_resumes` | Thermal hysteresis & write inhibit |
| 17 | `9_secded_sbe_corrected_in_ctrl` | In-controller SBE corrected to exact payload |
| 18 | `10_secded_dbe_detected_in_ctrl` | In-controller DBE flagged cleanly |
| 19–20 | `11a_diag_cleared_on_reset`, `11b_nv_data_survives_reset` | Non-volatile retention across reset |
| 21–22 | `12a_bank_arb_conflict`, `12b_bank_arb_single` | Concurrent multi-bank arbitration |
