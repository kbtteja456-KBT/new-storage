"""Automated verification tests for Phase 2 mathematical and stochastic models."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from theory.encoding_models import differential_pair_code_rate, rank_permutation_bits_per_cell
from theory.information_density import binary_entropy, compute_density_metrics, ldpc_code_rate
from theory.noise_models import h4_crossbar_read_margin_factor, qbd_ec_write_error_prob
from theory.parameters import TEMP_BAKE_WORST_K, TEMP_MOBILE_TYP_K, build_technology_specs
from theory.reliability_models import simulate_raw_ber


def test_binary_entropy_bounds():
    assert binary_entropy(0.0) == 0.0
    assert binary_entropy(1.0) == 0.0
    assert abs(binary_entropy(0.5) - 1.0) < 1e-12


def test_ldpc_rate_monotonicity():
    r_low = ldpc_code_rate(1e-4)
    r_mid = ldpc_code_rate(5e-3)
    r_high = ldpc_code_rate(5e-2)
    assert 0.0 < r_high < r_mid <= r_low <= 0.96


def test_reproducibility_same_seed():
    specs = build_technology_specs()
    r1 = simulate_raw_ber(specs["H1_QBD_3BIT"], "typical", 1e4, 365 * 86400, TEMP_MOBILE_TYP_K, n_cells=10000, seed=99)
    r2 = simulate_raw_ber(specs["H1_QBD_3BIT"], "typical", 1e4, 365 * 86400, TEMP_MOBILE_TYP_K, n_cells=10000, seed=99)
    assert r1 == r2


def test_ec_overlap_monotonicity():
    p_tight = qbd_ec_write_error_prob(ec_spacing_mv_cm=0.45, ec_sigma_mv_cm=0.05, n_domains=3)
    p_wide = qbd_ec_write_error_prob(ec_spacing_mv_cm=0.45, ec_sigma_mv_cm=0.20, n_domains=3)
    assert p_tight < p_wide


def test_temperature_degrades_retention():
    specs = build_technology_specs()
    r_55 = simulate_raw_ber(specs["QLC_NAND"], "typical", 1e3, 365 * 86400, TEMP_MOBILE_TYP_K, n_cells=15000, seed=7)
    r_85 = simulate_raw_ber(specs["QLC_NAND"], "typical", 1e3, 365 * 86400, TEMP_BAKE_WORST_K, n_cells=15000, seed=7)
    assert r_85["rber_read_only"] >= r_55["rber_read_only"]


def test_h4_sneak_path_degrades_with_array_size():
    m_small = h4_crossbar_read_margin_factor(1e4, 256)
    m_large = h4_crossbar_read_margin_factor(1e4, 4096)
    assert 0.0 < m_large < m_small < 1.0


def test_h3_rate_and_permutation_bounds():
    assert differential_pair_code_rate(4.0, 4) == 3.0
    assert 1.0 < rank_permutation_bits_per_cell(4) < 2.0


def test_density_zero_above_ldpc_cliff():
    specs = build_technology_specs()
    d = compute_density_metrics(specs["QLC_NAND"], "typical", rber=0.05, effective_raw_bits_per_cell=4.0)
    assert not d["ecc_correctable"]
    assert d["net_bits_per_cell"] == 0.0
    assert d["net_package_GB"] == 0.0
