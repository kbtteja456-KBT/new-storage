"""Phase 2.5 H1-SplitGate (3 independently addressed binary HZO pockets) simulator.

Models:
- 3 independently addressed binary (+/-Pr) HZO pockets sharing one IGZO aggregate read channel.
- NO artificial zero write-error: includes finite switching overdrive, independent Ec_i
  dispersion, gate-voltage variation (sigma_Vg), wake-up/imprint shift, thermal noise,
  and parasitic inter-pocket electrostatic disturb coupling (alpha_coup).
- Realistic 3D gate/routing/contact/spacer/peripheral area model comparing net usable
  areal & volumetric density directly against QLC 3D NAND, H1 original, and H4 SR-VRx.
"""

import csv
import json
import math
from pathlib import Path
import sys
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
from scipy.special import erfc

from simulation.memory_simulator import ONE_YEAR_S, TEN_YEARS_S, evaluate_candidate
from theory.encoding_models import gray_bit_error_factor, scalar_level_centers
from theory.information_density import ldpc_code_rate
from theory.noise_models import arrhenius_acceleration
from theory.parameters import (
    ACTIVE_DIE_FRACTION,
    AuditedParam,
    DIES_PER_PACKAGE,
    LDPC_MAX_RBER,
    PACKAGE_AREA_MM2,
    PACKAGE_HEIGHT_MM,
    REF_NAND_DENSITY_GB_MM2,
    REF_NAND_TLC_BITS,
    SYSTEM_OP_FRACTION_NVM,
    TEMP_BAKE_WORST_K,
    TEMP_MOBILE_TYP_K,
    build_technology_specs,
)

RESULTS_DIR = ROOT / "simulation" / "results"


# ---------------------------------------------------------------------------
# H1-SplitGate Audited / Hypothetical Parameter Set (best, typical, worst)
# ---------------------------------------------------------------------------
SG_PARAMS: Dict[str, AuditedParam] = {
    # Ferroelectric HZO film properties
    "t_fe_nm": AuditedParam(8.0, 8.0, 6.0, "nm", "ESTIMATED", "[R1],[R7]", "ALD HZO thickness"),
    "ec_mean_mv_cm": AuditedParam(1.20, 1.20, 1.20, "MV/cm", "VERIFIED", "[R1],[R7]", "Orth. HZO coercive field"),
    "ec_sigma_mv_cm": AuditedParam(0.13, 0.07, 0.22, "MV/cm", "HYPOTHETICAL", "[R7]", "Polycrystalline grain Ec dispersion"),
    "v_write_overdrive_mv_cm": AuditedParam(1.90, 2.20, 1.60, "MV/cm", "HYPOTHETICAL", "Phase2.5", "Applied write E-field (~1.5x Ec)"),
    "v_inhibit_mv_cm": AuditedParam(0.35, 0.15, 0.55, "MV/cm", "HYPOTHETICAL", "Phase2.5", "Residual half-select/inhibit E-field on unselected pockets"),
    "e_gate_var_mv_cm": AuditedParam(0.06, 0.03, 0.11, "MV/cm", "ESTIMATED", "Phase2.5", "Driver/IR-droop gate-voltage sigma converted to E-field"),
    "alpha_coup": AuditedParam(0.18, 0.08, 0.34, "ratio", "HYPOTHETICAL", "Phase2.5", "Parasitic inter-pocket electrostatic E-field coupling fraction"),
    "imprint_ec_mv_cm": AuditedParam(0.08, 0.03, 0.18, "MV/cm", "HYPOTHETICAL", "[R7]", "Imprint-induced Ec shift at wear"),
    "wakeup_ec_mv_cm": AuditedParam(0.06, 0.025, 0.14, "MV/cm", "HYPOTHETICAL", "[R7]", "Wake-up Ec drift"),
    "thermal_e_sigma_mv_cm": AuditedParam(0.025, 0.015, 0.045, "MV/cm", "ESTIMATED", "Phase2.5", "Thermal fluctuation equivalent E-field"),

    # Aggregate read channel properties
    "mw_base_v": AuditedParam(3.60, 4.40, 2.60, "V", "HYPOTHETICAL", "[R1],[R7]", "Ideal total aggregate MW across [1,2,4] weighted pockets"),
    "c_parasitic_dilution": AuditedParam(0.12, 0.06, 0.24, "fraction", "HYPOTHETICAL", "Phase2.5", "MW dilution from inter-pocket & routing parasitic capacitance"),
    "domain_area_mismatch": AuditedParam(0.05, 0.025, 0.10, "fraction", "HYPOTHETICAL", "Phase2.5", "Litho/ALD weighting mismatch on [1,2,4] pockets"),
    "sigma_rtn_v": AuditedParam(0.028, 0.018, 0.042, "V", "ESTIMATED", "[R7]", "IGZO channel RTN + sense-amp noise"),
    "crosstalk_read_v": AuditedParam(0.032, 0.016, 0.060, "V", "HYPOTHETICAL", "Phase2.5", "Neighbor word-line/cell electrostatic noise"),
    "drift_rate_v_per_dec": AuditedParam(0.016, 0.009, 0.030, "V/dec", "HYPOTHETICAL", "[R7]", "Saturated +/-Pr depolarization rate @ 55 C"),
    "drift_ea_ev": AuditedParam(0.72, 0.85, 0.52, "eV", "HYPOTHETICAL", "[R7]", ""),
    "endurance_trap_coeff": AuditedParam(0.0040, 0.0022, 0.0078, "V", "HYPOTHETICAL", "[R7]", "Avoids staircase fatigue, retains finite cycling wear"),
    "endurance_ref_cycles": AuditedParam(1.0e6, 1.0e7, 1.0e5, "cycles", "HYPOTHETICAL", "[R7]", ""),
    "read_disturb_per_dec": AuditedParam(0.005, 0.0025, 0.011, "V/dec", "ESTIMATED", "[R8]", ""),

    # Physical Area / Routing / Peripheral Overhead (relative to 3D TLC NAND cell footprint)
    "pocket_spacer_area_ratio": AuditedParam(1.45, 1.22, 1.85, "ratio", "HYPOTHETICAL", "Phase2.5", "3 pockets + isolation spacers vs 1 single-gate cell"),
    "wl_contact_routing_mult": AuditedParam(1.18, 1.08, 1.32, "mult", "ESTIMATED", "Phase2.5", "3 independent write-line metal routes/vias staircase overhead"),
    "periph_driver_mult": AuditedParam(1.10, 1.05, 1.18, "mult", "ESTIMATED", "Phase2.5", "Extra split-gate write drivers & row decoder CMOS"),

    # Energy & Latency
    "energy_read_pj_per_bit": AuditedParam(0.16, 0.09, 0.28, "pJ/bit", "ESTIMATED", "[R8]", "Single aggregate read + routing cap charge"),
    "energy_write_pj_per_bit": AuditedParam(0.58, 0.28, 1.20, "pJ/bit", "HYPOTHETICAL", "Phase2.5", "3 binary pulses + parasitic gate cap"),
    "latency_read_ns": AuditedParam(650.0, 280.0, 1600.0, "ns", "ESTIMATED", "[R8]", ""),
    "latency_write_ns": AuditedParam(240.0, 110.0, 600.0, "ns", "HYPOTHETICAL", "Phase2.5", "Sequential or parallel split-gate write"),
}


def compute_splitgate_area_ratio(
    scenario: str,
    pocket_override: float | None = None,
    routing_override: float | None = None,
    periph_override: float | None = None,
) -> Dict[str, float]:
    """Return realistic total cell-equivalent area multiplier vs 3D TLC NAND."""
    p = pocket_override if pocket_override is not None else SG_PARAMS["pocket_spacer_area_ratio"].get(scenario)
    r = routing_override if routing_override is not None else SG_PARAMS["wl_contact_routing_mult"].get(scenario)
    d = periph_override if periph_override is not None else SG_PARAMS["periph_driver_mult"].get(scenario)
    total = p * r * d
    return {
        "pocket_spacer_area_ratio": round(p, 4),
        "wl_contact_routing_mult": round(r, 4),
        "periph_driver_mult": round(d, 4),
        "total_area_ratio_vs_tlc": round(total, 4),
    }


def simulate_splitgate_cell_batch(
    scenario: str,
    cycles: float,
    retention_s: float,
    temp_k: float,
    n_cells: int = 50000,
    seed: int = 20270201,
    ec_sigma_override: float | None = None,
    alpha_coup_override: float | None = None,
    e_gate_var_override: float | None = None,
    mismatch_override: float | None = None,
) -> Dict[str, float]:
    """Simulate 3 independently addressed binary HZO pockets + aggregate readout."""
    rng = np.random.default_rng(seed)
    n_pockets = 3
    n_states = 8  # 2^3

    # --- 1. WRITE SELECTIVITY: Independent Ec_i + coupling disturb + gate variation ---
    ec_mean = SG_PARAMS["ec_mean_mv_cm"].get(scenario)
    ec_sigma = ec_sigma_override if ec_sigma_override is not None else SG_PARAMS["ec_sigma_mv_cm"].get(scenario)
    e_write = SG_PARAMS["v_write_overdrive_mv_cm"].get(scenario)
    e_inhibit = SG_PARAMS["v_inhibit_mv_cm"].get(scenario)
    e_gvar = e_gate_var_override if e_gate_var_override is not None else SG_PARAMS["e_gate_var_mv_cm"].get(scenario)
    alpha_coup = alpha_coup_override if alpha_coup_override is not None else SG_PARAMS["alpha_coup"].get(scenario)
    e_therm = SG_PARAMS["thermal_e_sigma_mv_cm"].get(scenario)

    log_c = max(0.0, math.log10(max(1.0, cycles)))
    end_ref = SG_PARAMS["endurance_ref_cycles"].get(scenario)
    wear_ratio = max(0.0, cycles / max(1.0, end_ref))

    # Imprint & wake-up shift individual pocket coercive fields
    imprint_e = SG_PARAMS["imprint_ec_mv_cm"].get(scenario) * min(1.0, log_c / 5.0)
    wakeup_e = SG_PARAMS["wakeup_ec_mv_cm"].get(scenario) * min(1.0, log_c / 2.5) * math.exp(-max(0.0, log_c - 3.5) * 0.3)

    # Actual per-pocket switching thresholds (independent base Ec + shift + thermal)
    ec_pockets = rng.normal(loc=ec_mean, scale=ec_sigma, size=(n_cells, n_pockets))
    ec_pockets += rng.normal(loc=0.0, scale=np.sqrt(imprint_e**2 + wakeup_e**2 + e_therm**2), size=(n_cells, n_pockets))
    ec_pockets = np.clip(ec_pockets, 0.15, 3.5)

    # Desired 3-bit state per cell (0..7)
    tx_bits = rng.integers(0, 2, size=(n_cells, n_pockets))
    # Actual starting state (worst-case opposite polarity assumed before write pulse -> conservative)
    actual_bits = 1 - tx_bits

    # Write each pocket sequentially/independently, applying:
    # - target E-field: e_write + gate_var
    # - neighbor disturb E-field: e_inhibit + alpha_coup * e_write + gate_var
    for p in range(n_pockets):
        # Target pocket switching check
        e_app_target = e_write + rng.normal(0.0, e_gvar, size=n_cells)
        switched = e_app_target >= ec_pockets[:, p]
        actual_bits[:, p] = np.where(switched, tx_bits[:, p], actual_bits[:, p])

        # Disturb on the OTHER pockets (j != p) caused by fringing coupling + finite inhibit
        for j in range(n_pockets):
            if j == p:
                continue
            # Worst-case polarity alignment ~50% of transitions push neighbor toward opposite state
            align = rng.integers(0, 2, size=n_cells) == 1
            e_disturb = e_inhibit + alpha_coup * e_write + rng.normal(0.0, e_gvar, size=n_cells)
            disturbed = align & (e_disturb >= ec_pockets[:, j])
            actual_bits[:, j] = np.where(disturbed, 1 - actual_bits[:, j], actual_bits[:, j])

    p_write_bit_err = float(np.mean(actual_bits != tx_bits))
    # Break down under-switch vs disturb analytically for reporting clarity
    sigma_e_tot = math.sqrt(ec_sigma**2 + e_gvar**2 + imprint_e**2 + wakeup_e**2 + e_therm**2)
    p_underswitch = float(0.5 * erfc((e_write - ec_mean) / (sigma_e_tot * math.sqrt(2.0))))
    e_dist_mean = e_inhibit + alpha_coup * e_write
    p_disturb_single = float(0.5 * 0.5 * erfc((ec_mean - e_dist_mean) / (sigma_e_tot * math.sqrt(2.0))))

    # --- 2. AGGREGATE READ-CHANNEL DISCRIMINATION ---
    mw_base = SG_PARAMS["mw_base_v"].get(scenario)
    c_dil = SG_PARAMS["c_parasitic_dilution"].get(scenario)
    mw_loss_frac = min(0.65, 0.004 * (log_c ** 1.3) + 0.08 * max(0.0, wear_ratio - 1.0) ** 0.85)
    eff_mw = mw_base * (1.0 - c_dil) * (1.0 - mw_loss_frac)

    mismatch = mismatch_override if mismatch_override is not None else SG_PARAMS["domain_area_mismatch"].get(scenario)
    ideal_w = np.array([1.0, 2.0, 4.0], dtype=np.float64)
    ideal_w = ideal_w / np.sum(ideal_w) * eff_mw
    w_perturb = np.clip(rng.normal(1.0, mismatch, size=(n_cells, n_pockets)), 0.5, 1.5)
    cell_w = ideal_w[None, :] * w_perturb

    # Actual aggregate voltage based on written pocket states (includes any write/disturb errors!)
    bipolar_actual = 2.0 * actual_bits - 1.0
    v_written = 0.5 * np.sum(cell_w * bipolar_actual, axis=1)

    # Read noise + wear + retention drift + imprint + read disturb (consistent with Phase 2 adaptive Vref calibration!)
    sigma_rtn = SG_PARAMS["sigma_rtn_v"].get(scenario)
    sigma_xtalk = SG_PARAMS["crosstalk_read_v"].get(scenario)
    sigma_wear = SG_PARAMS["endurance_trap_coeff"].get(scenario) * (log_c**2) * (1.0 + 2.5 * max(0.0, wear_ratio - 1.0) ** 1.15)
    ea = SG_PARAMS["drift_ea_ev"].get(scenario)
    accel = arrhenius_acceleration(temp_k, TEMP_MOBILE_TYP_K, ea)
    log_t = math.log10(max(1.0, retention_s * accel))
    drift_rate = SG_PARAMS["drift_rate_v_per_dec"].get(scenario)
    drift_common_mean = drift_rate * log_t * 0.12   # Consistent 85% adaptive Vref tracking
    drift_random_sigma = drift_rate * log_t * 0.18
    read_dist_sigma = SG_PARAMS["read_disturb_per_dec"].get(scenario) * math.log10(1e4) * 0.5

    sigma_read_tot = math.sqrt(sigma_rtn**2 + sigma_xtalk**2 + sigma_wear**2 + drift_random_sigma**2 + read_dist_sigma**2)
    drift_sign = np.where(v_written >= 0, -1.0, 1.0)
    v_rx = v_written + drift_common_mean * drift_sign + rng.normal(0.0, sigma_read_tot, size=n_cells)

    # Ideal slicer for 8 quantized levels (Gray-coded symbol mapping for fair comparison)
    ideal_centers = scalar_level_centers(eff_mw, n_states)
    spacing = eff_mw / (n_states - 1)
    boundaries = ideal_centers[:-1] + 0.5 * spacing
    rx_idx = np.searchsorted(boundaries, v_rx)

    # True transmitted & post-write integer indices
    weights_int = np.array([1, 2, 4], dtype=np.int64)
    tx_idx = tx_bits @ weights_int
    actual_idx = actual_bits @ weights_int

    # Read-only error rate (comparing sliced level to post-write state)
    ser_read_only = float(np.mean(rx_idx != actual_idx))
    rber_read_only = ser_read_only * gray_bit_error_factor(n_states)

    # Combined end-to-end bit error rate (write errors + disturb + read errors)
    # Using exact bit mapping of Gray-like independent errors for conservative estimate
    total_ser = float(np.mean(rx_idx != tx_idx))
    total_rber = float(min(0.5, p_write_bit_err + rber_read_only - p_write_bit_err * rber_read_only))

    return {
        "rber_total": total_rber,
        "rber_write_and_disturb": p_write_bit_err,
        "rber_read_only": float(rber_read_only),
        "p_underswitch_analytic": p_underswitch,
        "p_disturb_single_analytic": p_disturb_single,
        "ser_total": total_ser,
        "ser_read_only": ser_read_only,
        "effective_mw_v": float(eff_mw),
        "level_spacing_mv": float(spacing * 1000.0),
        "sigma_read_mv": float(sigma_read_tot * 1000.0),
        "snr_margin_sigma": float((0.5 * spacing) / max(1e-6, sigma_read_tot)),
    }


def compute_splitgate_density(scenario: str, rber: float, area_info: Dict[str, float]) -> Dict[str, Any]:
    """Compute raw and net areal/volumetric density accounting for ALL area + ECC + OP overhead."""
    ref_tlc = REF_NAND_DENSITY_GB_MM2.get(scenario)
    area_ratio = area_info["total_area_ratio_vs_tlc"]
    raw_bpc = 3.0
    raw_areal = ref_tlc * (raw_bpc / REF_NAND_TLC_BITS) / area_ratio
    correctable = rber <= LDPC_MAX_RBER
    rate = ldpc_code_rate(rber) if correctable else 0.0
    op = SYSTEM_OP_FRACTION_NVM
    net_bpc = raw_bpc * rate * (1.0 - op)
    net_areal = raw_areal * rate * (1.0 - op)

    pkg_area = PACKAGE_AREA_MM2.get(scenario)
    pkg_vol = pkg_area * PACKAGE_HEIGHT_MM.get(scenario)
    active_die = pkg_area * ACTIVE_DIE_FRACTION.get(scenario)
    dies = DIES_PER_PACKAGE.get(scenario)

    raw_pkg_gb = (raw_areal * active_die * dies) / 8.0
    net_pkg_gb = (net_areal * active_die * dies) / 8.0
    return {
        "raw_bits_per_cell": raw_bpc,
        "area_ratio_vs_tlc": area_ratio,
        "ecc_code_rate": round(rate, 4),
        "ecc_parity_overhead_pct": round((1.0 - rate) * 100.0, 2) if correctable else 100.0,
        "ecc_correctable": bool(correctable),
        "op_fraction_pct": round(op * 100.0, 2),
        "net_bits_per_cell": round(net_bpc, 4),
        "raw_areal_gb_mm2": round(raw_areal, 3),
        "net_areal_gb_mm2": round(net_areal, 3),
        "net_vol_gb_mm3": round((net_areal * active_die * dies) / pkg_vol, 3),
        "raw_package_GB": round(raw_pkg_gb, 1),
        "net_package_GB": round(net_pkg_gb, 1),
    }


def estimate_splitgate_endurance(scenario: str, seed: int = 20270299) -> float:
    for c in np.logspace(2, 8, num=19):
        res = simulate_splitgate_cell_batch(scenario, float(c), ONE_YEAR_S, TEMP_MOBILE_TYP_K, n_cells=20000, seed=seed)
        if res["rber_total"] > LDPC_MAX_RBER:
            return float(last) if "last" in locals() else 0.0
        last = float(c)
    return float(last)


def run_splitgate_with_ci(scenario: str, cycles: float = 1e4, n_seeds: int = 5, n_cells_per_seed: int = 30000) -> Dict[str, Any]:
    """Run independent seeded batches to compute mean & 95% confidence interval."""
    rbers, writes, reads = [], [], []
    for k in range(n_seeds):
        r = simulate_splitgate_cell_batch(scenario, cycles, ONE_YEAR_S, TEMP_MOBILE_TYP_K, n_cells=n_cells_per_seed, seed=20270201 + k * 97)
        rbers.append(r["rber_total"])
        writes.append(r["rber_write_and_disturb"])
        reads.append(r["rber_read_only"])
        if k == 0:
            rep = r
    mean_rber = float(np.mean(rbers))
    std_rber = float(np.std(rbers, ddof=1)) if n_seeds > 1 else 0.0
    ci_half = 1.96 * std_rber / math.sqrt(max(1, n_seeds))
    return {
        "representative": rep,
        "rber_mean": mean_rber,
        "rber_ci95_low": max(0.0, mean_rber - ci_half),
        "rber_ci95_high": min(0.5, mean_rber + ci_half),
        "write_err_mean": float(np.mean(writes)),
        "read_err_mean": float(np.mean(reads)),
    }


def run_phase2_5() -> Dict[str, Any]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = build_technology_specs()
    out: Dict[str, Any] = {"metadata": {"seed_base": 20270201, "n_seeds": 5, "n_cells_per_seed": 30000}, "scenarios": {}, "sensitivity": {}}

    for sc in ("best", "typical", "worst"):
        area_info = compute_splitgate_area_ratio(sc)
        ci_nom = run_splitgate_with_ci(sc, cycles=1e4)
        ret_85 = simulate_splitgate_cell_batch(sc, 1e4, ONE_YEAR_S, TEMP_BAKE_WORST_K, n_cells=25000, seed=20270301)
        ret_10yr = simulate_splitgate_cell_batch(sc, 1e4, TEN_YEARS_S, TEMP_MOBILE_TYP_K, n_cells=25000, seed=20270302)
        end_cyc = estimate_splitgate_endurance(sc)
        density = compute_splitgate_density(sc, ci_nom["rber_mean"], area_info)

        raw_to_net = (3.0 / density["net_bits_per_cell"]) if density["net_bits_per_cell"] > 0 else None
        ew_raw = SG_PARAMS["energy_write_pj_per_bit"].get(sc)
        er_raw = SG_PARAMS["energy_read_pj_per_bit"].get(sc)

        # Consistent baselines from existing Phase 2 simulator
        qlc = evaluate_candidate(specs["QLC_NAND"], sc, n_cells=30000, seed=20270101)
        h1_orig = evaluate_candidate(specs["H1_QBD_3BIT"], sc, n_cells=30000, seed=20270101)
        h4 = evaluate_candidate(specs["H4_SR_VRX"], sc, n_cells=30000, seed=20270101)

        out["scenarios"][sc] = {
            "H1_SPLITGATE": {
                "area": area_info,
                "nominal_10k_1yr55c": ci_nom,
                "retention_1yr_85c": {"rber": ret_85["rber_total"], "write_err": ret_85["rber_write_and_disturb"], "read_err": ret_85["rber_read_only"]},
                "retention_10yr_55c": {"rber": ret_10yr["rber_total"], "write_err": ret_10yr["rber_write_and_disturb"], "read_err": ret_10yr["rber_read_only"]},
                "endurance_limit_cycles": end_cyc,
                "density": density,
                "energy": {
                    "read_pj_raw": er_raw,
                    "write_pj_raw": ew_raw,
                    "read_pj_net": round(er_raw * raw_to_net, 4) if raw_to_net else None,
                    "write_pj_net": round(ew_raw * raw_to_net, 4) if raw_to_net else None,
                },
                "latency": {
                    "read_ns": SG_PARAMS["latency_read_ns"].get(sc),
                    "write_ns": SG_PARAMS["latency_write_ns"].get(sc),
                },
            },
            "QLC_NAND": qlc,
            "H1_ORIG_3BIT": h1_orig,
            "H4_SR_VRX": h4,
        }

    # Sensitivity sweeps (Typical scenario)
    out["sensitivity"]["ec_sigma_mv_cm"] = [
        {"ec_sigma": s, **simulate_splitgate_cell_batch("typical", 1e4, ONE_YEAR_S, TEMP_MOBILE_TYP_K, n_cells=25000, seed=20270400, ec_sigma_override=s)}
        for s in (0.04, 0.07, 0.10, 0.13, 0.16, 0.20, 0.25)
    ]
    out["sensitivity"]["alpha_coup"] = [
        {"alpha_coup": a, **simulate_splitgate_cell_batch("typical", 1e4, ONE_YEAR_S, TEMP_MOBILE_TYP_K, n_cells=25000, seed=20270401, alpha_coup_override=a)}
        for a in (0.0, 0.08, 0.15, 0.18, 0.25, 0.32, 0.40)
    ]
    out["sensitivity"]["e_gate_var"] = [
        {"e_gate_var": g, **simulate_splitgate_cell_batch("typical", 1e4, ONE_YEAR_S, TEMP_MOBILE_TYP_K, n_cells=25000, seed=20270402, e_gate_var_override=g)}
        for g in (0.01, 0.03, 0.06, 0.10, 0.15)
    ]
    out["sensitivity"]["domain_area_mismatch"] = [
        {"mismatch": m, **simulate_splitgate_cell_batch("typical", 1e4, ONE_YEAR_S, TEMP_MOBILE_TYP_K, n_cells=25000, seed=20270403, mismatch_override=m)}
        for m in (0.01, 0.025, 0.05, 0.08, 0.12)
    ]
    out["sensitivity"]["area_ratio_breakeven"] = []
    typ_sg_rber = out["scenarios"]["typical"]["H1_SPLITGATE"]["nominal_10k_1yr55c"]["rber_mean"]
    qlc_net = out["scenarios"]["typical"]["QLC_NAND"]["density"]["net_areal_gb_mm2"]
    for p in (1.10, 1.22, 1.35, 1.45, 1.65, 1.85):
        ai = compute_splitgate_area_ratio("typical", pocket_override=p)
        den = compute_splitgate_density("typical", typ_sg_rber, ai)
        out["sensitivity"]["area_ratio_breakeven"].append({
            "pocket_spacer_ratio": p,
            "total_area_ratio": ai["total_area_ratio_vs_tlc"],
            "net_gb_mm2": den["net_areal_gb_mm2"],
            "ratio_vs_qlc": round(den["net_areal_gb_mm2"] / qlc_net, 3) if qlc_net > 0 else 0.0,
        })

    # Write machine-readable results
    with (RESULTS_DIR / "phase2_5_splitgate_results.json").open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== PHASE 2.5 SPLITGATE VS BASELINES ===")
    for sc in ("best", "typical", "worst"):
        sg = out["scenarios"][sc]["H1_SPLITGATE"]
        qlc = out["scenarios"][sc]["QLC_NAND"]
        h1 = out["scenarios"][sc]["H1_ORIG_3BIT"]
        h4 = out["scenarios"][sc]["H4_SR_VRX"]
        print(f"\n[{sc.upper()}]")
        print(f"  H1-SplitGate | area={sg['area']['total_area_ratio_vs_tlc']:.2f}x | net={sg['density']['net_areal_gb_mm2']:5.2f} Gb/mm2 | rber={sg['nominal_10k_1yr55c']['rber_mean']:.4e} (wr={sg['nominal_10k_1yr55c']['write_err_mean']:.3e}, rd={sg['nominal_10k_1yr55c']['read_err_mean']:.3e}) | end={sg['endurance_limit_cycles']:.2e} | Ew={sg['energy']['write_pj_net']}")
        print(f"  QLC_NAND     | net={qlc['density']['net_areal_gb_mm2']:5.2f} Gb/mm2 | rber={qlc['nominal']['rber']:.4e} | end={qlc['endurance_limit_cycles_1yr55c']:.2e} | Ew={qlc['energy']['write_pj_per_net_bit']}")
        print(f"  H1_ORIG_3BIT | net={h1['density']['net_areal_gb_mm2']:5.2f} Gb/mm2 | rber={h1['nominal']['rber']:.4e} (ec={h1['nominal']['p_ec_write_err']:.3e}) | end={h1['endurance_limit_cycles_1yr55c']:.2e}")
        print(f"  H4_SR_VRX    | net={h4['density']['net_areal_gb_mm2']:5.2f} Gb/mm2 | rber={h4['nominal']['rber']:.4e} | end={h4['endurance_limit_cycles_1yr55c']:.2e} | Ew={h4['energy']['write_pj_per_net_bit']}")
    return out


if __name__ == "__main__":
    run_phase2_5()
