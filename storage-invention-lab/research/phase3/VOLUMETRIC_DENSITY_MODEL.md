# Phase 3 Volumetric Density Model

**Simulation Source:** [phase3_volumetric_simulator.py](../../simulation/phase3_volumetric_simulator.py)
**Results JSON:** [PHASE_3_SIMULATION_RESULTS.json](../../simulation/results/PHASE_3_SIMULATION_RESULTS.json)

## 1. Consistent Smartphone Package Boundary

Every architecture—including commercial 3D QLC/PLC NAND baselines—is evaluated strictly inside the **same physical envelope**:

| Boundary Parameter | Value | Status / Basis |
| :--- | :---: | :--- |
| Package footprint | `9 mm × 13 mm = 117.0 mm²` | `VERIFIED` (`[S1]` JEDEC UFS 4.0/4.1) |
| Package height / total volume | `1.0 mm` / **`117.0 mm³`** | `VERIFIED` (`[S1]`) |
| Usable vertical silicon cavity | `800 µm` (`0.80 mm`) | `ESTIMATED` (reserves `200 µm` for substrate + mold cap) |
| Active die area inside package | `79.56 mm²` (`68%` fill) | `ESTIMATED` (`[S1]`) |
| Base 1-bit BEOL ReRAM deck (`4F² @ F=15 nm`) | **`1.11 Gb/mm²`** | `DERIVED` ($1 / (4 \times (15\text{ nm})^2)$) |
| Thinned die pitch (3D NAND) | `40 µm` Si + `12 µm` DAF = `52 µm` | `ESTIMATED` (15 dies in `800 µm`) |

## 2. Net Volumetric Density Equation

For BEOL multi-tier dies with $M$ decks of vertical pitch $p_{\text{tier}}$:

$$H_{\text{die}}(M) = H_{\text{CMOS}} + M \cdot p_{\text{tier}} + H_{\text{spacer}}, \quad N_{\text{dies}} = \left\lfloor \frac{800\;\mu\text{m}}{H_{\text{die}}(M)} \right\rfloor$$

$$A_{\text{eff}}(M) = \max\!\left(0,\; 1 - f_{\text{periph}} - (M - 1) f_{\text{route}}\right)$$

$$D_{\text{vol,net}} = \frac{D_{\text{raw,die}}(M) \cdot A_{\text{eff}}(M) \cdot R_{\text{LDPC}}(\text{RBER}) \cdot (1 - f_{\text{red}}) \cdot (1 - f_{\text{OP}}) \cdot Y_{\text{stack}}(M) \cdot A_{\text{die}} \cdot N_{\text{dies}}}{117.0\;\text{mm}^3}$$

## 3. Why Single-Die Pitch Multiplied by BEOL Decks Matters

A single `4F² @ 15 nm` 1-bit deck (`1.11 Gb/mm²`) is **~26× sparser** than a single 332L 3D TLC NAND die (`29.0 Gb/mm²`, `[S3]`). It **only** overtakes 3D NAND when stacked to **≥ 48–80 BEOL decks per die** *while simultaneously* keeping routing/via area overhead small (`≤ 0.45%/deck`) so `A_eff` does not collapse!
