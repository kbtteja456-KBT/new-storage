# Multi-Tier Integration & Deck-Scaling Analysis

**Source JSON:** [PHASE_3_SIMULATION_RESULTS.json](../../simulation/results/PHASE_3_SIMULATION_RESULTS.json)

## 1. Where Additional Tiers Stop Improving Net Capacity (Typical Case)

As decks $M$ increase, raw capacity grows linearly—but **routing/via area (`A_eff`)**, **cumulative yield (`Y`)**, and **active stack temperature (`T`)** penalize net volumetric density until the curve peaks and turns downward:

| Architecture | Optimal Peak Decks | `die_height` (µm) | Dies in 800 µm | `A_eff` @ Peak | Yield `Y` @ Peak | `T` @ Peak | Peak Net (`Gb/mm³`) | Ratio vs. QLC NAND |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`D_SHARED_PERIPH_M3D`** | **80 decks** | 49.4 | 16 | 0.59 | 0.83 | 57.5 °C | **303.76** | **1.28×** ✅ |
| `H4_SLC_MULTI` (naive routing) | **48 decks** | 53.6 | 14 | 0.48 | 0.88 | 56.9 °C | 169.33 | 0.72× ❌ |
| `C_HYBRID_OTS_1S1R` | **32 decks** | 52.0 | 15 | 0.59 | 0.83 | 57.5 °C | 133.42 | 0.56× ❌ |
| `B_BEOL_1T1R` | **32 decks** | 54.0 | 14 | 0.54 | 0.86 | 56.2 °C | 67.59 | 0.29× ❌ |

## 2. Key Architectural Finding: Shared Peripherals + Vertical Muxing Are Mandatory

The difference between **`H4_SLC_MULTI`** (`169.33 Gb/mm³`, `0.72× QLC`) and **`D_SHARED_PERIPH_M3D`** (`303.76 Gb/mm³`, `1.28× QLC`) is **zero new cell physics**—it is purely cutting:
- `periph_area_frac_base`: `0.14 → 0.05` (interleaved CMOS-under-array)
- `routing_via_frac_per_tier`: `0.008 → 0.0045` (shared vertical pillar & word-line muxing)

## 3. Manufacturing & Process-Gap Warning

- **Thermal budget:** All BEOL memory decks must be deposited/annealed at **≤ 400 °C** to preserve underlying CMOS copper interconnects.
- **Scale gap:** Published academic 3DV-ReRAM demos stand at **8–16 layers**. Scaling to **64–80 decks** multiplies CMP planarization passes, lithography mask counts, and vertical etch aspect ratios dramatically.
- **Conclusion:** Reaching `1.28×` requires solving **64–80-deck vertical interconnect density & BEOL yield**—not merely demonstrating one good resistive cell!
