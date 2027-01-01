# Density Comparison: H1-SplitGate vs. H1 Original, H4 SR-VRx & QLC NAND

**Consistent Assumptions:** Same UFS 4.0/4.1 smartphone envelope (**9 × 13 × 1.0 mm**, `117 mm²`), same `REF_NAND_DENSITY_GB_MM2` baseline (`[S2]`, `[S3]`), same `LDPC_MAX_RBER = 1.5×10⁻²`, and **explicit physical overhead accounting**.

## 1. Typical Case (55 °C, 1-Year Retention)

| Metric | **H1-SplitGate** (`10k` cyc) | **H1 Original 3-bit** (`10k` cyc) | **H4 SR-VRx 2-bit** (`10k` cyc) | **QLC 3D NAND** (`1k` cyc) |
| :--- | :---: | :---: | :---: | :---: |
| **Total Area Ratio vs. 3D TLC** | **1.88×** | 1.15× | **0.72×** | 1.00× |
| **Raw Bits/Cell** | 3.00 | 3.00 | 2.00 | 4.00 |
| **Total RBER (Sim)** | **7.31×10⁻³** | 1.57×10⁻¹ (Fail) | 1.92×10⁻² (Marginal Fail) | **7.18×10⁻³** |
| **Net Areal Density (Gb/mm²)** | **11.95** | 0.00* | 0.00* | **27.47** |
| **Net UFS Pkg Capacity (GB)** | **950.8** | 0.0* | 0.0* | **2,185.0** |
| **Net Density vs. QLC NAND** | **0.435×** ❌ | 0.00× ❌ | 0.00× ❌ | **1.000×** |
| **Endurance Limit (cyc)** | **2.15×10⁴** ✅ | 0 ❌ | 4.64×10³ | 1.00×10³ |
| **Write Energy (pJ/net bit)** | **0.748** ✅ | N/A | N/A | 25.34 |

*\*LDPC uncorrectable (`RBER > 1.5×10⁻²`) at nominal evaluation cycle count.*

## 2. Best Case (Favorable Process & Material Spread)

| Metric | **H1-SplitGate** | **H1 Original 3-bit** | **H4 SR-VRx 2-bit** | **QLC 3D NAND** |
| :--- | :---: | :---: | :---: | :---: |
| **Total Area Ratio vs. 3D TLC** | 1.38× | 0.95× | **0.58×** | 0.95× |
| **Net Areal Density (Gb/mm²)** | **25.11** | 36.47 | **39.93** | **44.44** |
| **Net UFS Pkg Capacity (GB)** | **3,305.4** | 4,800.2 | **5,255.3** | **5,851.2** |
| **Net Density vs. QLC NAND** | **0.565×** ❌ | 0.821× | **0.899×** | **1.000×** |
| **Endurance Limit (cyc)** | **1.00×10⁷** | 1.00×10⁷ | **1.00×10⁶** | 4.64×10³ |
| **Write Energy (pJ/net bit)** | **0.339** | 0.267 | **0.967** | 15.92 |

## 3. Core Takeaway

**H1-SplitGate is a *low-power, high-endurance* architecture, *not* a high-density architecture.** Its **~34× lower write energy** and **>21× higher endurance** over QLC NAND are genuine strengths—but **at 0.435× typical net density (0.565× best-case)**, it **directly loses** to QLC 3D NAND on the project's primary objective (fitting substantially more bits per mm³ inside a smartphone).
