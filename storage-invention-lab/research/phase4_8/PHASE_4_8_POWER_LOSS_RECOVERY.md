# Phase 4.8 — Power-Loss Recovery & Two-Phase Journal

## 1. Journal Structure (`deck_migration_ctrl.sv`)
- `j_phase`: `J_NONE (0)` | `J_IN_PROGRESS (1)` | `J_COMMITTED (2)`
- `j_src`, `j_dst`: source and destination physical deck identifiers
- `j_progress`: 16-bit word progress counter
- `j_seq`: 16-bit monotonic transaction sequence number
- `j_checksum`: XOR integrity check (`calc_j_chk` with `8'hA5` seed) verified on boot recovery (`journal_crc_ok_out`)

## 2. Recovery Semantics (`ST_MIG_RECOVERY`)
- **Interrupted before commit (`J_IN_PROGRESS` or bad checksum):** Resets journal to `J_NONE`, asserts `recovered_rollback`, leaves original source deck active — **never exposes partial destination data**.
- **Interrupted after commit (`J_COMMITTED` + valid checksum):** Asserts `recovered_committed` and re-emits `commit_valid` to restore the committed destination mapping.

> **Limitation:** RTL simulation models soft reset preserving journal registers; **it does not claim physical non-volatile power-loss safety.** Production silicon requires atomic NV metadata cells and brown-out write-protect capacitors.
