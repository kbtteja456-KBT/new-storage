# H4 Filament Reliability & SLC vs. MLC Analysis

**Source JSON:** [PHASE_3_SIMULATION_RESULTS.json](../../simulation/results/PHASE_3_SIMULATION_RESULTS.json)

## 1. Does Lowering Bits/Cell Improve Net Usable Capacity?

**Yes—decisively.** In the Typical scenario (64 BEOL decks, 10k cycles, 1 yr retention):

| Architecture | Bits/Cell | Raw Vol (`Gb/mm³`) | RBER (Sim) | LDPC Correctable? | **Net Vol (`Gb/mm³`)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`H4_2BIT_MULTI`** | 2 (MLC) | High (2× raw) | **`1.776×10⁻²`** | **No** (> `1.5×10⁻²` cliff) | **`0.00`** ❌ |
| **`H4_SLC_MULTI`** | **1 (SLC)** | Half raw | **`0.0000`** (< 10⁻⁴) | **Yes** | **`161.16`** ✅ |
| **`D_SHARED_PERIPH_M3D`** | **1 (SLC)** | Half raw, high `A_eff` | **`0.0000`** (< 10⁻⁴) | **Yes** | **`301.72`** ✅ |

### Why MLC Fails in Typical Selectorless ReRAM
Filament formation/dissolution stochasticity (`sigma_prog = 0.14 V_eq`), conductance RTN (`0.045 V_eq`), and relaxation drift (`0.032 V_eq/dec`) compress 4-level margins past the LDPC decoding cliff at 10,000 cycles—even though sneak paths are well suppressed (`RR = 10⁴` retains ~97% read margin at `1024×1024`). Operating **binary 1-bit SLC** widens the sense margin by **3×** (`MW / 1` vs `MW / 3`), driving Typical RBER to `<10⁻⁴`!

## 2. Worst-Case Reliability Caveat

In the **Worst** scenario (`sigma_prog = 0.30 V_eq`, `RR = 10³`, `drift_rate = 0.055 V_eq/dec`, `T = 59.4 °C`), **even 1-bit SLC `H4`/`D_SHARED_PERIPH_M3D` hits `RBER = 2.86×10⁻²`** (fails LDPC cliff). Physical filament-forming control & self-rectifying stability at `RR ≥ 10⁴` remain mandatory prerequisites.
