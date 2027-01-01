# Phase 4 Hardware Architecture (`D_SHARED_PERIPH_M3D`)

**Status:** Digital SystemVerilog Architecture Specification (Not Physical Silicon Proof)
**RTL Directory:** [hardware/rtl/](../../hardware/rtl/)

## 1. High-Level Block Diagram

```mermaid
flowchart TB
    Host["Host Request Bus (m3d_req_t)"] --> Ctrl["m3d_memory_controller"]
    Ctrl --> Bank["bank_selector<br/>(Arbitration & Conflict Flag)"]
    Ctrl --> Remap["spare_deck_remap<br/>(Faulty-Deck LUT)"]
    Ctrl --> Therm["thermal_throttle<br/>(75C Warn / 85C Shutdown)"]
    Remap --> PMux["pillar_mux<br/>(Shared Vertical Mux)"]
    PMux --> Dec["row_col_decoder<br/>(One-Hot WL/BL)"]
    Ctrl --> Enc["ecc_secded_enc (72,64)"]
    Enc --> Wr["write_controller"]
    Wr --> PIF["shared_periph_if"]
    Dec --> PIF
    PIF --> Arr["1-bit SLC Multi-Deck Array<br/>(8 / 16 / 32 / 64 / 80 Decks)"]
    Arr --> PIF
    PIF --> Rd["read_controller"]
    Rd --> ECCD["ecc_secded_dec (72,64)"]
    ECCD --> Diag["status_diag_if + wear_monitor"]
```

## 2. Separation of Digital RTL vs. Physical Assumptions

- **Digital RTL parameters (`m3d_pkg.sv`):** `NUM_BANKS=4`, `NUM_DECKS=64` (configurable `8–80`), `NUM_SPARE_DECKS=4`, `DATA_WIDTH=64`, `ECC_WIDTH=8` (SECDED Hamming `72,64`).
- **Physical assumptions (kept strictly separate in Phase 3 JSON):** `F=15 nm`, `RR=10⁴`, `y_deck=0.992`, `routing_via_frac=0.0045/deck`, BEOL `≤400 °C`. RTL correctness **never** proves those physical assumptions hold in silicon.
