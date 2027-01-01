# Current Storage Technology Review

**Document Status:** Phase 1 Baseline — Verified Literature Synthesis
**Scope:** Conventional memory, emerging non-volatile memory (NVM), and non-electronic/long-horizon storage directions evaluated strictly against **smartphone physical constraints** (typical JEDEC UFS package: **9 mm × 13 mm × 0.8–1.0 mm**, active volume ≈ **94–117 mm³**, `[S1]`).

> **Epistemic Labeling:** Every quantitative claim is tagged as **Verified** (sourced from `[R*]`/`[S*]`), **Consensus Range** (broad IEEE/IRDS device-physics range), or **Derived Estimate** (arithmetic from verified numbers, explicitly showing assumptions).

---

## 1. Reference Baseline: The 64 GB Smartphone Problem

An older smartphone with 64 GB of internal flash storage (typically eMMC 5.1 or UFS 2.1/3.0 planar/early-3D NAND) occupies roughly the same PCB footprint (~117 mm² package area) as a modern UFS 4.0/4.1 module (`[S1]`).

- **Package area:** 9 mm × 13 mm = **117 mm²** (`[S1]`).
- **Usable silicon die area (Derived Estimate):** Assuming ~60–75% of the package footprint houses stacked NAND dies (accounting for substrate, controller die, bond pads, and mold compound), effective die area per layer is roughly **70–88 mm²**.
- **Capacity scaling check (Derived Estimate):** At Micron G9's verified **21.0 Gb/mm²** (`[S2]`), a single 80 mm² die holds ~1,680 Gb (**210 GB**). At Kioxia BiCS10's **>29.0 Gb/mm²** (`[S3]`), a single 80 mm² die holds **>290 GB**. Stacking 8–16 thinned dies (≤50 µm each) inside a 1.0 mm package already delivers **1 TB+** in commercial flagship phones today—a >15× jump over a 64 GB legacy phone purely from 3D vertical stacking, wafer-on-wafer bonding, and TLC/QLC scaling.
- **Why this matters for our research:** Any proposed *new* physical storage technology must beat **29–42+ Gb/mm² per die** (`[S2]`, `[S3]`, `[S5]`)—or deliver a compelling order-of-magnitude win in **energy/bit, latency, endurance, or volumetric stackability**—to be scientifically meaningful for future smartphones beyond 2027.

---

## 2. Conventional Semiconductor Memory Technologies

### 2.1 Planar & 3D NAND Flash (SLC / MLC / TLC / QLC / PLC)

| Attribute | Verified / Consensus Value | Notes |
| :--- | :--- | :--- |
| **Physical principle** | Charge storage via Fowler-Nordheim tunneling into floating gate or Si₃N₄ charge-trap layer | High program/erase voltages (typically ~15–22 V) stress tunnel oxide. |
| **Bits per cell** | SLC (1), MLC (2), TLC (3), QLC (4); PLC (5) R&D-only | 32 voltage levels in PLC create extreme Vₜₕ-window compression. |
| **Areal density (3D)** | **21.0 Gb/mm²** (Micron G9, 276L TLC `[S2]`); **22.9 Gb/mm²** (BiCS8, 218L `[S3]`); **>29.0 Gb/mm²** (BiCS10, 332L TLC `[S3]`); **~42 Gb/mm²** target (Micron G11, 400+L bonded `[S2]`) | **Verified** 2024–2026 commercial/roadmap disclosures. |
| **Read / write latency** | Read: tens of µs (array sensing); Program: ~0.5–3 ms (TLC/QLC); Erase: multi-ms block erase | Asymmetric, block-erased; requires FTL + garbage collection. |
| **Energy consumption** | UFS 4.0/4.1 module seq read efficiency ~**6.0 MB/s per mA** (`[S1]`) | High-voltage charge pumps dominate program/erase energy. |
| **Retention** | 1–10 yrs (degrades steeply with P/E cycles & temperature) | QLC/PLC require frequent refresh/read-retry at high wear. |
| **Endurance** | SLC ~10⁵; MLC ~10⁴; TLC ~1–3×10³; QLC ~10³ P/E cycles (Consensus Range) | Tunnel-oxide trap generation causes permanent Vₜₕ drift. |
| **Bit-error rate (RBER)** | Escalates sharply with layer wear, cell-to-cell interference, and retention drift | Requires heavy **LDPC soft-decision ECC** (~10–15% parity overhead in TLC/QLC). |
| **Mobile suitability** | **High** (incumbent standard) | Dominant in cost/GB, density, and ecosystem maturity. |
| **Current limitations** | High-aspect-ratio (HAR) channel etch collapse >400L, staircase overhead, word-line RC delay, high pass voltage (`[R8]`), diminishing TLC→QLC→PLC Vₜₕ margins. | Primary driver for exploring non-charge-trap 3D mechanisms. |

### 2.2 DRAM & 3D DRAM

- **Physical principle:** Charge stored on a tiny capacitor accessed via 1 transistor (1T-1C). Volatile; requires periodic refresh (typically every 32–64 ms at ambient/elevated temp).
- **Density / Latency / Endurance:** Much lower areal density than 3D NAND (typically sub-Gb/mm² class in planar; emerging 3D DRAM aims to stack horizontal capacitors vertically); ~10–50 ns latency; essentially unlimited endurance (>10¹⁵ cycles).
- **Mobile suitability:** Essential as **working memory (LPDDR5/5X/6)**, **unsuitable as primary non-volatile mass storage** because power-off erases all user data and idle refresh drains smartphone battery.

---

## 3. Emerging Non-Volatile Memory (NVM) Technologies

Synthesized from IEEE device-physics consensus ranges `[R10]` and verified 2024–2025 FeFET/ReRAM studies `[R6]`–`[R9]`:

| Technology | Physical Principle | Cell Area / Bits per Cell | Read / Write Latency | Endurance (cycles) | Retention (@85–125 °C) | Write Energy | Key Limitations | Mobile Mass-Storage Fit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ReRAM / RRAM** | Conductive filament formation/rupture via oxygen vacancy or metal-ion migration (VCM/ECM) `[R10]` | ~4F²–10F² (3D crossbar scalable); 1–3 bits/cell (MLC stochastic) | R: ~2–10 ns<br>W: ~10–100 ns | 10⁶–10¹⁰ | >10 yrs | Low–Moderate (spikes w/ filament stochasticity) | Forming step, filament variability, sneak paths in passive arrays, conductance drift | **Moderate–High** (if 3D vertical & selectorless `[R9]`) |
| **PCM (Phase Change)** | Joule heating switches chalcogenide glass between amorphous (HRS) and crystalline (LRS) `[R10]` | ~4F²–8F² (3D XPoint w/ OTS); 1–3 bits/cell | R: ~5–20 ns<br>W: ~50–150 ns | 10⁸–10⁹ | >10 yrs | **Moderate–High** (melting current) | Resistance drift of amorphous state, thermal crosstalk between adjacent cells, high melt power | **Low–Moderate** (thermal budget hurts ultra-dense mobile stacks) |
| **MRAM (Toggle)** | External magnetic field switches free layer `[R10]` | ~20F²–40F²; 1 bit/cell | R/W: ~10–20 ns | >10¹⁵ | >10 yrs | High | Poor area & current scaling | **Very Low** |
| **STT-MRAM** | Spin-polarized current through MTJ switches free layer `[R10]` | ~10F²–20F² (1T-1MTJ); 1 bit/cell | R: ~2–10 ns<br>W: ~10–50 ns | 10¹²–10¹⁵ | >10 yrs | Low | Small TMR ratio limits MLC; shared read/write path risks read disturb & oxide breakdown; large cell vs. 3D NAND | **Low** for mass storage; **High** for cache/eNVM |
| **SOT-MRAM** | In-plane current in heavy metal exerts spin-orbit torque on adjacent MTJ (3-terminal) `[R10]` | ~20F²–30F²; 1 bit/cell | R: ~1–5 ns<br>W: **<0.5–2 ns** | >10¹⁵ | >10 yrs | Very Low dynamic | 3-terminal overhead severely limits density | **Very Low** for mass storage; **High** for SRAM-like cache |
| **FeRAM (FeCAP)** | Remnant polarization of ferroelectric capacitor switched by E-field | ~6F²–15F² (1T-1C); 1 bit/cell | R/W: ~5–20 ns | 10¹⁰–10¹⁴ | >10 yrs | Very Low | **Destructive read** (needs write-back); capacitance scaling limits charge sensing at ultra-small nodes | **Low–Moderate** (better for DRAM-like SCM) |
| **FeFET / 3D FeNAND** | Ferroelectric polarization (HfO₂/HZO `[R1]`) modulates transistor Vₜₕ directly; non-destructive read `[R6]`–`[R8]` | Vertical 3D string (NAND-like); 1–3 bits/cell MLC demonstrated `[R7]` | R: tens of ns–µs (string); W: ~10–100 ns–µs | 10⁴–10⁵ (std MLC); 10⁷–10¹⁰ (engineered IL/SLC) `[R7]` | 10 yrs RT extrapolated `[R7]` | **Very Low** (up to ~96% string-power drop reported in lab `[R8]`) | Depolarization field, charge-trapping fatigue during MLC pulsing, wake-up/imprint effects | **Very High** (closest drop-in successor to 3D NAND) |
| **Selectorless / SRM** | Asymmetric tunneling barrier yields native diode-like rectification inside the switching cell `[R9]` | ~4F²–6F² per layer; 3D vertical stackable | R/W: tens of ns–µs | 10⁵–10⁶ (bilayer demos) `[R9]` | Varying (barrier drift) | Low (fJ-level switching demos) `[R9]` | Rectification ratio vs. read current trade-off, array-size limit before IR drop/sneak leakage | **Moderate–High** (if paired w/ robust MLC) |

---

## 4. Other Long-Horizon Research Directions

| Direction | Physical Principle | Verified Density / Benchmark | Critical Blocker for Smartphones |
| :--- | :--- | :--- | :--- |
| **Optical / Holographic Storage** | Photons write refractive/phase/birefringent patterns in 3D media (e.g., Project Silica voxels in glass `[R5]`) | **~1.59 Gbit/mm³** (~1.5–2.4 TB/cm³) in fused silica `[R5]`; >10,000-yr retention | Requires **femtosecond lasers**, precision 3D optics, and bulky mechanical/galvo readers; **WORM/archival**, not fast random R/W inside a 1 mm package. |
| **DNA Storage** | Binary data encoded into synthetic nucleotide sequences (A, T, C, G) `[R2]`–`[R3]` | **215 PB/g** practical (`[R2]`); ~455 EB/g single-strand theoretical limit | Write (synthesis) and read (sequencing) require **wet chemistry/microfluidics**, take hours-to-days, and cost orders of magnitude too much for mobile consumer devices. |
| **Molecular Storage** | Individual molecule conformations / redox states / spin isomers | Theoretical >TB/mm² | Addressing individual molecules reliably at 300–355 K without thermal randomization or STM-scale probes remains unsolved. |
| **Atomic-Scale Storage** | Position of single atoms/vacancies (e.g., Cl vacancies on Cu(100) `[R4]`) | **502 Tb/in²** (~778 Tb/m² ≈ 0.78 Tb/mm² single-layer surface!) `[R4]` | Requires **ultra-high vacuum, cryogenic temperatures, and STM tip**, which is physically incompatible with a smartphone. (Notice also: *single-layer* 0.78 Tb/mm² = 780 Gb/mm² is still only ~19× Micron G11's 3D target!) |
| **Multi-Level Encoding & Novel Dielectrics** | Packing more distinguishable physical states per cell + higher-κ/ferroelectric stacks | Drives TLC→QLC→PLC and HZO laminates `[R7]` | Hits fundamental SNR wall: thermal noise, RTN (random telegraph noise), drift, and ECC parity overhead erode marginal bits/cell. |
| **Computational Memory (CiM)** | In-array analog MAC operations reduce data movement energy | Saves energy/bandwidth, *not* raw storage density | Does not increase bits per mm³ directly (though it reduces DRAM/flash traffic). |

---

## 5. Key Scientific Takeaway from Phase 1 Baseline

1. **Pure 2D/surface scaling is losing to 3D volumetric scaling.** Even a heroic atomic-surface memory (`[R4]`) only reaches ~780 Gb/mm² in a single plane while requiring cryogenic UHV. A manufacturable 3D vertical architecture that stacks **hundreds to 1,000+ conformal ALD layers** (`[R8]`) achieves higher *usable* room-temperature capacity inside a 117 mm³ smartphone package.
2. **The real bottleneck in 3D NAND is not just layer count—it is program/pass voltage, tunnel-oxide wear, and MLC state drift.** Moving from charge-trapping to **field-driven non-volatile states** (e.g., HfO₂/HZO ferroelectricity `[R1]`, `[R8]`) or **selectorless self-rectifying vertical stacks** (`[R9]`) directly attacks that bottleneck.
3. **Any candidate for smartphone mass storage must be evaluated on volumetric density ($\text{Gb/mm}^3$) *after* ECC parity, array overhead, peripheral CMOS, and thermal margins**—not raw single-cell metrics.
