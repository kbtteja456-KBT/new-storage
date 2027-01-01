# Shared Vertical Pillar Multiplexer Design (`pillar_mux.sv`)

## 1. Purpose
To keep BEOL routing overhead near Phase 3's critical `routing_via_frac ≤ 0.0045/deck` target, `D_SHARED_PERIPH_M3D` avoids dedicated sense amplifiers and write drivers per deck. Instead, a **shared CMOS-under-array peripheral bus** is multiplexed vertically onto `{bank, phys_deck, pillar}`.

## 2. Addressing & Deck-Scaling Overhead (`100 MHz` Nominal Clock = `10 ns`)

Source: [phase4_rtl_scaling_metrics.json](../../hardware/verification/phase4_rtl_scaling_metrics.json)

| Decks | Spare Decks | Deck Addr Bits | Mux Cycles | Ctrl Read Lat (ns) | Ctrl Write Lat (ns) | SECDED Overhead | 1-Bank Read BW (MB/s) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **8** | 2 | 4 | 1 | 40.0 | 30.0 | 11.11% | 200.0 |
| **16** | 2 | 5 | 1 | 40.0 | 30.0 | 11.11% | 200.0 |
| **32** | 2 | 6 | 1 | 40.0 | 30.0 | 11.11% | 200.0 |
| **64** | 4 | 7 | 2 | 50.0 | 40.0 | 11.11% | 160.0 |
| **80** | 5 | 7 | 2 | 50.0 | 40.0 | 11.11% | 160.0 |

*Note: Controller latency (`40–50 ns` read, `30–40 ns` write) sits comfortably **below** Phase 3's estimated array R/W latency (`90/110 ns` typical), confirming the shared mux FSM is **not** the primary bottleneck compared to physical cell RC settling and BEOL yield.*
