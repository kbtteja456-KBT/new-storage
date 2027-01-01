"""Reliability, endurance ceiling, and retention sweep models."""

import numpy as np

from theory.encoding_models import gray_bit_error_factor, qbd_domain_level_centers, scalar_level_centers
from theory.noise_models import compute_effective_noise_components
from theory.parameters import LDPC_MAX_RBER, TEMP_MOBILE_TYP_K, TechnologySpec


def simulate_raw_ber(
    spec: TechnologySpec,
    scenario: str,
    cycles: float,
    retention_s: float,
    temp_k: float,
    n_cells: int = 40000,
    seed: int = 42,
    apply_h3_diff: bool = False,
    ec_sigma_override: float | None = None,
    crosstalk_override: float | None = None,
    drift_corr_override: float | None = None,
) -> dict:
    """Run seeded Monte Carlo simulation returning raw BER (RBER) and symbol error rate (SER)."""
    rng = np.random.default_rng(seed)
    comp = compute_effective_noise_components(spec, scenario, cycles, retention_s, temp_k)

    # Optional overrides for sensitivity sweeps
    if crosstalk_override is not None:
        comp["sigma_xtalk_v"] = crosstalk_override
    if ec_sigma_override is not None and "ec_spacing_mv_cm" in spec.extra:
        from theory.noise_models import qbd_ec_write_error_prob
        import math
        log_c = max(0.0, math.log10(max(1.0, cycles)))
        wakeup_ec_penalty = 0.08 * min(1.0, log_c / 3.0) * (1.2 if scenario == "worst" else 1.0)
        comp["p_ec_write_err"] = qbd_ec_write_error_prob(
            spec.extra["ec_spacing_mv_cm"].get(scenario),
            ec_sigma_override,
            int(spec.extra["n_domains"].get(scenario)),
            wakeup_ec_penalty,
        )

    eff_mw = comp["effective_mw_v"]
    n_levels = spec.n_levels

    # Random transmitted symbol indices
    tx_idx = rng.integers(0, n_levels, size=n_cells)

    # Target ideal voltage per cell
    if "n_domains" in spec.extra:
        n_dom = int(spec.extra["n_domains"].get(scenario))
        mismatch = spec.extra["domain_area_mismatch"].get(scenario)
        # Ideal decision centers (shared sense amp thresholds)
        ideal_centers = scalar_level_centers(eff_mw, n_levels)
        # Per-cell perturbed physical quantized levels
        cell_levels = qbd_domain_level_centers(eff_mw, n_dom, mismatch, rng, n_cells)
        v_target = cell_levels[np.arange(n_cells), tx_idx]
    else:
        ideal_centers = scalar_level_centers(eff_mw, n_levels)
        v_target = ideal_centers[tx_idx]

    # Combine uncorrelated physical noise sources (root-sum-square in Monte Carlo)
    sigma_uncorr = float(
        np.sqrt(
            comp["sigma_prog_v"] ** 2
            + comp["sigma_rtn_v"] ** 2
            + comp["sigma_xtalk_v"] ** 2
            + comp["sigma_wear_v"] ** 2
            + comp["drift_random_sigma_v"] ** 2
            + comp["imprint_sigma_v"] ** 2
            + comp["wakeup_sigma_v"] ** 2
            + comp["read_disturb_sigma_v"] ** 2
        )
    )
    uncorr_noise = rng.normal(0.0, sigma_uncorr, size=n_cells)

    # Common-mode retention/depolarization drift
    if apply_h3_diff:
        rho = drift_corr_override if drift_corr_override is not None else spec.extra["drift_correlation_rho"].get(scenario)
        # Differential reference cancels correlated fraction rho of common-mode drift;
        # introduces small variance penalty from subtracting a noisy group reference: (1 + 1/M)^0.5
        group_size = int(spec.extra["h3_group_size"].get(scenario))
        common_drift = comp["drift_common_mean_v"] * (1.0 - rho) * rng.choice([-1.0, 1.0], size=n_cells)
        ref_noise_mult = float(np.sqrt(1.0 + 1.0 / group_size))
        v_rx = v_target + common_drift + uncorr_noise * ref_noise_mult
        # Note: differential anchor also reduces random drift variance of correlated part
    else:
        # Without drift-invariant coding, full common-mode drift shifts levels toward center
        drift_sign = np.where(v_target >= 0, -1.0, 1.0)  # Depolarization/charge loss pulls toward 0 V
        common_drift = comp["drift_common_mean_v"] * drift_sign
        v_rx = v_target + common_drift + uncorr_noise

    # Hard-decision slicer at midpoints between ideal centers
    spacing = eff_mw / max(1, n_levels - 1)
    boundaries = ideal_centers[:-1] + 0.5 * spacing
    rx_idx = np.searchsorted(boundaries, v_rx)

    ser_read = float(np.mean(rx_idx != tx_idx))
    rber_read = ser_read * gray_bit_error_factor(n_levels)

    # Combine read-threshold errors with H1 coercive-field write-selectivity errors
    p_ec = comp["p_ec_write_err"]
    total_rber = float(min(0.5, rber_read + p_ec - rber_read * p_ec))

    return {
        "rber": total_rber,
        "rber_read_only": float(rber_read),
        "p_ec_write_err": float(p_ec),
        "ser_read": ser_read,
        "effective_mw_v": float(eff_mw),
        "level_spacing_mv": float(spacing * 1000.0),
        "sigma_total_mv": float(sigma_uncorr * 1000.0),
        "snr_margin_sigma": float((0.5 * spacing) / max(1e-6, sigma_uncorr)),
        "sneak_factor": float(comp["sneak_factor"]),
    }


def estimate_endurance_limit_cycles(
    spec: TechnologySpec,
    scenario: str,
    temp_k: float = TEMP_MOBILE_TYP_K,
    retention_s: float = 365.25 * 24 * 3600,
    n_cells: int = 20000,
    seed: int = 123,
    apply_h3_diff: bool = False,
    rber_limit: float = LDPC_MAX_RBER,
) -> float:
    """Logarithmic grid search for maximum cycles before RBER exceeds `rber_limit`."""
    cycle_grid = np.logspace(2, 8, num=19)  # 10^2 to 10^8 cycles
    last_good = 0.0
    for c in cycle_grid:
        res = simulate_raw_ber(
            spec,
            scenario,
            cycles=float(c),
            retention_s=retention_s,
            temp_k=temp_k,
            n_cells=n_cells,
            seed=seed,
            apply_h3_diff=apply_h3_diff,
        )
        if res["rber"] <= rber_limit:
            last_good = float(c)
        else:
            break
    return last_good
