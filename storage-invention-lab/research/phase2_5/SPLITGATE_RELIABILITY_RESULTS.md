# H1-SplitGate Reliability, Uncertainty & Sensitivity Results

**Seeds:** 5 independent batches (`seed_base=20270201`, `30,000` cells/seed = `150,000` cells per scenario CI)
**Source JSON:** [phase2_5_splitgate_results.json](../../simulation/results/phase2_5_splitgate_results.json)

## 1. Switching Selectivity & Aggregate Readout Performance

| Scenario | Mean Total RBER [95% CI] | Write + Disturb Err | Read-Only RBER | 1 yr @ 85 °C RBER | 10 yr @ 55 °C RBER | Endurance Limit (cyc) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Best** | **0.0000** `[0.0000, 0.0000]` | 0.0000 | 0.0000 | 0.0000 | 0.0000 | **1.00×10⁷** |
| **Typical** | **7.31×10⁻³** `[7.11×10⁻³, 7.51×10⁻³]` | **5.20×10⁻⁴** | **6.79×10⁻³** | **7.74×10⁻³** | **7.53×10⁻³** | **2.15×10⁴** |
| **Worst** | **3.31×10⁻¹** `[3.29×10⁻¹, 3.32×10⁻¹]` | 2.36×10⁻¹ | 1.24×10⁻¹ | 3.30×10⁻¹ | 3.30×10⁻¹ | 0 |

**Key Win Confirmed:** Removing $E_c$ grading cut write/disturb error by **~286×** in the Typical case (`1.487×10⁻¹` in H1 original → **`5.20×10⁻⁴`** in H1-SplitGate), bringing total RBER to **`7.31×10⁻³`** (matching QLC NAND's `7.18×10⁻³`) and pushing endurance to **`2.15×10⁴` cycles (>21× QLC NAND!)**.

## 2. Sensitivity Cliffs (Typical Case, 10k Cycles, 1 yr @ 55 °C)

### A. Coercive-Field Dispersion ($\sigma_{E_c}$)
| $\sigma_{E_c}$ (MV/cm) | Write+Disturb Err | Read-Only RBER | Total RBER | Viable (`≤1.5×10⁻²`)? |
| :---: | :---: | :---: | :---: | :---: |
| 0.04 | 1.33×10⁻⁵ | 6.80×10⁻³ | 6.81×10⁻³ | Yes |
| 0.07 | 2.67×10⁻⁵ | 6.80×10⁻³ | 6.83×10⁻³ | Yes |
| 0.13 *(typ)* | 4.93×10⁻⁴ | 6.80×10⁻³ | **7.29×10⁻³** | **Yes** |
| 0.20 | 5.55×10⁻³ | 6.73×10⁻³ | 1.22×10⁻² | Yes (tight) |
| **0.25** | 1.57×10⁻² | 6.72×10⁻³ | **2.23×10⁻²** | **No** |

*Split-gate addressing tolerates **~3.3× wider $\sigma_{E_c}$** than the original $E_c$-graded H1 (`0.20` vs `0.06 MV/cm`).*

### B. Inter-Pocket Electrostatic Coupling ($\alpha_{\text{coup}}$)
| $\alpha_{\text{coup}}$ | Write+Disturb Err | Total RBER | Viable? |
| :---: | :---: | :---: | :---: |
| 0.00 | 1.33×10⁻⁵ | 6.52×10⁻³ | Yes |
| 0.18 *(typ)* | 4.93×10⁻⁴ | **7.02×10⁻³** | **Yes** |
| 0.25 | 5.17×10⁻³ | 1.16×10⁻² | Yes (margin shrinking) |
| **0.32** | 2.96×10⁻² | **3.58×10⁻²** | **No (cliff!)** |
| 0.40 | 1.10×10⁻¹ | 1.15×10⁻¹ | No |

*Critical physical constraint: inter-pocket coupling **must stay ≤ ~0.25**.*

### C. Gate-Voltage Variation ($\sigma_{E_g}$) & Domain Area Mismatch
- **Gate variation (`e_gate_var`):** Remains LDPC-viable up to `0.15 MV/cm` (`total RBER = 1.14×10⁻²`).
- **Domain area mismatch (`domain_area_mismatch`):** Sharp readout cliff between **`0.05` (`rd = 6.41×10⁻³`)** and **`0.08` (`rd = 1.66×10⁻²`, total `1.71×10⁻²` → FAIL)**. Tight litho/ALD control (`≤ 5%` weighting mismatch) is mandatory for the 8-level aggregate read!
