# Phase 2.5 Final GO / NO-GO Report — H1-SplitGate

**Date:** 2027-01-01 | **Tests:** `pytest` **4/4 SplitGate tests passed** (12/12 total w/ Phase 2)
**Simulation Data:** [phase2_5_splitgate_results.json](../../simulation/results/phase2_5_splitgate_results.json)

---

## 1. Decision Gate Scorecard for H1-SplitGate

| Criterion (Phase 2.5 Mandate) | Result (Typical / Best) | Pass? | Evidence |
| :--- | :---: | :---: | :--- |
| **Credible switching selectivity** | `wr = 5.20×10⁻⁴` (typ), `0.0` (best) | **PASS** ✅ | **~286× improvement** vs. H1 original (`1.49×10⁻¹`); tolerates $\sigma_{E_c} \le 0.20\text{ MV/cm}$ & $\alpha_{\text{coup}} \le 0.25$. |
| **Reliable aggregate readout** | `rd = 6.79×10⁻³` (typ), `0.0` (best) | **PASS** ✅ | Passes `1.5×10⁻²` LDPC cliff as long as `domain_area_mismatch ≤ 5%`. |
| **Acceptable retention & endurance** | `2.15×10⁴` cyc (typ), `1.00×10⁷` (best); 1yr 85°C `7.74×10⁻³`; 10yr 55°C `7.53×10⁻³` | **PASS** ✅ | **>21×** QLC endurance (typ) & **~34× lower** write energy (`0.748` vs `25.34 pJ/net bit`). |
| **Positive net physical density advantage over QLC NAND** | **`11.95 Gb/mm²` (`0.435×` QLC typ)** / `25.11 Gb/mm²` (`0.565×` QLC best) | **FAIL** ❌ | **Fatal density penalty:** `1.88×` total area ratio (3 gates + spacers + routing + drivers) makes beating 4-bit QLC geometrically impossible at 3 bits/cell. |
| **Plausible fabrication path** | High mask/etch complexity for 3D split-gate vertical contacts | **MARGINAL** ⚠️ | Requires ultra-tight ≤5% area weighting & low fringing coupling (`α ≤ 0.25`) inside a vertical stack. |

---

## 2. Final Verdict: **`NO-GO` for High-Density Smartphone Mass Storage** (`CONDITIONAL` for Embedded Low-Power SCM Only)

- **Do NOT proceed to SystemVerilog RTL for `H1-SplitGate` as a high-density 3D NAND replacement.**
- Why: Even though `H1-SplitGate` **genuinely fixed** the switching-selectivity disaster of original `H1` (`0.157 → 0.0073` RBER!) and delivered **~34× lower write energy** and **>21× endurance** vs. QLC NAND, **it delivers less than half (`0.435×`) of QLC NAND's net density** once real spacer, word-line routing, via, and peripheral driver areas are included.
- That directly violates the **core mission** of this laboratory (fitting substantially *more* information inside the same smartphone physical space).

---

## 3. Recommended Next Step (Awaiting Your Approval)

Stop here before starting RTL implementation and choose **one** of three honest, evidence-driven paths:

1. **Pivot to `H4` (`SR-VRx`) Density-First Research (Phase 3 Pre-RTL):** Evaluate whether **low-temp BEOL multi-tier stacking of `4F²` selectorless ReRAM** (2–4× more stacked tiers per mm³ over CMOS without split-gate routing penalties) + tighter filament programming (1–1.5–2 bit/cell) clears QLC NAND on **net volumetric `Gb/mm³`**. *(Note: only pursue RTL if that Phase 2.6 simulation passes `>1.15×` QLC!)*
2. **Reposition `H1-SplitGate` as Low-Power Embedded SCM (Not Mass Storage):** If your goal shifts from *maximum GB/mm³* to *fast, ultra-low-energy, high-endurance on-die mobile cache/NVM* (replacing embedded NOR/MRAM/part of LPDDR write buffers), `H1-SplitGate` **passes** selectivity, readout, retention, endurance, and energy—and would justify a compact SystemVerilog controller prototype.
3. **Explore True Volumetric Scaling Beyond Single-Die Lateral Pitch:** Investigate architectures where **number of vertical stacked tiers per millimeter** (not bits/cell) multiplies total smartphone package GB without multiplying cell area—which Phase 1–2.5 consistently shows is the *only* mathematically robust way past `29–42 Gb/mm²` per die.
