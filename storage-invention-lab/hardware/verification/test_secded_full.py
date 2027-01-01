"""Full independent SECDED(72,64) verification including ALL C(72,2)=2,556 DBE pairs."""

import itertools
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hardware.verification.secded_reference_independent import (
    build_syndrome_table,
    check_all_72_columns,
    indep_decode,
    indep_encode,
    load_sv_parity_masks,
)


def test_syndrome_matrix_uniqueness_all_72_positions():
    masks = load_sv_parity_masks()
    info = check_all_72_columns(masks)
    assert info["unique_data_columns"] == 64
    assert info["unique_check_columns"] == 7
    assert info["data_check_collisions"] == []
    assert info["min_data_col_weight"] >= 2


def test_deterministic_walking_and_random_clean():
    masks = load_sv_parity_masks()
    table = build_syndrome_table(masks)
    rng = random.Random(20270460)
    vectors = [0x0, 0xFFFFFFFFFFFFFFFF, 0xDEADBEEFCAFEBABE, 0x5555555555555555, 0xAAAAAAAAAAAAAAAA]
    vectors += [1 << i for i in range(64)]                         # 64 walking-one
    vectors += [((1 << 64) - 1) ^ (1 << i) for i in range(64)]     # 64 walking-zero
    vectors += [rng.getrandbits(64) for _ in range(100)]           # 100 reproducible random
    for v in vectors:
        code = indep_encode(v, masks)
        d, sbe, dbe = indep_decode(code, masks, table)
        assert d == v and not sbe and not dbe


def test_all_72_single_bit_errors_corrected():
    masks = load_sv_parity_masks()
    table = build_syndrome_table(masks)
    v = 0xDEADBEEFCAFEBABE
    code = indep_encode(v, masks)
    for bit in range(72):
        d, sbe, dbe = indep_decode(code ^ (1 << bit), masks, table)
        assert sbe is True and dbe is False and d == v, f"Failed SBE at bit {bit}"


def test_all_2556_double_bit_errors_detected():
    masks = load_sv_parity_masks()
    table = build_syndrome_table(masks)
    v = 0x123456789ABCDEF0
    code = indep_encode(v, masks)
    pairs = list(itertools.combinations(range(72), 2))
    assert len(pairs) == 2556
    for a, b in pairs:
        d, sbe, dbe = indep_decode(code ^ (1 << a) ^ (1 << b), masks, table)
        assert dbe is True and sbe is False, f"Failed DBE at ({a}, {b})"


def test_triple_bit_limitation_documented():
    masks = load_sv_parity_masks()
    table = build_syndrome_table(masks)
    v = 0xA5A55A5A01234567
    code = indep_encode(v, masks)
    rng = random.Random(20270461)
    miscorrected = 0
    for _ in range(200):
        a, b, c = rng.sample(range(72), 3)
        d, sbe, dbe = indep_decode(code ^ (1 << a) ^ (1 << b) ^ (1 << c), masks, table)
        # Ordinary SECDED ALWAYS sees odd parity (sbe=True) on 3-bit errors!
        assert sbe is True and dbe is False
        if d != v:
            miscorrected += 1
    assert miscorrected > 0  # Confirms SECDED cannot reliably protect against 3-bit errors
