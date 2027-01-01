# H4 (SR-VRx) Competitive Analysis

**Status:** Phase 2.5 Objective Assessment vs. H1-SplitGate & QLC 3D NAND
**Source JSON:** [phase2_5_splitgate_results.json](../../simulation/results/phase2_5_splitgate_results.json)

## 1. Why H4 Deserves Serious Attention as a High-Density Candidate

Unlike `H1-SplitGate` (which spends `1.88×` cell area on 3 isolated gates, spacers, vias, and split-gate drivers), **H4 (`SR-VRx` — Selectorless Self-Rectifying 3D Vertical ReRAM)** uses a **compact `4F²` two-terminal passive node** (`0.58×–0.72×` cell area vs. 3D TLC NAND) with **no discrete selector and no split-gate routing penalty**:

| Dimension | **H4 SR-VRx (2-bit)** | **H1-SplitGate (3-bit)** | **Advantage** |
| :--- | :---: | :---: | :--- |
| **Cell footprint vs. 3D TLC** | **0.58× (best) / 0.72× (typ)** | 1.38× (best) / 1.88× (typ) | **H4** (~2.4×–2.6× smaller footprint!) |
| **Best-case net density** | **39.93 Gb/mm²** (0.90× QLC) | 25.11 Gb/mm² (0.57× QLC) | **H4** (**+59% denser!**) |
| **Typical RBER @ 10k cycles** | 1.92×10⁻² (marginal fail) | **7.31×10⁻³** (pass) | **H1-SplitGate** |
| **Typical endurance** | 4.64×10³ cyc (>4.6× QLC) | **2.15×10⁴ cyc** (>21× QLC) | **H1-SplitGate** |
| **Read / Write latency (Est)** | **120 ns / 150 ns** | 650 ns / 240 ns | **H4** |
| **Write energy (best case)** | 0.967 pJ/net bit | **0.339 pJ/net bit** | **H1-SplitGate** |
| **BEOL low-temp stackability** | **Strong** (`<400 °C` ALD bilayers `[R9]`) | Moderate (HZO RTA + IGZO) | **H4** |

## 2. H4's Main Technical Obstacle

In Phase 2 sensitivity sweeps, **sneak paths were NOT the fatal bottleneck** once rectification ratio `RR ≥ 10⁴` (`97.0%` read margin preserved at `1024×1024`). H4's primary obstacle is **filament-switching stochasticity (`sigma_prog`)**, which pushes its 2-bit Typical RBER slightly above the `1.5×10⁻²` cliff at `10k` cycles (`1.92×10⁻²`), capping its Typical endurance at `4.64×10³` cycles.

## 3. Bottom Line on H4

- **If the mission is strictly *maximum net usable GB inside a smartphone package*:** `H4` (`39.93 Gb/mm²` best-case, `4F²` vertical stackable without HAR gate-pocket etch limits, low-temp BEOL stacking directly over CMOS!) has a **dramatically more credible volumetric-density trajectory** than `H1-SplitGate`—provided filament variability is tightened or operated at 1–1.5 bits/cell with extra vertical tiers.
- **If the mission pivots to *ultra-low-power, high-endurance embedded storage-class memory*:** `H1-SplitGate` wins clearly on write energy and endurance, even at lower areal density.
