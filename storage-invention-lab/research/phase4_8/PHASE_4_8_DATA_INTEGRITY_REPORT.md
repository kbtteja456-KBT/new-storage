# Phase 4.8 — Migration Data-Integrity Test Results

**Testbench:** [tb_deck_migration.sv](../../hardware/verification/tb_deck_migration.sv)
**Raw Log:** [phase4_8_migration_tb.log](../../hardware/verification/logs/phase4_8_migration_tb.log)
**Summary:** **`DECK_MIGRATION_SUMMARY: pass=11 fail=0`**

| Assertion | Verified Scenario | Status |
| :--- | :--- | :---: |
| `1a_committed_map_updated` | Mapping switches to spare only after Verify | **PASS** |
| `1b_all_16_words_preserved_after_sbe_scrub` | All 16 words equal source with live SBE scrubbing | **PASS** |
| `1c_journal_committed` | Journal reports `J_COMMITTED` + valid checksum | **PASS** |
| `2_duplicate_remap_rejected` | Already-remapped deck rejected (`mig_error=1`) | **PASS** |
| `3_spare_exhaustion_rejected` | Exhausted spare pool rejected (`mig_error=1`) | **PASS** |
| `4_dbe_aborts_keeps_source_map` | Unreadable source (`DBE`) aborts, preserves source | **PASS** |
| `5_wr_err_aborts_keeps_source_map` | Destination write error aborts, preserves source | **PASS** |
| `6_verify_mismatch_aborts_keeps_source_map` | Verify read-back mismatch aborts, preserves source | **PASS** |
| `7_power_loss_mid_copy_rollback` | Power loss mid-copy rolls back cleanly | **PASS** |
| `8a_pre_loss_committed` | Second migration commits cleanly | **PASS** |
| `8b_power_loss_post_commit_restores_dest` | Power loss post-commit restores destination deck | **PASS** |
