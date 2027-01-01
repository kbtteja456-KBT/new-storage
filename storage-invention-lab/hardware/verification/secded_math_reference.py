"""Truly independent mathematical SECDED(72,64) reference model.

Does NOT read or parse any SystemVerilog RTL file and does NOT import
rtl_twin_verify.py or secded_reference_independent.py.

Mathematical Construction of H (8 x 72 over GF(2)):
- Bit positions 0..63  (64 data bits):
    * 35 columns of Hamming weight 3 in 7-bit binary (C(7,3) = 35, ascending integer order)
    * 21 columns of Hamming weight 5 in 7-bit binary (C(7,5) = 21, ascending integer order)
    *  8 columns of Hamming weight 2 in 7-bit binary (first 8 of C(7,2) = 21, ascending order)
    Total = 35 + 21 + 8 = 64 unique, nonzero 7-bit syndrome columns (weight >= 2).
- Bit positions 64..70 (7 check bits):
    * Identity matrix I_7: column (64+b) = 2^b (Hamming weight 1).
- Bit position 71      (1 overall parity bit):
    * Row 7 of H is all-1s across positions 0..71 (even overall parity over entire 72-bit codeword).
"""

import itertools
from typing import Dict, List, Tuple


def construct_h_columns_math() -> List[int]:
    """Independently construct the 64 data-bit 7-bit columns purely from combinatorics."""
    w3 = sorted(sum(1 << b for b in comb) for comb in itertools.combinations(range(7), 3))
    w5 = sorted(sum(1 << b for b in comb) for comb in itertools.combinations(range(7), 5))
    w2 = sorted(sum(1 << b for b in comb) for comb in itertools.combinations(range(7), 2))
    assert len(w3) == 35 and len(w5) == 21 and len(w2) == 21
    data_cols = w3 + w5 + w2[:8]
    assert len(data_cols) == 64
    assert len(set(data_cols)) == 64
    return data_cols


def derive_parity_masks_from_h(data_cols: List[int]) -> List[int]:
    """Transpose 64x7 H_data into 7x64 integer masks (one 64-bit mask per check row)."""
    masks = [0] * 7
    for bit, col in enumerate(data_cols):
        for row in range(7):
            if (col >> row) & 1:
                masks[row] |= (1 << bit)
    return masks


def math_encode(data64: int, masks: List[int] | None = None) -> int:
    if masks is None:
        masks = derive_parity_masks_from_h(construct_h_columns_math())
    d = data64 & ((1 << 64) - 1)
    p = 0
    for row, m in enumerate(masks):
        if (d & m).bit_count() & 1:
            p |= (1 << row)
    w71 = d | (p << 64)
    p_all = w71.bit_count() & 1
    return w71 | (p_all << 71)


def math_decode(code72: int, data_cols: List[int] | None = None, masks: List[int] | None = None) -> Tuple[int, bool, bool]:
    if data_cols is None:
        data_cols = construct_h_columns_math()
    if masks is None:
        masks = derive_parity_masks_from_h(data_cols)
    syn_to_bit: Dict[int, int] = {col: i for i, col in enumerate(data_cols)}
    d = code72 & ((1 << 64) - 1)
    p_in = (code72 >> 64) & 0x7F
    p_calc = 0
    for row, m in enumerate(masks):
        if (d & m).bit_count() & 1:
            p_calc |= (1 << row)
    syn = p_in ^ p_calc
    overall_err = code72.bit_count() & 1
    err_single = (overall_err == 1)
    err_double = (overall_err == 0) and (syn != 0)
    if err_single and syn in syn_to_bit:
        d ^= (1 << syn_to_bit[syn])
    return d, err_single, err_double


if __name__ == "__main__":
    cols = construct_h_columns_math()
    masks = derive_parity_masks_from_h(cols)
    check_cols = [1 << b for b in range(7)]
    assert len(set(cols) & set(check_cols)) == 0
    golden = [
        (0x0000000000000000, 0x000000000000000000),
        (0xFFFFFFFFFFFFFFFF, 0x0CFFFFFFFFFFFFFFFF),
        (0xDEADBEEFCAFEBABE, 0x33DEADBEEFCAFEBABE),
        (0x123456789ABCDEF0, 0x35123456789ABCDEF0),
        (0xA5A55A5A01234567, 0x50A5A55A5A01234567),
    ]
    for d_in, exp in golden:
        got = math_encode(d_in, masks)
        assert got == exp, f"Golden mismatch for {hex(d_in)}: got={hex(got)} exp={hex(exp)}"
    # All 72 SBE
    base = math_encode(0xDEADBEEFCAFEBABE, masks)
    for b in range(72):
        d, sbe, dbe = math_decode(base ^ (1 << b), cols, masks)
        assert sbe and not dbe and d == 0xDEADBEEFCAFEBABE
    # All 2,556 DBE
    pairs = list(itertools.combinations(range(72), 2))
    assert len(pairs) == 2556
    for a, b in pairs:
        d, sbe, dbe = math_decode(base ^ (1 << a) ^ (1 << b), cols, masks)
        assert dbe and not sbe
    print("MATH_SECDED_PASS: golden=5/5 sbe=72/72 dbe=2556/2556 masks=" + str([hex(m) for m in masks]))
