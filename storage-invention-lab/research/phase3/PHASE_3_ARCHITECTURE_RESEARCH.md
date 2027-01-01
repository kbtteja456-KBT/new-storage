# Phase 3 Architecture Research & Prior-Art Landscape

**Status:** Phase 3 Research Synthesis (All Phase 1, 2, and 2.5 deliverables preserved)
**Primary Target:** ≥ **1.15×** commercial 3D QLC NAND net usable volumetric density (`Gb/mm³`) inside a **9 × 13 × 1.0 mm (`117 mm³`)** JEDEC UFS 4.0/4.1 smartphone package (`[S1]`).

## 1. Architectures Investigated

| ID | Architecture | Selector Mechanism | Bits/Cell | BEOL Thermal Budget | Core Differentiator |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **A1** | `H4_SLC_MULTI` | Intrinsic self-rectifying bilayer (`RR=10⁴`) | 1 (SLC) | ≤ 400 °C | Drops MLC→SLC to eliminate filament read errors across 64 decks |
| **A2** | `H4_2BIT_MULTI` | Intrinsic self-rectifying bilayer (`RR=10⁴`) | 2 (MLC) | ≤ 400 °C | Doubles raw density/deck vs. SLC at tighter resistance margin |
| **B** | `B_BEOL_1T1R` | Low-temp oxide-channel transistor (IGZO/IWO) | 1 (SLC) | ≤ 350–400 °C | Active transistor removes sneak paths completely; larger cell area |
| **C** | `C_HYBRID_OTS_1S1R` | ALD chalcogenide OTS discrete selector | 1 (SLC) | ≤ 400–450 °C | 4F² vertical pore w/ `RR=10⁵`; vulnerable to OTS thermal crosstalk |
| **D** | `D_SHARED_PERIPH_M3D` | Shared-peripheral vertical-pillar SR-VRx | 1 (SLC) | ≤ 400 °C | Interleaved CMOS-under-array + shared vertical pillar/WL muxing slashes routing & peripheral tax |

## 2. Prior-Art Summary (2023–2026 Verified Findings)

- **Monolithic 3D / BEOL ≤ 400 °C:** Academic and IEEE IEDM demonstrations cap BEOL stacking above finished silicon CMOS at **≤ 400 °C** (often ≤ 300 °C for sensitive oxide/2D layers), enabled by ALD oxide semiconductors (e.g., W-doped In₂O₃ / IGZO) and low-temp metal-oxide switching stacks.
- **3D Vertical ReRAM (VRRAM) Layer Count:** Published monolithic/BEOL demonstrations currently reach **8-layer to 16-layer** multi-tier vertical stacks. Scaling to **64–80 decks** remains an **unproven manufacturing extrapolation**.
- **OTS 1S1R Crossbars (`[P2]`):** ALD chalcogenide OTS selectors enable 4F² vertical decks, but Joule-heating reset currents can induce **up to ~50 K thermal differentials** between inner and outer array layers, shifting neighboring OTS $V_{\text{th}}$.
- **3D NAND Packaging Baseline (`[S2]`, `[S3]`):** Commercial 276–332L dies (21–29+ Gb/mm² TLC) are aggressively thinned to **25–50 µm** (`40 µm` + `12 µm` DAF adhesive = `52 µm` pitch), allowing **15 dies** inside an `800 µm` UFS cavity.
- **Novelty Boundary:** Standard 3D ReRAM, OTS crossbars, and basic CMOS-under-array are **existing prior art** (`H10N 70/`, `H10B`). Any novel contribution in **`D_SHARED_PERIPH_M3D`** must lie specifically in **vertical pillar muxing & shared-peripheral geometry that keeps `routing_via_frac ≤ 0.0045/tier` across 64+ decks**—which must be validated by targeted USPTO/Espacenet claim searches before claiming novelty.
