"""Automated verification tests for Phase 3 volumetric multi-tier models."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.phase3_volumetric_simulator import build_phase3_specs, simulate_arch


def test_phase3_determinism():
    sp = build_phase3_specs()["H4_SLC_MULTI"]
    r1 = simulate_arch(sp, "typical", n_cells=10000, seed=123)
    r2 = simulate_arch(sp, "typical", n_cells=10000, seed=123)
    assert r1 == r2


def test_slc_lower_rber_than_mlc_same_decks():
    specs = build_phase3_specs()
    slc = simulate_arch(specs["H4_SLC_MULTI"], "typical", n_tiers_override=64, n_cells=20000, seed=42)
    mlc = simulate_arch(specs["H4_2BIT_MULTI"], "typical", n_tiers_override=64, n_cells=20000, seed=42)
    assert slc["rber"] < mlc["rber"]


def test_excessive_tiers_collapse_routing_area():
    sp = build_phase3_specs()["H4_SLC_MULTI"]
    r_low = simulate_arch(sp, "typical", n_tiers_override=8, n_cells=5000, seed=42)
    r_extreme = simulate_arch(sp, "typical", n_tiers_override=200, n_cells=5000, seed=42)
    assert r_extreme["array_area_eff_frac"] < r_low["array_area_eff_frac"]
    assert r_extreme["effective_yield"] < r_low["effective_yield"]
    assert r_extreme["net_vol_gb_mm3"] == 0.0


def test_common_package_boundary_applied():
    sp = build_phase3_specs()["QLC_NAND"]
    r = simulate_arch(sp, "typical", n_cells=5000, seed=42)
    assert r["n_dies_in_800um"] * r["die_height_um"] <= 800.0
