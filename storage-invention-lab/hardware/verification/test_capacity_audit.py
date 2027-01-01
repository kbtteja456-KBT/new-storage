"""Automated mismatch test ensuring capacity audit stays coupled to m3d_pkg.sv."""

from pathlib import Path
import sys
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hardware.verification.audit_capacity_and_addressing import audit_from_params, parse_m3d_pkg_params


def test_dynamic_audit_matches_m3d_pkg():
    res = audit_from_params(parse_m3d_pkg_params())
    assert res["total_phys_words"] == 1114112
    assert res["logical_payload_MiB"] == 8.0
    assert res["net_payload_efficiency_pct"] == 83.66


def test_audit_detects_changed_dimensions():
    p = parse_m3d_pkg_params()
    p["NUM_DECKS"] = 80
    p["NUM_SPARE_DECKS"] = 5
    res = audit_from_params(p)
    assert res["dimensions"]["physical_decks"] == 85
    assert res["total_phys_words"] != 1114112


def test_audit_raises_on_missing_param(tmp_path: Path):
    bad = tmp_path / "bad_pkg.sv"
    bad.write_text("package m3d_pkg; parameter int NUM_BANKS = 4; endpackage", encoding="utf-8")
    with pytest.raises(ValueError):
        parse_m3d_pkg_params(bad)
