# Thermal, Yield & Defect-Propagation Analysis

**Source JSON:** [PHASE_3_SIMULATION_RESULTS.json](../../simulation/results/PHASE_3_SIMULATION_RESULTS.json)

## 1. Cumulative Multi-Tier Yield Decay

Stacking $M$ monolithic BEOL decks above a CMOS substrate multiplies exposure to pinhole defects, CMP dishing, and etch failures:

$$Y_{\text{stack}}(M) = y_{\text{deck}}^{\,M^{0.72}}$$

*(Sub-linear exponent `0.72` models partial recovery via spare blocks/redundant decks; unmitigated defects scale closer to $y_{\text{deck}}^M$.)*

| Scenario | `y_deck` (Typical BEOL) | Yield @ 16 decks | Yield @ 32 decks | Yield @ 64 decks | Yield @ 80 decks |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Best** | 0.997 | 0.978 | 0.964 | 0.942 | 0.933 |
| **Typical** | 0.992 | 0.943 | 0.908 | **0.853** | **0.830** |
| **Worst** | 0.978 | 0.850 | 0.766 | **0.642** | **0.597** |

- **Critical finding:** In `C_HYBRID_OTS_1S1R`, slightly lower deck yield (`y_deck = 0.985` from chalcogenide stoichiometry sensitivity) drops 64-deck yield to **`0.74`** (and **`0.49`** worst-case), capping its peak at 32 decks.
- **Implication:** For `D_SHARED_PERIPH_M3D` to hit `1.28×` QLC NAND at 64–80 decks, **per-deck defectivity must match `y_deck ≥ 0.992`**—requiring foundry-grade ALD defect control far beyond typical 8–16 layer academic demos.

## 2. Active-Write Thermal Envelope

Modeled active steady-state temperature rises above the `55 °C` nominal mobile enclosure baseline:
- **`QLC_NAND` (15 dies):** `59.8 °C` typ (`64.6 °C` worst) — high-voltage charge-pump bursts.
- **`D_SHARED_PERIPH_M3D` (64–80 decks):** **`57.2–57.5 °C` typ** (`59.4 °C` worst) — low-voltage switching keeps self-heating modest.
- **`C_HYBRID_OTS_1S1R` (64 decks):** **`58.6 °C` typ** (`61.8 °C` worst) — discrete OTS + higher write energy (`2.4 pJ/raw bit`) increases local thermal crosstalk risk (consistent with literature reporting up to ~50 K transient inner-vs-outer block gradients during dense Joule-heating pulses).
