# Phase 4.8 — Release Gate Hardening Report

**Script:** [verify_phase4_8.sh](../../hardware/verification/verify_phase4_8.sh)
**Tool Versions:** [phase4_8_tool_versions.log](../../hardware/verification/logs/phase4_8_tool_versions.log)

## Improvements Over `verify_phase4_7.sh`
1. **Zero hardcoded paths:** Uses `SCRIPT_DIR`/`REPO_ROOT`.
2. **Exact Verilator allowlist:** Verifies `W_CNT == 6` AND confirms zero warnings outside the 6 documented wrapper signals (`latched_req`, `global_pillar_addr`, `wr_done`, `periph_busy`, `sel_deck_writes`, `diag_thr`). Any unexpected warning triggers `FAIL`.
3. **Strict exit codes:** `exit 0` (`PASS`), `exit 1` (`FAIL` — any mandatory failure), `exit 2` (`BLOCKED` — e.g., Yosys unavailable). **`KNOWN_DEFECT` can never exit 0.**
4. **Integrated `Deck_Migration_CVC`, `SECDED_Math_Ref`, and `Capacity_Audit_Dynamic` checks.**
