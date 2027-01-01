# Phase 2 Quantitative Success & Failure Criteria (Pre-Committed)

**Committed Prior to Running Simulations**
To prevent post-hoc rationalization, the criteria below are locked **before** executing the Monte Carlo simulator.

A candidate architecture (`H1` QBD-FeNAND or `H1+H3` co-design) is evaluated against **QLC 3D NAND** and **Staircase MLC FeFET** at equivalent assumptions (same temperature = 55 °C nominal mobile operating average / 85 °C worst-case bake, 1-year and 10-year retention checks, LDPC target UBER < 10⁻¹⁵).

## 1. Gate Criteria for **GO** (Advance to Phase 3 SystemVerilog RTL)

All of the following must hold in the **Typical Case** (and none may suffer catastrophic collapse in reasonable parameter margins):

| ID | Criterion | Quantitative Threshold |
| :--- | :--- | :--- |
| **G1** | **Net Usable Density** (post-ECC, post-OP) | ≥ **1.15×** QLC 3D NAND net density (or ≥ **0.95×** QLC *while* simultaneously passing G2 & G3 with ≥10× margin) |
| **G2** | **Endurance** (while keeping raw RBER ≤ LDPC threshold ≈ 1.5×10⁻²) | ≥ **10×** QLC 3D NAND (~10⁴ cycles minimum) **and** ≥ **5×** Staircase MLC FeFET |
| **G3** | **Retention** (55 °C mobile / 85 °C accelerated) | Pre-ECC RBER ≤ **1.5×10⁻²** after 1 yr @ 55 °C (post-ECC UBER ≤ 10⁻¹⁵) |
| **G4** | **Write Energy Efficiency** | ≤ **0.30×** QLC 3D NAND program energy per net bit |
| **G5** | **Worst-Case Robustness** | Pre-ECC RBER does not exceed **1.0×10⁻¹** (LDPC uncorrectable cliff) under Typical + 1σ material dispersion |

## 2. Classification Rules

- **GO:** Passes **G1, G2, G3, G4, and G5** in the Typical Case.
- **CONDITIONAL GO (Narrow Window / Pivot Required):** Passes G2, G3, and G4, or beats Staircase MLC FeFET strongly, **but** fails G1 or G5 under Typical $\sigma_{E_c}$ — indicating viability *only* if a specific dominant physical parameter (e.g., $\sigma_{E_c}$ or crosstalk) is improved by a quantified factor.
- **NO-GO:** Fails **G2 (endurance)** or **G3 (retention)** or **G5 (catastrophic switching overlap)** across both Typical and Best-minus-margin cases, meaning the hypothesis must be killed or pivoted back to Phase 1 alternatives (e.g., `H4` or a redesigned cell).

## 3. Explicit Non-Claims

Passing a numerical gate **does not** prove fabrication feasibility, yield, or real-world reliability. It only justifies spending engineering effort on SystemVerilog modeling and external TCAD/foundry validation.
