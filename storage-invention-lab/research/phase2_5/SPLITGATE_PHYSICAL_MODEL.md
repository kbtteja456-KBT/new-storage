# H1-SplitGate Physical Model & Audited Parameters

**Status:** Phase 2.5 Lumped Stochastic Model (Not 3D TCAD / Not Measured Wafer Data)
**Implementation:** [splitgate_simulator.py](../../simulation/splitgate_simulator.py)

## 1. Independent Coercive-Field & Switching Equations

Each pocket $i \in \{0, 1, 2\}$ receives an independent coercive field drawn from:

$$E_{c,i} = \mathcal{N}(\mu_{E_c}, \sigma_{E_c}^2) + \mathcal{N}\!\left(0,\; \sigma_{\text{imprint}}^2(N) + \sigma_{\text{wakeup}}^2(N) + \sigma_{\text{thermal}}^2\right)$$

- **Target pocket switching:** Pocket $i$ switches only if $E_{\text{write}} + \mathcal{N}(0, \sigma_{E_g}^2) \ge E_{c,i}$.
- **Neighbor pocket disturb:** During a write to pocket $i$, each unaddressed pocket $j \ne i$ sees a parasitic disturb field:

$$E_{\text{disturb}, j} = E_{\text{inhibit}} + \alpha_{\text{coup}} E_{\text{write}} + \mathcal{N}(0, \sigma_{E_g}^2)$$

With 50% polarity alignment probability, pocket $j$ erroneously flips if $E_{\text{disturb}, j} \ge E_{c,j}$.

## 2. Aggregate Read-Channel Discrimination

The effective aggregate memory window includes parasitic capacitance dilution (`c_parasitic_dilution`) and wear closure:

$$\text{MW}_{\text{eff}} = \text{MW}_{\text{base}} \cdot (1 - c_{\text{dil}}) \cdot (1 - \Delta_{\text{wear}}(N))$$

Each pocket weight is perturbed multiplicatively by `domain_area_mismatch` ($\sim \mathcal{N}(1, \sigma_m^2)$), and the sensed voltage adds residual uncompensated common-mode drift (consistent with Phase 2's 85% adaptive `V_ref` tracking calibration), stochastic retention dispersion, RTN, neighbor read crosstalk, wear trap growth, and read disturb.

## 3. Audited Parameter Table

| Parameter | Best | Typical | Worst | Unit | Status | Ref |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `ec_mean_mv_cm` | 1.20 | 1.20 | 1.20 | MV/cm | `VERIFIED` | `[R1],[R7]` |
| `ec_sigma_mv_cm` | 0.07 | 0.13 | 0.22 | MV/cm | `HYPOTHETICAL` | `[R7]` |
| `v_write_overdrive_mv_cm` | 2.20 | 1.90 | 1.60 | MV/cm | `HYPOTHETICAL` | Phase 2.5 |
| `v_inhibit_mv_cm` | 0.15 | 0.35 | 0.55 | MV/cm | `HYPOTHETICAL` | Phase 2.5 |
| `e_gate_var_mv_cm` | 0.03 | 0.06 | 0.11 | MV/cm | `ESTIMATED` | Phase 2.5 |
| `alpha_coup` | 0.08 | 0.18 | 0.34 | ratio | `HYPOTHETICAL` | Phase 2.5 |
| `c_parasitic_dilution` | 0.06 | 0.12 | 0.24 | fraction | `HYPOTHETICAL` | Phase 2.5 |
| `domain_area_mismatch` | 0.025 | 0.050 | 0.100 | fraction | `HYPOTHETICAL` | Phase 2.5 |
| `mw_base_v` | 4.40 | 3.60 | 2.60 | V | `HYPOTHETICAL` | `[R1],[R7]` |
| `sigma_rtn_v` | 0.018 | 0.028 | 0.042 | V | `ESTIMATED` | `[R7]` |
| `pocket_spacer_area_ratio` | 1.22 | 1.45 | 1.85 | ratio vs TLC | `HYPOTHETICAL` | Phase 2.5 |
| `wl_contact_routing_mult` | 1.08 | 1.18 | 1.32 | mult | `ESTIMATED` | Phase 2.5 |
| `periph_driver_mult` | 1.05 | 1.10 | 1.18 | mult | `ESTIMATED` | Phase 2.5 |
