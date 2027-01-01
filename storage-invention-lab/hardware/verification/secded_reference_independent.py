"""Independent SECDED(72,64) reference codec parsed directly from SystemVerilog RTL.

Does NOT import rtl_twin_verify.py. Builds the 72-bit parity-check matrix H
independently from the 7 literal hex masks in hardware/rtl/ecc_secded_enc.sv.
"""

from pathlib import Path
import re
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[2]
ENC_SV = ROOT / "hardware" / "rtl" / "ecc_secded_enc.sv"


def load_sv_parity_masks() -> List[int]:
    txt = ENC_SV.read_text(encoding="utf-8")
    matches = re.findall(r"p\[(\d+)\]\s*=\s*\^\(data_in\s*&\s*64'h([0-9A-Fa-f]+)\);", txt)
    if len(matches) != 7:
        raise RuntimeError(f"Expected 7 parity masks in ecc_secded_enc.sv, found {len(matches)}")
    masks = [0] * 7
    for idx_s, hex_s in matches:
        masks[int(idx_s)] = int(hex_s, 16)
    return masks


def build_syndrome_table(masks: List[int]) -> Dict[int, int]:
    """Return mapping: 7-bit syndrome -> data bit index (0..63)."""
    table: Dict[int, int] = {}
    for bit in range(64):
        syn = 0
        for row, m in enumerate(masks):
            if (m >> bit) & 1:
                syn |= (1 << row)
        if syn == 0:
            raise ValueError(f"Data bit {bit} has zero syndrome!")
        if syn in table:
            raise ValueError(f"Syndrome collision between data bit {table[syn]} and {bit}: 0x{syn:02X}")
        table[syn] = bit
    return table


def check_all_72_columns(masks: List[int]) -> Dict[str, object]:
    """Independently check uniqueness and weights of all 72 codeword columns."""
    data_table = build_syndrome_table(masks)
    check_syns = {1 << b: 64 + b for b in range(7)}  # weight-1 check bits
    collisions = []
    for syn, dbit in data_table.items():
        if syn in check_syns:
            collisions.append((dbit, check_syns[syn], syn))
    weights = [syn.bit_count() for syn in data_table.keys()]
    return {
        "unique_data_columns": len(data_table),
        "unique_check_columns": len(check_syns),
        "data_check_collisions": collisions,
        "min_data_col_weight": min(weights),
        "max_data_col_weight": max(weights),
        "even_weight_data_cols": [bit for syn, bit in data_table.items() if syn.bit_count() % 2 == 0],
        "overall_parity_bit": 71,
    }


def indep_encode(data64: int, masks: List[int] | None = None) -> int:
    if masks is None:
        masks = load_sv_parity_masks()
    data64 &= (1 << 64) - 1
    p = 0
    for row, m in enumerate(masks):
        if (data64 & m).bit_count() & 1:
            p |= (1 << row)
    w71 = data64 | (p << 64)
    p_all = w71.bit_count() & 1
    return w71 | (p_all << 71)


def indep_decode(code72: int, masks: List[int] | None = None, table: Dict[int, int] | None = None) -> Tuple[int, bool, bool]:
    """Return (data_out64, err_single, err_double)."""
    if masks is None:
        masks = load_sv_parity_masks()
    if table is None:
        table = build_syndrome_table(masks)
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
    if err_single and syn in table:
        d ^= (1 << table[syn])
    return d, err_single, err_double
