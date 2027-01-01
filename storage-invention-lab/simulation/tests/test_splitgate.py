"""Automated verification tests for Phase 2.5 H1-SplitGate simulation."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.splitgate_simulator import (
    compute_splitgate_area_ratio,
    simulate_splitgate_cell_batch,
)
from theory.parameters import TEMP_MOBILE_TYP_K


def test_splitgate_determinism():
    r1 = simulate_splitgate_cell_batch("typical", 1e4, 365 * 86400, TEMP_MOBILE_TYP_K, n_cells=8000, seed=55)
    r2 = simulate_splitgate_cell_batch("typical", 1e4, 365 * 86400, TEMP_MOBILE_TYP_K, n_cells=8000, seed=55)
    assert r1 == r2


def test_splitgate_nonzero_write_error_under_high_ec_sigma():
    r = simulate_splitgate_cell_batch("typical", 1e4, 365 * 86400, TEMP_MOBILE_TYP_K, n_cells=10000, seed=55, ec_sigma_override=0.25)
    assert r["rber_write_and_disturb"] > 0.0


def test_coupling_increases_disturb_error():
    r_low = simulate_splitgate_cell_batch("typical", 1e4, 365 * 86400, TEMP_MOBILE_TYP_K, n_cells=15000, seed=55, alpha_coup_override=0.0)
    r_high = simulate_splitgate_cell_batch("typical", 1e4, 365 * 86400, TEMP_MOBILE_TYP_K, n_cells=15000, seed=55, alpha_coup_override=0.38)
    assert r_high["rber_write_and_disturb"] >= r_low["rber_write_and_disturb"]


def test_area_multiplier_exceeds_unity():
    a = compute_splitgate_area_ratio("typical")
    assert a["total_area_ratio_vs_tlc"] > 1.2
