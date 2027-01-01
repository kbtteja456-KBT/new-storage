# Phase 4.8 — Copy–Verify–Commit Remap Architecture (`deck_migration_ctrl.sv`)

## 1. Root Cause Fixed
Phase 4.7 proved that LUT-only remapping (`spare_deck_remap.sv`) caused `POST_REMAP: xxxxxxxxxxxxxxxx` because it redirected logical reads to an uninitialized spare deck.

## 2. State Machine
`ST_MIG_IDLE → ST_MIG_INIT → ST_MIG_COPY → ST_MIG_VERIFY → ST_MIG_COMMIT → ST_MIG_DONE` (plus `ST_MIG_RECOVERY` and `ST_MIG_ERROR`).
- **`ST_MIG_INIT`:** Allocates spare deck in journal (`J_IN_PROGRESS`) without altering active mapping.
- **`ST_MIG_COPY`:** Reads each source word through SECDED decode (scrubbing single-bit errors), writes re-encoded word to spare using lockstep `mem_word_idx`, aborts to `ST_MIG_ERROR` on `mem_dbe` or `mem_wr_err`.
- **`ST_MIG_VERIFY`:** Reads back every word from spare and compares against `copy_buf`; any mismatch aborts safely to `ST_MIG_ERROR`.
- **`ST_MIG_COMMIT`:** Marks journal `J_COMMITTED` and pulses `commit_valid` atomically.
- **Host Isolation:** `host_block = 1` throughout migration/recovery so partially migrated data is never exposed.

## 3. Preventive vs. Physically Failed Deck Distinction
- **Preventive retirement (readable / SBE deck):** 100% data preserved via Copy–Verify–Commit + SBE scrubbing.
- **Unreadable / failed deck (`DBE` during copy):** Copying **cannot** recover lost data without extra redundancy (RAID/erasure coding). Controller aborts to `ST_MIG_ERROR` and preserves the original mapping.
