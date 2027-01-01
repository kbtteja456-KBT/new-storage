# Phase 3 Architecture Comparison (Package-Bounded `117 mm³` UFS)

**Source JSON:** [PHASE_3_SIMULATION_RESULTS.json](../../simulation/results/PHASE_3_SIMULATION_RESULTS.json)
*All numbers are **SIMULATED** outputs from consistent package boundaries (`9 × 13 × 1.0 mm`, `800 µm` cavity, `79.56 mm²` die fill) except verified baseline inputs `[S1]`–`[S3]`.*

## 1. Typical Case (55 °C Mobile Base, 1-Year Retention)

| Architecture | Decks / Die | Dies | `A_eff` | Yield | RBER | **Raw Vol (`Gb/mm³`)** | **Net Vol (`Gb/mm³`)** | **Ratio vs QLC** | **Pkg Net (GB)** | `Ew` (pJ/net) | Latency R/W (ns) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`QLC_NAND` (Baseline)** | 1 (332L) | 15 | 0.92 | 0.95 | 6.43×10⁻³ | 394.43 | **236.41** | **1.00×** | 3,457.5 | 30.03 | 55k / 1.8M |
| **`PLC_NAND` (R&D Base)** | 1 (332L) | 15 | 0.91 | 0.90 | 3.86×10⁻² | 493.04 | 0.00* | 0.00× | 0.0 | N/A | 80k / 4.0M |
| `H4_SINGLE` (2-bit) | 1 | 17 | 0.86 | 0.99 | 1.77×10⁻² | 25.67 | 0.00* | 0.00× | 0.0 | N/A | 120 / 150 |
| `H4_SLC_MULTI` (1-bit) | 64 | 14 | 0.36 | 0.85 | **0.0000** | 676.39 | 161.16 | 0.68× | 2,356.9 | 5.04 | 80 / 100 |
| `H4_2BIT_MULTI` (2-bit) | 64 | 14 | 0.36 | 0.85 | 1.78×10⁻² | 1,352.78 | 0.00* | 0.00× | 0.0 | N/A | 120 / 150 |
| `B_BEOL_1T1R` (1-bit) | 32 | 14 | 0.54 | 0.86 | **0.0000** | 182.81 | 67.59 | 0.29× | 988.5 | 2.57 | 25 / 40 |
| `C_HYBRID_OTS_1S1R` | 64 | 13 | 0.30 | 0.74 | **0.0000** | 598.17 | 105.30 | 0.45× | 1,540.1 | 13.63 | 50 / 80 |
| **`D_SHARED_PERIPH_M3D`** | **64** | **14** | **0.67** | **0.85** | **0.0000** | **676.39** | **301.72** | **1.28×** ✅ | **4,412.6** | **2.58** | **90 / 110** |

*\*LDPC uncorrectable (`RBER > 1.5×10⁻²`).*

## 2. Best Case Snapshot

- **`QLC_NAND`:** `294.47 Gb/mm³` (`1.00×`, `4,306.6 GB`)
- **`H4_SLC_MULTI` (64-deck):** `399.96 Gb/mm³` (`1.36×`, `5,849.4 GB`)
- **`H4_2BIT_MULTI` (64-deck):** `791.67 Gb/mm³` (`2.69×`, `11,578.2 GB` — *requires extreme low-variability filament control not seen in Typical!*)
- **`D_SHARED_PERIPH_M3D` (64-deck):** **`498.41 Gb/mm³` (`1.69×`, `7,289.2 GB`)**
- **`C_HYBRID_OTS_1S1R` (64-deck):** `290.76 Gb/mm³` (`0.99×`)
- **`B_BEOL_1T1R` (32-deck):** `127.36 Gb/mm³` (`0.43×`)

## 3. Worst Case Snapshot

Under pessimistic corners, **nearly every architecture collapses to `0.00 Gb/mm³` net** (`QLC_NAND`, `PLC_NAND`, `H4_*`, `C_HYBRID_OTS_1S1R`, and `D_SHARED_PERIPH_M3D` all exceed `1.5×10⁻²` RBER). Only `B_BEOL_1T1R` (`16.45 Gb/mm³`, `RBER = 1×10⁻⁴`) survives worst-case reliability thanks to active 1T selection—at far too low density for mass storage.
