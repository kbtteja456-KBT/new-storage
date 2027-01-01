"""Automated Phase 4 regression verification tests (RTL-twin + static .sv checks)."""

from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hardware.verification.rtl_twin_verify import M3DControllerTwin, run_deck_scaling_analysis

RTL_DIR = ROOT / "hardware" / "rtl"


def test_sv_files_exist_and_declare_modules():
    expected = [
        "m3d_pkg.sv",
        "ecc_secded_enc.sv",
        "ecc_secded_dec.sv",
        "bank_selector.sv",
        "pillar_mux.sv",
        "row_col_decoder.sv",
        "spare_deck_remap.sv",
        "wear_monitor.sv",
        "thermal_throttle.sv",
        "read_controller.sv",
        "write_controller.sv",
        "shared_periph_if.sv",
        "status_diag_if.sv",
        "m3d_memory_controller.sv",
    ]
    for fn in expected:
        p = RTL_DIR / fn
        assert p.exists(), f"Missing {fn}"
        txt = p.read_text(encoding="utf-8")
        assert ("module " in txt) or ("package " in txt)
        assert ("endmodule" in txt) or ("endpackage" in txt)


def test_basic_rw_and_randomized_patterns():
    ctrl = M3DControllerTwin(num_decks=64, num_spares=4)
    rng = random.Random(20270401)
    golden = {}
    for _ in range(250):
        b = rng.randrange(4)
        d = rng.randrange(64)
        p = rng.randrange(16)
        val = rng.getrandbits(64)
        w = ctrl.write(b, d, p, val)
        assert w["ok"]
        golden[(b, d, p)] = val
    for (b, d, p), exp in golden.items():
        r = ctrl.read(b, d, p)
        assert r["ok"] and r["rdata"] == exp and not r["sbe"] and not r["dbe"]


def test_secded_single_and_double_bit_errors():
    ctrl = M3DControllerTwin()
    val = 0xDEAD_BEEF_CAFE_BABE
    ctrl.write(0, 5, 2, val)
    # Single-bit flip -> corrected
    ctrl.inject_bit_flip(0, 5, 2, [17])
    r1 = ctrl.read(0, 5, 2)
    assert r1["sbe"] and not r1["dbe"] and r1["rdata"] == val

    # Double-bit flip -> detected uncorrectable
    ctrl.write(0, 6, 3, val)
    ctrl.inject_bit_flip(0, 6, 3, [3, 41])
    r2 = ctrl.read(0, 6, 3)
    assert r2["dbe"] and not r2["sbe"]


def test_spare_deck_remap_and_exhaustion():
    ctrl = M3DControllerTwin(num_decks=16, num_spares=2)
    assert ctrl.remap_deck(2) is True
    assert ctrl.remap_deck(7) is True
    assert ctrl.remap_deck(9) is False  # Spares exhausted
    w = ctrl.write(1, 2, 0, 0x123456789ABCDEF0)
    assert w["remapped"] and w["phys_deck"] == 16
    r = ctrl.read(1, 2, 0)
    assert r["remapped"] and r["rdata"] == 0x123456789ABCDEF0


def test_bank_conflict_arbitration():
    ctrl = M3DControllerTwin()
    g, conflict = ctrl.arbitrate_banks([False, True, True, False])
    assert g == 1 and conflict is True
    g2, conflict2 = ctrl.arbitrate_banks([False, False, True, False])
    assert g2 == 2 and conflict2 is False


def test_thermal_throttling_and_shutdown_hysteresis():
    ctrl = M3DControllerTwin()
    ctrl.update_temp(76)
    assert ctrl.throttle_active and not ctrl.thermal_shutdown
    ctrl.update_temp(86)
    assert ctrl.thermal_shutdown
    assert ctrl.write(0, 0, 0, 1)["ok"] is False
    ctrl.update_temp(65)
    assert not ctrl.throttle_active and not ctrl.thermal_shutdown
    assert ctrl.write(0, 0, 0, 1)["ok"] is True


def test_invalid_address_and_power_loss_recovery():
    ctrl = M3DControllerTwin(num_decks=64)
    assert ctrl.write(0, 70, 0, 1)["err"] == "INVALID_ADDR"
    assert ctrl.read(5, 0, 0)["err"] == "INVALID_ADDR"
    ctrl.write(0, 1, 1, 0xCAFE_0123_4567_89AB)
    # Power interruption retains non-volatile array contents across controller reset
    ctrl.reset(preserve_array=True)
    assert ctrl.read(0, 1, 1)["rdata"] == 0xCAFE_0123_4567_89AB


def test_wear_warning_and_deck_scaling():
    ctrl = M3DControllerTwin(wear_warn_thr=5)
    for i in range(5):
        w = ctrl.write(0, 0, 0, i)
    assert w["wear_warn"] is True
    scaling = run_deck_scaling_analysis()
    assert [r["decks"] for r in scaling] == [8, 16, 32, 64, 80]
