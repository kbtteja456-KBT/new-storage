# Phase 4.7 — Spare-Deck Data Preservation Audit

**Testbench:** [tb_remap_data_preservation.sv](../../hardware/verification/tb_remap_data_preservation.sv)
**Raw Log:** [phase4_7_remap_preservation.log](../../hardware/verification/logs/phase4_7_remap_preservation.log)

## 1. Confirmed Defect: LUT-Only Remapping Loses Existing Data
Verbatim native Icarus Verilog `vvp` output:
```text
PRE_REMAP:  data=cafebabe12345678 remapped=0 (expect CAFEBABE12345678, remapped=0)
POST_REMAP: data=xxxxxxxxxxxxxxxx remapped=1 (data_preserved=0)
REMAP_PRESERVATION_RESULT: DEFECT_CONFIRMED_DATA_LOST_ON_LUT_ONLY_REMAP
```

- **Root Cause:** `spare_deck_remap.sv` updates `remap_lut[bad_deck] <= NUM_DECKS + spares_used` atomically **without copying existing words** from the retiring physical deck to the allocated spare physical deck. Reading the same logical address afterward accesses uninitialized spare storage (`X` in simulation).
- **Severity:** **HIGH** for live wear-leveling / preventive deck retirement. (Acceptable only when retiring a *dead/blank* deck at factory test or when host FTL migrates data before issuing `CMD_REMAP`.)

## 2. Proposed Migration Architecture (Copy-Verify-Commit FSM)
Do **not** pretend a LUT update migrates data. Before retiring a live deck, a production controller must implement:
1. **`ST_MIG_INIT`:** Allocate spare `phys_spare` without modifying `remap_lut`.
2. **`ST_MIG_COPY`:** Iterate `(bank, pillar, row, col)` → read source word (via SECDED decode), re-encode, write to `phys_spare`.
3. **`ST_MIG_VERIFY`:** Read back `phys_spare` and verify zero uncorrectable errors and payload match.
4. **`ST_MIG_COMMIT`:** Atomically update `remap_lut[bad_deck]` **and persist metadata** to a dedicated non-volatile metadata deck.
5. **Power-loss safety:** Keep a two-phase journal flag (`MIG_IN_PROGRESS` / `MIG_COMMITTED`) so an interrupted migration rolls back to the intact source deck on reboot.
