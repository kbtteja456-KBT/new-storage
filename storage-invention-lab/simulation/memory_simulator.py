"""Reproducible Monte Carlo simulator for Phase 2 memory architecture evaluation."""

from typing import Any, Dict

from theory.encoding_models import differential_pair_code_rate
from theory.information_density import compute_density_metrics
from theory.parameters import (
    TEMP_BAKE_WORST_K,
    TEMP_MOBILE_TYP_K,
    TechnologySpec,
    build_technology_specs,
)
from theory.reliability_models import estimate_endurance_limit_cycles, simulate_raw_ber

ONE_YEAR_S = 365.25 * 24.0 * 3600.0
TEN_YEARS_S = 10.0 * ONE_YEAR_S


def evaluate_candidate(
    spec: TechnologySpec,
    scenario: str,
    cycles_nominal: float = 1e4,
    retention_s: float = ONE_YEAR_S,
    temp_k: float = TEMP_MOBILE_TYP_K,
    n_cells: int = 50000,
    seed: int = 20270101,
) -> Dict[str, Any]:
    """Evaluate a single technology candidate under one scenario."""
    is_h3 = spec.short_id == "H1_PLUS_H3"

    # Effective raw bits/cell after architectural encoding (H3 differential group rate)
    if is_h3:
        group_size = int(spec.extra["h3_group_size"].get(scenario))
        eff_raw_bpc = differential_pair_code_rate(spec.bits_per_cell_raw, group_size)
    else:
        eff_raw_bpc = spec.bits_per_cell_raw

    # 1) Nominal operating point (e.g., 10k cycles, 1 yr @ 55 C)
    #    For NAND baselines, also compute 1k cycles (within QLC endurance spec) for fair comparison.
    eval_cycles = cycles_nominal
    if spec.short_id == "QLC_NAND":
        eval_cycles = 1.0e3
    elif spec.short_id == "PLC_NAND":
        eval_cycles = 3.0e2

    nom = simulate_raw_ber(
        spec,
        scenario,
        cycles=eval_cycles,
        retention_s=retention_s,
        temp_k=temp_k,
        n_cells=n_cells,
        seed=seed,
        apply_h3_diff=is_h3,
    )

    # 2) Worst-case 85 C retention check (1 yr @ 85 C)
    ret_85c = simulate_raw_ber(
        spec,
        scenario,
        cycles=eval_cycles,
        retention_s=ONE_YEAR_S,
        temp_k=TEMP_BAKE_WORST_K,
        n_cells=min(n_cells, 25000),
        seed=seed + 1,
        apply_h3_diff=is_h3,
    )

    # 3) 10-year retention check @ 55 C
    ret_10yr = simulate_raw_ber(
        spec,
        scenario,
        cycles=eval_cycles,
        retention_s=TEN_YEARS_S,
        temp_k=TEMP_MOBILE_TYP_K,
        n_cells=min(n_cells, 25000),
        seed=seed + 2,
        apply_h3_diff=is_h3,
    )

    # 4) Endurance limit search (max cycles keeping RBER <= 1.5e-2 after 1 yr @ 55 C)
    endurance_cycles = estimate_endurance_limit_cycles(
        spec,
        scenario,
        temp_k=TEMP_MOBILE_TYP_K,
        retention_s=ONE_YEAR_S,
        n_cells=20000,
        seed=seed + 3,
        apply_h3_diff=is_h3,
    )

    # 5) Information density & smartphone package capacity at nominal operating point
    density = compute_density_metrics(spec, scenario, nom["rber"], eff_raw_bpc)

    # 6) Energy per *net* bit (accounting for ECC parity + OP tax)
    raw_to_net_factor = eff_raw_bpc / max(1e-6, density["net_bits_per_cell"]) if density["net_bits_per_cell"] > 0 else float("inf")
    e_read_raw = spec.energy_read_pj_per_bit.get(scenario)
    e_write_raw = spec.energy_write_pj_per_bit.get(scenario)
    e_read_net = e_read_raw * raw_to_net_factor if raw_to_net_factor < 1e6 else None
    e_write_net = e_write_raw * raw_to_net_factor if raw_to_net_factor < 1e6 else None

    lat_read_ns = spec.latency_read_ns.get(scenario)
    lat_write_ns = spec.latency_write_ns.get(scenario)

    return {
        "short_id": spec.short_id,
        "name": spec.name,
        "scenario": scenario,
        "eval_cycles": eval_cycles,
        "seed": seed,
        "n_cells": n_cells,
        "nominal": nom,
        "retention_1yr_85c": {
            "rber": ret_85c["rber"],
            "p_ec_write_err": ret_85c["p_ec_write_err"],
            "rber_read_only": ret_85c["rber_read_only"],
        },
        "retention_10yr_55c": {
            "rber": ret_10yr["rber"],
            "p_ec_write_err": ret_10yr["p_ec_write_err"],
            "rber_read_only": ret_10yr["rber_read_only"],
        },
        "endurance_limit_cycles_1yr55c": endurance_cycles,
        "density": density,
        "energy": {
            "read_pj_per_raw_bit": e_read_raw,
            "write_pj_per_raw_bit": e_write_raw,
            "read_pj_per_net_bit": round(e_read_net, 4) if e_read_net is not None else None,
            "write_pj_per_net_bit": round(e_write_net, 4) if e_write_net is not None else None,
        },
        "latency": {
            "read_ns": lat_read_ns,
            "write_ns": lat_write_ns,
            "est_seq_read_MBps_single_plane": round((16384.0 / (lat_read_ns * 1e-9)) / 1e6, 1) if lat_read_ns > 0 else None,
        },
    }


def run_all_scenarios(n_cells: int = 50000, seed: int = 20270101) -> Dict[str, Any]:
    """Run best, typical, and worst scenarios across all candidates."""
    specs = build_technology_specs()
    results: Dict[str, Any] = {"metadata": {"seed": seed, "n_cells": n_cells}, "scenarios": {}}
    for scenario in ("best", "typical", "worst"):
        results["scenarios"][scenario] = {}
        for key, spec in specs.items():
            results["scenarios"][scenario][key] = evaluate_candidate(
                spec, scenario=scenario, n_cells=n_cells, seed=seed
            )
    return results
