# Research Feasibility Evaluation and Ranking

**Document Status:** Phase 1 Decision Gate — **STOP & WAIT FOR USER REVIEW**
**Purpose:** Score all 10 hypotheses objectively using fixed criteria weighted toward **scientifically defensible, smartphone-integrable high-density storage**, and recommend the best Phase 2 research direction without overclaiming.

---

## 1. Scoring Rubric (1 = Poor, 5 = Strong)

| Criterion | Weight | Rationale |
| :--- | :--- | :--- |
| Scientific plausibility | 15% | Grounded in verified physics; no violation of thermodynamic/SNR/diffraction limits |
| Net density improvement | 20% | Realistic usable $\text{Gb/mm}^3$ vs. 2026–2027 3D NAND (**29–42 Gb/mm²** `[S2]`–`[S3]`) |
| Reliability (retention + endurance + BER) | 15% | Practical for personal photos/videos/apps over 5–10 yrs |
| Energy efficiency & thermal fit | 10% | Passive smartphone enclosure, low peak current |
| Read/write performance | 5% | Competitive w/ UFS 4.0/4.1 (`[S1]`) |
| Manufacturing feasibility & cost | 15% | Compatible w/ existing CMOS/ALD/3D-NAND toolchains |
| Mobile integration | 10% | Fits 9 × 13 × ≤1.0 mm BGA package (`[S1]`), standard block/ZNS interface |
| Novelty potential (provisional) | 10% | Distinct from crowded prior art (`PRIOR_ART_AND_PATENT_REVIEW.md`) |

**Total = Weighted Score out of 5.00**

---

## 2. Weighted Ranking Matrix

| Rank | ID | Hypothesis | Plaus. (15%) | Density (20%) | Reliab. (15%) | Energy (10%) | Perf. (5%) | Mfg. (15%) | Mobile (10%) | Novelty (10%) | **Weighted Score** |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **H1** | **QBD-FeNAND** (Quantized Binary-Domain Coupled 3D FeNAND) | 4 | 4 | 4 | 5 | 4 | 3 | 5 | 4 | **4.05** |
| **2** | **H4** | **SR-VRx** (Selectorless Self-Rectifying 3D Vertical ReRAM) | 4 | 4 | 3 | 4 | 4 | 3 | 4 | 3 | **3.60** |
| **3** | **H3** | **DIPE-Array** (Drift-Invariant Differential/Rank Encoding) | 5 | 2 | 4 | 4 | 4 | 5 | 5 | 2 | **3.80\*** |
| **4** | **H2** | **DO-NVM** (Dual-Observable FeFET+ReRAM) | 3 | 4 | 2 | 3 | 3 | 2 | 3 | 4 | **3.00** |
| **5** | **H5** | **Hybrid Volatile/NV Cell** | 4 | 2 | 3 | 4 | 5 | 3 | 3 | 3 | **3.15** |
| **6** | **H6** | **2D-TMD FeFET Stack** | 3 | 5 | 3 | 4 | 4 | 1 | 3 | 3 | **3.15** |
| **7** | **H9** | **TE-PCM** (Superlattice Thermal-Barrier PCM) | 3 | 3 | 3 | 2 | 4 | 2 | 3 | 3 | **2.80** |
| **8** | **H7** | **ECRAM-3D** | 3 | 3 | 2 | 4 | 2 | 1 | 2 | 3 | **2.50** |
| **9** | **H8** | **3D Skyrmion Racetrack** | 2 | 5 | 2 | 4 | 3 | 1 | 2 | 3 | **2.65** |
| **10** | **H10** | **Photonic WDM Cell** | 2 | 1 | 4 | 2 | 4 | 1 | 1 | 2 | **1.95** |

*\*Note on **H3 (DIPE-Array)**:* H3 scores **3.80** mathematically because it is extraordinarily manufacturable and scientifically sound, **but it is not a standalone physical storage mechanism**—it is an information-theoretic encoding layer that loses raw bits/cell unless paired with a physical cell that suffers strong correlated drift. Therefore, **the strongest architectural direction is pairing `H1` (physical mechanism) with an optional `H3`-derived drift-invariant coding layer** evaluated rigorously in Python simulation!

---

## 3. Why **H1 + Optional H3 Co-Design** Wins Over Alternatives

1. **Directly attacks the real wall in 2026–2030 mobile storage:** Conventional 3D NAND is already hitting **29–42 Gb/mm²** (`[S2]`–`[S3]`). Its scaling bottlenecks are **high pass/program voltage, tunnel-oxide fatigue, and shrinking TLC/QLC/PLC voltage margins** (`P1`–`P3`).
2. **Stays inside CMOS/ALD-compatible physics:** Unlike DNA (`[R2]`), laser glass (`[R5]`), STM atomic memory (`[R4]`), or photonic cavities (`H10`), HZO/IGZO vertical stacks are already validated in lab multi-word-line stacks (`[R6]`, `[R8]`) and fit a passive 9 × 13 × ≤1.0 mm mobile package (`[S1]`).
3. **Targets the *exact* weakness of standard MLC FeFET:** Standard MLC FeFETs suffer from staircase partial-polarization fatigue (~10⁴–10⁵ cycles `[R7]`). Using **binary-saturated (±Pᵣ) sub-domains** (`H1`) avoids partial-switching stress—directly unlocking a scientifically testable trade-off between **density, endurance, and read energy**.
4. **Honest ceiling:** We do **not** claim "unlimited storage" or "100× capacity." A realistic *target* hypothesis (to be tested via simulation and experiment) is **1.3×–2.5× net usable volumetric density** over comparable-layer QLC NAND *plus* dramatic write-energy and endurance improvements—which, combined with multi-tier stacking, represents a genuine scientific contribution.

---

## 4. Critical Risk & Falsification Summary (Required Decision Gate)

- **Strongest Research Opportunity:** **QBD-FeNAND (`H1`)**, optionally evaluated with **drift-invariant differential/cluster coding (`H3`)** as a software/ECC co-design baseline.
- **Main Scientific Obstacle:** **Coercive-field ($E_c$) dispersion and wake-up/imprint drift across polycrystalline HZO grains** in nanoscale vertical segments. If grain-to-grain variation causes adjacent binary sub-domains to switch overlappingly—or causes quantized Vₜₕ levels to drift together—the advantage over standard staircase MLC vanishes.
- **Disproving (Falsifying) Experiment:**
  1. *Numerical gate (Phase 2 — achievable locally in Python):* Build a reproducible stochastic model of $N$ coupled HZO sub-domains with realistic $E_c$ spread ($\sigma_{E_c}$), RTN, depolarization drift, and LDPC parity overhead. If **net post-ECC bits/cell × endurance** fails to beat staircase MLC FeFET and QLC NAND across literature-grounded $\sigma_{E_c}$ ranges, **kill or pivot H1**.
  2. *Physical gate (Phase 4 — requires external lab/foundry):* Fabricate planar 3-segment area/doping-graded HZO/IGZO test structures and run endurance cycling ($10^3$–$10^7$) + 85 °C accelerated bake retention, comparing Vₜₕ-window separation of quantized states vs. a single-domain staircase-programmed control device.
- **Required Equipment & Expertise (for physical validation):**
  - ALD tool for conformal HfO₂/HZO, Al₂O₃, and IGZO deposition; rapid thermal anneal (RTA) furnace for orthorhombic-phase crystallization.
  - E-beam/DUV lithography for nanoscale segmented-gate patterning.
  - Semiconductor parameter analyzer (Keysight B1500A-class or equivalent) with fast-pulse I–V / PUND measurement modules.
  - Probe station with heated chuck (25–150 °C) for retention bake testing.
  - Multidisciplinary expertise: ferroelectric thin-film physicist, TCAD device engineer (Sentaurus/Silvaco), LDPC/information theorist, and RTL/Verilator verification engineer.
- **Recommended Next Development Phase (Phase 2 — Pending Your Approval):**
  1. Complete **Phase 1.5 patent claim lookup** (export exact grant numbers/claims for `[P1]`–`[P5]` from Google Patents / USPTO).
  2. Build reproducible Python mathematical models in `theory/` (`information_density.py`, `encoding_models.py`, `noise_models.py`, `reliability_models.py`) comparing **QLC/PLC 3D NAND**, **staircase MLC FeFET**, **H1 (QBD-FeNAND)**, and **H1+H3 (drift-invariant co-design)**—with zero fabricated numbers and clear parameter citations.
  3. Only *after* Phase 2 simulation confirms a viable SNR/ECC/endurance envelope should we proceed to Phase 3 (`hardware/` SystemVerilog RTL controller, decoder, ECC, and Verilator testbench).
  4. **Explicitly do NOT** start building an Android app yet.
