# Phase 4.8 — Dynamic Capacity & Addressing Audit

**Script:** [audit_capacity_and_addressing.py](../../hardware/verification/audit_capacity_and_addressing.py) (parses `hardware/rtl/m3d_pkg.sv` directly — **no hardcoded dimensions**)
**Mismatch Tests:** [test_capacity_audit.py](../../hardware/verification/test_capacity_audit.py) (3/3 passing inside `pytest` `32/32`)
**Output JSON:** [phase4_8_capacity_audit.json](../../hardware/verification/phase4_8_capacity_audit.json)

| Metric | Value | Notes |
| :--- | :---: | :--- |
| Dimensions (`B × (D+S) × P × R × C`) | `4 × 68 × 16 × 16 × 16` | 64 logical + 4 spare decks |
| Address widths (`B / logD / physD / P / R / C`) | `2 / 6 / 7 / 4 / 4 / 4` bits | `20` logical addr bits |
| Total physical 72-bit words | `1,114,112` | `80,216,064` bits (`9.5625 MiB`) |
| Logical user payload | `67,108,864` bits | **`8.0000 MiB`** |
| SECDED parity overhead | `11.11%` | `8 / 72` bits per word |
| Spare deck overhead | `5.88%` | `4 / 68` physical decks |
| Net payload efficiency | **`83.66%`** | Behavioral RTL array only — **not** silicon density |
