"""Orchestrates Phase 2 simulation suite, sensitivity sweeps, and GO/NO-GO gate evaluation."""

import csv
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from simulation.memory_simulator import ONE_YEAR_S, run_all_scenarios
from theory.noise_models import h4_crossbar_read_margin_factor
from theory.parameters import LDPC_MAX_RBER, TEMP_MOBILE_TYP_K, build_technology_specs
from theory.reliability_models import simulate_raw_ber


RESULTS_DIR = ROOT / "simulation" / "results"


def run_h1_sensitivity_analysis(seed: int = 20270101) -> Dict[str, Any]:
    """One-at-a-time sensitivity sweep on H1_QBD_3BIT and H1_QBD_4BIT (Typical scenario)."""
    specs = build_technology_specs()
    sweep: Dict[str, Any] = {}

    for target_id in ("H1_QBD_3BIT", "H1_QBD_4BIT"):
        spec = specs[target_id]
        base = simulate_raw_ber(
            spec, "typical", cycles=1e4, retention_s=ONE_YEAR_S, temp_k=TEMP_MOBILE_TYP_K,
            n_cells=30000, seed=seed
        )
        ec_sigmas = [0.04, 0.06, 0.08, 0.10, 0.13, 0.16, 0.20, 0.25]
        ec_results = []
        for s in ec_sigmas:
            r = simulate_raw_ber(
                spec, "typical", cycles=1e4, retention_s=ONE_YEAR_S, temp_k=TEMP_MOBILE_TYP_K,
                n_cells=25000, seed=seed, ec_sigma_override=s
            )
            ec_results.append({"ec_sigma_mv_cm": s, "rber": r["rber"], "p_ec_write_err": r["p_ec_write_err"], "rber_read_only": r["rber_read_only"]})

        xtalks = [0.01, 0.025, 0.04, 0.06, 0.08, 0.10, 0.14]
        xt_results = []
        for x in xtalks:
            r = simulate_raw_ber(
                spec, "typical", cycles=1e4, retention_s=ONE_YEAR_S, temp_k=TEMP_MOBILE_TYP_K,
                n_cells=25000, seed=seed, crosstalk_override=x
            )
            xt_results.append({"crosstalk_sigma_v": x, "rber": r["rber"], "snr_margin_sigma": r["snr_margin_sigma"]})

        sweep[target_id] = {
            "base_typical_10k_1yr55c": base,
            "ec_sigma_sweep": ec_results,
            "crosstalk_sweep": xt_results,
        }

    # H3 drift correlation sweep on H1_PLUS_H3
    spec_h3 = specs["H1_PLUS_H3"]
    rhos = [0.0, 0.3, 0.5, 0.7, 0.85, 0.95]
    h3_results = []
    for rho in rhos:
        r = simulate_raw_ber(
            spec_h3, "typical", cycles=1e4, retention_s=ONE_YEAR_S, temp_k=TEMP_MOBILE_TYP_K,
            n_cells=25000, seed=seed, apply_h3_diff=True, drift_corr_override=rho
        )
        h3_results.append({"rho": rho, "rber": r["rber"], "rber_read_only": r["rber_read_only"]})
    sweep["H1_PLUS_H3_drift_corr_sweep"] = h3_results

    # H4 sneak-path sweep across rectification ratio and subarray size
    h4_grid = []
    for rr in (1e2, 1e3, 1e4, 1e5, 1e6):
        for n in (256, 512, 1024, 2048, 4096):
            h4_grid.append({
                "rectification_ratio": rr,
                "subarray_side": n,
                "read_margin_factor": round(h4_crossbar_read_margin_factor(rr, n), 4),
            })
    sweep["H4_sneak_path_grid"] = h4_grid
    return sweep


def evaluate_go_no_go(sim_results: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate pre-committed G1-G5 quantitative criteria."""
    typ = sim_results["scenarios"]["typical"]
    qlc = typ["QLC_NAND"]
    mlc_fe = typ["MLC_FEFET"]

    qlc_net = qlc["density"]["net_areal_gb_mm2"]
    qlc_e_write = qlc["energy"]["write_pj_per_net_bit"]

    gate_report = {}
    for cid in ("H1_QBD_3BIT", "H1_QBD_4BIT", "H1_PLUS_H3", "H4_SR_VRX"):
        c = typ[cid]
        c_net = c["density"]["net_areal_gb_mm2"]
        c_end = c["endurance_limit_cycles_1yr55c"]
        c_rber = c["nominal"]["rber"]
        c_ew = c["energy"]["write_pj_per_net_bit"]

        # Worst-case nominal RBER check (G5)
        w_rber = sim_results["scenarios"]["worst"][cid]["nominal"]["rber"]

        g1_density_ratio = (c_net / qlc_net) if qlc_net > 0 else 0.0
        g1_pass = (g1_density_ratio >= 1.15) or (g1_density_ratio >= 0.95 and c_end >= 1e5)
        g2_pass = (c_end >= 10.0 * max(1.0, qlc["endurance_limit_cycles_1yr55c"])) and (
            c_end >= 5.0 * max(1.0, mlc_fe["endurance_limit_cycles_1yr55c"])
        )
        g3_pass = c_rber <= LDPC_MAX_RBER
        g4_pass = (c_ew is not None and qlc_e_write is not None and c_ew <= 0.30 * qlc_e_write)
        g5_pass = w_rber <= 0.10

        passed_all = g1_pass and g2_pass and g3_pass and g4_pass and g5_pass
        if passed_all:
            verdict = "GO"
        elif g4_pass and (c_rber <= LDPC_MAX_RBER or c_end > mlc_fe["endurance_limit_cycles_1yr55c"]):
            verdict = "CONDITIONAL_GO_OR_PIVOT"
        else:
            verdict = "NO_GO"

        gate_report[cid] = {
            "G1_density_ratio_vs_qlc": round(g1_density_ratio, 3),
            "G1_pass": g1_pass,
            "G2_endurance_cycles": c_end,
            "G2_pass": g2_pass,
            "G3_nominal_rber": c_rber,
            "G3_pass": g3_pass,
            "G4_write_energy_ratio_vs_qlc": round(c_ew / qlc_e_write, 3) if (c_ew and qlc_e_write) else None,
            "G4_pass": g4_pass,
            "G5_worst_case_rber": w_rber,
            "G5_pass": g5_pass,
            "verdict": verdict,
        }
    return gate_report


def write_summary_csv(sim_results: Dict[str, Any], out_path: Path) -> None:
    rows: List[Dict[str, Any]] = []
    for scenario, techs in sim_results["scenarios"].items():
        for cid, d in techs.items():
            rows.append({
                "scenario": scenario,
                "id": cid,
                "eval_cycles": d["eval_cycles"],
                "raw_bpc": d["density"]["raw_bits_per_cell"],
                "net_bpc": d["density"]["net_bits_per_cell"],
                "ecc_overhead_pct": d["density"]["ecc_parity_overhead_pct"],
                "raw_gb_mm2": d["density"]["raw_areal_gb_mm2"],
                "net_gb_mm2": d["density"]["net_areal_gb_mm2"],
                "net_pkg_GB": d["density"]["net_package_GB"],
                "nominal_rber": round(d["nominal"]["rber"], 6),
                "p_ec_write_err": round(d["nominal"]["p_ec_write_err"], 6),
                "rber_read_only": round(d["nominal"]["rber_read_only"], 6),
                "rber_1yr_85c": round(d["retention_1yr_85c"]["rber"], 6),
                "rber_10yr_55c": round(d["retention_10yr_55c"]["rber"], 6),
                "endurance_limit_cycles": d["endurance_limit_cycles_1yr55c"],
                "write_pj_per_net_bit": d["energy"]["write_pj_per_net_bit"],
                "read_pj_per_net_bit": d["energy"]["read_pj_per_net_bit"],
                "read_latency_ns": d["latency"]["read_ns"],
                "write_latency_ns": d["latency"]["write_ns"],
            })
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    sim_results = run_all_scenarios(n_cells=50000, seed=20270101)
    sensitivity = run_h1_sensitivity_analysis(seed=20270101)
    gates = evaluate_go_no_go(sim_results)

    with (RESULTS_DIR / "phase2_simulation_results.json").open("w", encoding="utf-8") as f:
        json.dump(sim_results, f, indent=2)
    with (RESULTS_DIR / "phase2_sensitivity_results.json").open("w", encoding="utf-8") as f:
        json.dump(sensitivity, f, indent=2)
    with (RESULTS_DIR / "phase2_gate_evaluation.json").open("w", encoding="utf-8") as f:
        json.dump(gates, f, indent=2)

    write_summary_csv(sim_results, RESULTS_DIR / "phase2_summary.csv")

    print("=== PHASE 2 TYPICAL SCENARIO SUMMARY ===")
    for cid, d in sim_results["scenarios"]["typical"].items():
        print(
            f"{cid:12s} | net={d['density']['net_areal_gb_mm2']:6.2f} Gb/mm2 "
            f"| pkg={d['density']['net_package_GB']:6.1f} GB "
            f"| rber={d['nominal']['rber']:.4e} (ec={d['nominal']['p_ec_write_err']:.3e}, rd={d['nominal']['rber_read_only']:.3e}) "
            f"| end={d['endurance_limit_cycles_1yr55c']:.2e} "
            f"| Ew={d['energy']['write_pj_per_net_bit']}"
        )

    print("\n=== GATE EVALUATION (G1-G5) ===")
    for cid, g in gates.items():
        print(f"{cid:12s} | {g['verdict']:24s} | G1={g['G1_density_ratio_vs_qlc']}x({g['G1_pass']}) G2={g['G2_endurance_cycles']:.2e}({g['G2_pass']}) G3={g['G3_nominal_rber']:.3e}({g['G3_pass']}) G4={g['G4_write_energy_ratio_vs_qlc']}x({g['G4_pass']}) G5={g['G5_worst_case_rber']:.3e}({g['G5_pass']})")


if __name__ == "__main__":
    main()
