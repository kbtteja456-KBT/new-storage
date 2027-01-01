# Unsolved Research Problems in Ultra-High-Density Mobile Storage

**Document Status:** Phase 1 Gap Analysis
**Purpose:** Identify the real physical, architectural, and information-theoretic bottlenecks that prevent existing memories from achieving another 5×–20× usable volumetric density jump inside a smartphone package (9 mm × 13 mm × ≤1.0 mm, `[S1]`).

---

## 1. Fundamental Physical Bottlenecks

### P1 — The Multi-Level State Margin Wall (SNR vs. Bits/Cell)
Increasing bits per cell from TLC (3 bits, 8 states) → QLC (4 bits, 16 states) → PLC (5 bits, 32 states) compresses the threshold-voltage (Vₜₕ) or conductance window exponentially: each extra bit cuts the available state spacing roughly in **half**. Meanwhile, **random telegraph noise (RTN)**, **charge-trap/depolarization drift**, **thermal noise**, and **cell-to-cell coupling** do not shrink proportionally.
- **Unresolved Question:** Can a cell encode *k* bits using **orthogonal or differential physical observables** (e.g., ratio of two coupled states, polarization + capacitance, or phase + resistance) rather than subdividing a single scalar Vₜₕ axis?

### P2 — The Endurance–Density–MLC Trilemma in Ferroelectrics (`[R7]`)
HZO-based FeFETs dramatically lower write voltage compared to charge-trap NAND (`[R8]`), *but* standard MLC programming uses incremental staircase pulses that accelerate interfacial trap generation and fatigue (~10⁴–10⁵ cycles `[R7]`).
- **Unresolved Question:** Can multi-bit storage be achieved via **binary-switched sub-domains** (each switching only full ±Pᵣ, avoiding partial-polarization fatigue) combined with a single low-energy aggregate readout?

### P3 — Wake-Up, Imprint, and Depolarization in Ultra-Thin HZO
Sub-6 nm to 10 nm HfO₂/HZO films suffer from internal depolarization fields across the interfacial layer (IL), causing retention drift, especially for intermediate polarization states.
- **Unresolved Question:** What interfacial barrier engineering or **self-compensating differential cell pairs** can cancel first-order depolarization drift and imprint shift at 85 °C?

### P4 — High-Aspect-Ratio (HAR) Vertical Etch & Word-Line RC Scaling in 3D Arrays
Beyond 300–400 layers, vertical NAND channel etches approach severe mechanical bow/tilt limits, and word-line resistance/capacitance slows random reads and increases pass-voltage power.
- **Unresolved Question:** Can **low-temperature BEOL-compatible vertical stacking** (below 400–450 °C) using oxide semiconductors (`[R6]`) or self-rectifying vertical stacks (`[R9]`) enable *modular tier stacking* over logic without repeating extreme thermal budgets?

### P5 — The Sneak-Path vs. Selector Area/Leakage Trade-off (`[R9]`)
Passive 4F² 3D crossbars achieve maximum geometric density, but parasitic sneak currents through unselected cells collapse read margins once array sizes reach megabits-to-gigabits. Adding a discrete OTS selector (`[P2]`) adds process complexity, drift, and switching threshold variability.
- **Unresolved Question:** Can a **built-in self-rectifying junction** sustain rectification ratio >10⁴ *and* low variation across >10⁷ cycles in a multi-tier vertical array at smartphone thermal limits?

---

## 2. Information-Theoretic & System Bottlenecks

### P6 — Asymmetric Drift Breaks Symmetric ECC Assumptions
Current TLC/QLC controllers spend ~10–15% of raw die bits on LDPC parity and soft-read retry tables because errors are treated largely as independent noisy voltage shifts. Yet physical drift (depolarization, retention charge loss, filament relaxation, thermal crosstalk) is **highly correlated in space, time, and temperature**.
- **Unresolved Question:** How much *net usable density* can be reclaimed by **differential / drift-invariant symbol encoding** (storing information in *ratios or rankings* of neighboring cells so common-mode drift cancels before ECC even runs)?

### P7 — Write Amplification, Garbage Collection & Over-Provisioning Tax
In a smartphone, ~10–25% of raw flash capacity is effectively invisible to the user due to **bad-block reserves, over-provisioning (OP), SLC write-booster caches, FTL metadata, and ECC parity**. Block-level erase (multi-MB blocks) forces heavy write amplification on random app/SQLite writes.
- **Unresolved Question:** If a memory mechanism supports **fine-granularity, low-voltage in-place overwrite** (no multi-MB block erase), how much hidden raw capacity can be returned directly to the user *even at the same raw Gb/mm²*?

### P8 — Thermal Envelope & Mobile Peak Power
Smartphones operate passively cooled inside a hand-held enclosure (~35–42 °C skin limit; internal SoC/storage peaks ~60–85 °C). Technologies requiring high Joule-heating currents (PCM melt-reset) or high-voltage charge pumps (NAND P/E) hit severe thermal throttling when writing sustained 4K/8K video or running local AI inference.

---

## 3. Problem-to-Hypothesis Mapping

Every hypothesis generated in [TEN_INVENTION_HYPOTHESES.md](TEN_INVENTION_HYPOTHESES.md) must explicitly declare **which unsolved problem(s) (`P1`–`P8`)** it attacks and by what falsifiable physical mechanism.
