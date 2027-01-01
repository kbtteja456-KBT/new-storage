# Phase 2 Baseline Comparison Table

**Seed:** `20270101` | **Cells per scenario:** `50,000` | **Source JSON:** [phase2_simulation_results.json](../simulation/results/phase2_simulation_results.json) | **CSV:** [phase2_summary.csv](../simulation/results/phase2_summary.csv)

> **Epistemic Labeling:** `VERIFIED` / `CONSENSUS` values come from `[R*]`/`[S*]` in [bibliography.md](../references/bibliography.md). All RBER, net density, package GB, endurance-limit, and energy-per-net-bit outputs below are **SIMULATED** outputs from reproducible stochastic models—**not** measured physical silicon data.

---

## 1. Typical Case Comparison (55 °C Mobile Operating Temp, 1-Year Retention)

| Metric | QLC 3D NAND (`1k` cyc) | PLC 3D NAND (`300` cyc) | Staircase MLC FeFET (`10k` cyc) | **H1: QBD-FeNAND 3-bit (`10k` cyc)** | **H1: QBD-FeNAND 4-bit (`10k` cyc)** | **H1+H3 Co-Design (`10k` cyc)** | **H4: SR-VRx (`10k` cyc)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Raw bits/cell** | 4.00 | 5.00 | 3.00 | 3.00 | 4.00 | 3.00 (4 phys × ¾) | 2.00 |
| **Read-only RBER** (Sim) | 7.34×10⁻³ | 4.29×10⁻² | 5.57×10⁻² | **9.80×10⁻³** | 7.06×10⁻² | 7.85×10⁻² | 1.98×10⁻² |
| **$E_c$ write-overlap err** (Sim) | 0 | 0 | 0 | **1.487×10⁻¹** | **4.044×10⁻¹** | **4.044×10⁻¹** | 0 |
| **Total RBER** (Sim) | **7.34×10⁻³** | 4.29×10⁻² | 5.57×10⁻² | 1.571×10⁻¹ | 4.465×10⁻¹ | 4.512×10⁻¹ | 1.98×10⁻² |
| **LDPC Correctable? (`≤1.5×10⁻²`)** | **Yes** | No | No | No (fail on $E_c$) | No | No | No (marginal) |
| **Net areal density (Gb/mm²)** (Sim) | **27.43** | 0.00* | 0.00* | 0.00* | 0.00* | 0.00* | 0.00* |
| **Net UFS pkg capacity (GB)** (Est/Sim) | **2,182.4** | 0.0* | 0.0* | 0.0* | 0.0* | 0.0* | 0.0* |
| **Endurance limit (cyc @ 1yr 55°C)** (Sim) | 1.00×10³ | 0 | 2.15×10² | 0 | 0 | 0 | **4.64×10³** |
| **Write energy (pJ/net bit)** (Sim) | 25.37 | N/A | N/A | N/A | N/A | N/A | N/A |
| **Read latency (ns)** (Est `[R8]`–`[R10]`) | 55,000 | 80,000 | 1,200 | 600 | 650 | 520 | **120** |
| **Write latency (ns)** (Est `[R8]`–`[R10]`) | 1,800,000 | 4,000,000 | 500 | 180 | 220 | 240 | **150** |

*\*Net density is reported as `0.00` when raw RBER exceeds the pre-committed `1.5×10⁻²` LDPC soft-decision decoding cliff (uncorrectable data).*

---

## 2. Best Case Comparison (Favorable Process & Material Spread)

| Candidate | Net Areal Density (Gb/mm²) | Net UFS Pkg (GB) | Total RBER (Sim) | $E_c$ Write Err (Sim) | Read-Only RBER (Sim) | Endurance Limit (cyc) | Write Energy (pJ/net bit) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **QLC 3D NAND** | 44.45 | 5,851.2 | 2.65×10⁻⁴ | 0 | 2.65×10⁻⁴ | 4.64×10³ | 15.91 |
| **PLC 3D NAND** | 48.75 | 6,417.2 | 1.03×10⁻² | 0 | 1.03×10⁻² | 4.64×10² | 30.23 |
| **Staircase MLC FeFET** | 40.03 | 5,269.3 | 1.97×10⁻³ | 0 | 1.97×10⁻³ | 1.00×10⁵ | 0.617 |
| **H1: QBD-FeNAND 3-bit** | **36.47** | **4,800.2** | **2.04×10⁻⁴** | 2.04×10⁻⁴ | **0** | **1.00×10⁷** | **0.267** |
| **H1: QBD-FeNAND 4-bit** | **40.96** | **5,391.3** | 1.27×10⁻² | 6.40×10⁻³ | 6.33×10⁻³ | 2.15×10⁴ | **0.241** |
| **H1+H3 Co-Design** | 0.00* | 0.0* | 1.57×10⁻² | 6.40×10⁻³ | 9.40×10⁻³ | 4.64×10³ | N/A |
| **H4: SR-VRx (2-bit)** | **39.93** | **5,255.3** | **1.00×10⁻⁵** | 0 | 1.00×10⁻⁵ | **1.00×10⁶** | 0.967 |

---

## 3. Worst Case Comparison (Pessimistic Dispersion & High Wear)

Under `worst` parameter corners, **every** evaluated architecture—including commercial `QLC_NAND` (`1.21×10⁻¹`)—crosses the `1.5×10⁻²` LDPC cliff simultaneously at the high-wear nominal test point. `H1` variants hit the saturation ceiling (`0.500`) specifically because $E_c$ distributions overlap completely (`ec_sigma = 0.22 MV/cm` vs. `ec_spacing = 0.22–0.30 MV/cm`).

| Candidate | Total RBER (Worst) | $E_c$ Write Err (Worst) | Read-Only RBER (Worst) |
| :--- | :---: | :---: | :---: |
| **QLC 3D NAND** | 1.21×10⁻¹ | 0 | 1.21×10⁻¹ |
| **PLC 3D NAND** | 1.35×10⁻¹ | 0 | 1.35×10⁻¹ |
| **Staircase MLC FeFET** | 1.62×10⁻¹ | 0 | 1.62×10⁻¹ |
| **H1: QBD-FeNAND 3-bit** | 5.00×10⁻¹ | 5.00×10⁻¹ | 1.11×10⁻¹ |
| **H1: QBD-FeNAND 4-bit** | 5.00×10⁻¹ | 5.00×10⁻¹ | 1.59×10⁻¹ |
| **H1+H3 Co-Design** | 5.00×10⁻¹ | 5.00×10⁻¹ | 1.63×10⁻¹ |
| **H4: SR-VRx** | 2.71×10⁻¹ | 0 | 2.71×10⁻¹ |
