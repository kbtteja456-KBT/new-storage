"""Stochastic physical noise, variability, switching, and crossbar sneak-path models."""

import math
import numpy as np
from scipy.special import erfc

from theory.parameters import K_BOLTZMANN_EV, TEMP_MOBILE_TYP_K, TechnologySpec


def arrhenius_acceleration(temp_k: float, ref_temp_k: float, ea_ev: float) -> float:
    """Arrhenius acceleration factor relative to `ref_temp_k`."""
    return math.exp((ea_ev / K_BOLTZMANN_EV) * (1.0 / ref_temp_k - 1.0 / temp_k))


def qbd_ec_write_error_prob(
    ec_spacing_mv_cm: float,
    ec_sigma_mv_cm: float,
    n_domains: int,
    wakeup_penalty: float = 0.0,
) -> float:
    """Probability that any binary sub-domain mis-switches due to coercive-field (Ec) overlap.

    Adjacent domain Ec distributions are modeled as Gaussians separated by `ec_spacing_mv_cm`
    (reduced by wake-up shift penalty) with standard deviation `ec_sigma_mv_cm`.
    A write error occurs if a domain flips across the decision boundary at spacing/2.
    """
    eff_spacing = max(0.01, ec_spacing_mv_cm - wakeup_penalty)
    sigma = max(1e-4, ec_sigma_mv_cm)
    # Single-boundary tail probability
    p_single = 0.5 * erfc((eff_spacing / 2.0) / (sigma * math.sqrt(2.0)))
    # Union over (n_domains - 1) internal boundaries
    p_any = 1.0 - (1.0 - p_single) ** max(1, n_domains - 1)
    # Map symbol-level write flip to bit-level contribution (~1 bit per flip on average)
    return float(min(0.5, max(0.0, p_any)))


def h4_crossbar_read_margin_factor(rectification_ratio: float, array_side: int) -> float:
    """Simplified worst-case sneak-path current degradation factor for an N x N passive array.

    In a V/2 or V/3 bias scheme, (N - 1)^2 unselected cells contribute parasitic leakage
    scaled inversely by the rectification ratio (RR). Returns an effective SNR multiplier in (0, 1].
    """
    n_unselected = (array_side - 1) ** 2
    # Effective sneak current ratio assuming V/3 bias suppresses ~70% of full-reverse paths
    sneak_ratio = (0.30 * n_unselected) / max(1.0, rectification_ratio * array_side)
    # Effective signal-to-(signal+sneak) ratio
    return float(1.0 / (1.0 + sneak_ratio))


def compute_effective_noise_components(
    spec: TechnologySpec,
    scenario: str,
    cycles: float,
    retention_s: float,
    temp_k: float,
    read_cycles: float = 1e4,
) -> dict:
    """Return physical noise & drift parameters at given wear, retention, and temperature."""
    mw = spec.memory_window_v.get(scenario)
    sigma_prog = spec.sigma_prog_v.get(scenario)
    sigma_rtn = spec.sigma_rtn_v.get(scenario)
    sigma_xtalk = spec.crosstalk_sigma_v.get(scenario)

    # Endurance-induced trap generation enlarges sigma smoothly with log10(cycles)^2
    log_c = max(0.0, math.log10(max(1.0, cycles)))
    trap_coeff = spec.endurance_trap_coeff.get(scenario)
    endurance_ref = spec.endurance_ref_cycles.get(scenario)
    # Accelerates steeply once cycles surpass endurance_ref
    overwear_mult = 1.0 + 2.5 * max(0.0, (cycles / max(1.0, endurance_ref)) - 1.0) ** 1.15
    sigma_wear = trap_coeff * (log_c ** 2) * overwear_mult

    # Memory window closure under high wear (depolarization + trap screening)
    # Calibrated so verified QLC NAND retains ~95% MW at 1e3 cycles & closes rapidly past endurance_ref
    wear_ratio = max(0.0, cycles / max(1.0, endurance_ref))
    mw_loss_frac = min(0.65, 0.004 * (log_c ** 1.3) + 0.08 * max(0.0, wear_ratio - 1.0) ** 0.85)
    effective_mw = mw * (1.0 - mw_loss_frac)

    # Retention & depolarization drift (log-time * Arrhenius temperature acceleration)
    # Note: In real controllers, adaptive Vref tracking compensates ~85% of deterministic
    # common-mode drift; remaining uncompensated shift enters as residual common_mean.
    ea = spec.drift_ea_ev.get(scenario)
    accel = arrhenius_acceleration(temp_k, TEMP_MOBILE_TYP_K, ea)
    eff_time_s = max(1.0, retention_s * accel)
    log_t = math.log10(eff_time_s)
    drift_rate = spec.drift_rate_v_per_dec.get(scenario)
    drift_common_mean = drift_rate * log_t * 0.12   # Uncompensated residual common-mode shift
    drift_random_sigma = drift_rate * log_t * 0.18  # Cell-to-cell stochastic dispersion

    # Imprint & wake-up shifts (especially relevant for HZO ferroelectrics)
    imprint_sigma = spec.imprint_shift_v.get(scenario) * min(1.0, log_c / 5.0) * 0.5
    wakeup_sigma = spec.wakeup_shift_v.get(scenario) * min(1.0, log_c / 2.5) * math.exp(-max(0.0, log_c - 3.5) * 0.3) * 0.5

    # Read disturb accumulation
    read_disturb_sigma = spec.read_disturb_per_dec.get(scenario) * math.log10(max(1.0, read_cycles)) * 0.5

    # Special H4 sneak-path penalty
    sneak_factor = 1.0
    if "rectification_ratio" in spec.extra and "subarray_size" in spec.extra:
        rr = spec.extra["rectification_ratio"].get(scenario)
        arr_n = int(spec.extra["subarray_size"].get(scenario))
        sneak_factor = h4_crossbar_read_margin_factor(rr, arr_n)
        effective_mw *= sneak_factor

    # Special H1 coercive-field write overlap error
    p_ec_write_err = 0.0
    if "ec_spacing_mv_cm" in spec.extra and "ec_sigma_mv_cm" in spec.extra:
        ec_spacing = spec.extra["ec_spacing_mv_cm"].get(scenario)
        ec_sigma = spec.extra["ec_sigma_mv_cm"].get(scenario)
        n_dom = int(spec.extra["n_domains"].get(scenario))
        # Wake-up widens/shifts grain Ec spread slightly (modeled as spacing erosion)
        wakeup_ec_penalty = 0.08 * min(1.0, log_c / 3.0) * (1.2 if scenario == "worst" else 1.0)
        p_ec_write_err = qbd_ec_write_error_prob(ec_spacing, ec_sigma, n_dom, wakeup_ec_penalty)

    return {
        "effective_mw_v": effective_mw,
        "sigma_prog_v": sigma_prog,
        "sigma_rtn_v": sigma_rtn,
        "sigma_xtalk_v": sigma_xtalk,
        "sigma_wear_v": sigma_wear,
        "drift_common_mean_v": drift_common_mean,
        "drift_random_sigma_v": drift_random_sigma,
        "imprint_sigma_v": imprint_sigma,
        "wakeup_sigma_v": wakeup_sigma,
        "read_disturb_sigma_v": read_disturb_sigma,
        "sneak_factor": sneak_factor,
        "p_ec_write_err": p_ec_write_err,
    }
