# H1-SplitGate Area, Routing, and Peripheral Overhead Analysis

**Status:** Phase 2.5 First-Order Physical Footprint Model
**Source JSON:** [phase2_5_splitgate_results.json](../../simulation/results/phase2_5_splitgate_results.json)

## 1. Area Multiplier Breakdown (Relative to Single-Gate 3D TLC NAND Cell = 1.00×)

A conventional 3D NAND cell needs **one** word-line gate surrounding the vertical channel. **H1-SplitGate** requires **three** isolated gate pockets, **two** intra-cell dielectric isolation spacers, **three** independent write-line metal routes/vias, and expanded split-gate row-driver/decoder CMOS:

| Overhead Component | Best | Typical | Worst | Engineering Basis |
| :--- | :---: | :---: | :---: | :--- |
| `pocket_spacer_area_ratio` | 1.22× | **1.45×** | 1.85× | 3 discrete HZO gate pockets + isolation spacers |
| `wl_contact_routing_mult` | 1.08× | **1.18×** | 1.32× | 3× word-line staircase/via/metal routing overhead |
| `periph_driver_mult` | 1.05× | **1.10×** | 1.18× | Tripled split-gate write drivers & row decoders |
| **Total Area Ratio vs. 3D TLC** | **1.38×** | **1.88×** | **2.88×** | Multiplicative product of physical overheads |

## 2. Breakeven Sweep — Why Split-Gate Cannot Beat QLC Density at 3 Bits/Cell

Even if isolation spacers shrank to an aggressive **`1.10×`** (`total_area_ratio = 1.43×`), a 3-bit H1-SplitGate cell **cannot** reach QLC NAND's typical net density (**`27.47 Gb/mm²`**):

| `pocket_spacer_ratio` | Total Area Ratio | H1-SplitGate Net (Gb/mm²) | Ratio vs. QLC NAND |
| :---: | :---: | :---: | :---: |
| 1.10× | 1.43× | 15.75 | **0.574×** |
| 1.22× | 1.58× | 14.20 | **0.517×** |
| 1.35× | 1.75× | 12.84 | **0.467×** |
| **1.45× *(typical)*** | **1.88×** | **11.95** | **0.435×** |
| 1.65× | 2.14× | 10.50 | **0.382×** |
| 1.85× | 2.40× | 9.37 | **0.341×** |

### Structural Insight
**Mathematical ceiling:** A 3-bit cell has **0.75×** the raw bits/cell of 4-bit QLC NAND. To *tie* QLC on net density (even after recovering ~8% OP tax), H1-SplitGate would need a **total cell+routing+driver area ratio ≤ ~0.81× of a single-gate 3D NAND cell**—which is geometrically impossible for three separately contacted gate pockets with isolation spacers!
