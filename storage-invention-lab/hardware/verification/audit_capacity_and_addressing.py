"""Dynamic capacity & addressing audit parsed directly from hardware/rtl/m3d_pkg.sv.

No hardcoded array dimensions — changing m3d_pkg.sv automatically updates the audit.
"""

import json
import math
from pathlib import Path
import re
from typing import Dict

ROOT = Path(__file__).resolve().parents[2]
PKG_SV = ROOT / "hardware" / "rtl" / "m3d_pkg.sv"


def parse_m3d_pkg_params(pkg_path: Path = PKG_SV) -> Dict[str, int]:
    txt = pkg_path.read_text(encoding="utf-8")
    params: Dict[str, int] = {}
    for name, val in re.findall(r"parameter\s+int\s+(\w+)\s*=\s*(\d+)\s*;", txt):
        params[name] = int(val)
    required = ["NUM_BANKS", "NUM_DECKS", "NUM_SPARE_DECKS", "NUM_PILLARS", "NUM_ROWS", "NUM_COLS", "DATA_WIDTH", "ECC_WIDTH"]
    missing = [k for k in required if k not in params]
    if missing:
        raise ValueError(f"Missing parameters in {pkg_path}: {missing}")
    return params


def audit_from_params(p: Dict[str, int]) -> Dict[str, object]:
    banks = p["NUM_BANKS"]
    log_decks = p["NUM_DECKS"]
    spares = p["NUM_SPARE_DECKS"]
    phys_decks = log_decks + spares
    pillars = p["NUM_PILLARS"]
    rows = p["NUM_ROWS"]
    cols = p["NUM_COLS"]
    data_b = p["DATA_WIDTH"]
    ecc_b = p["ECC_WIDTH"]
    code_b = data_b + ecc_b

    total_phys_words = banks * phys_decks * pillars * rows * cols
    logical_words = banks * log_decks * pillars * rows * cols
    spare_words = banks * spares * pillars * rows * cols
    total_phys_bits = total_phys_words * code_b
    logical_payload_bits = logical_words * data_b

    return {
        "source": str(PKG_SV.relative_to(ROOT)),
        "dimensions": {
            "banks": banks,
            "logical_decks": log_decks,
            "spare_decks": spares,
            "physical_decks": phys_decks,
            "pillars": pillars,
            "rows": rows,
            "cols": cols,
            "data_width": data_b,
            "ecc_width": ecc_b,
            "code_width": code_b,
        },
        "address_widths": {
            "bank_w": math.ceil(math.log2(banks)),
            "log_deck_w": math.ceil(math.log2(log_decks)),
            "phys_deck_w": math.ceil(math.log2(phys_decks)),
            "pillar_w": math.ceil(math.log2(pillars)),
            "row_w": math.ceil(math.log2(rows)),
            "col_w": math.ceil(math.log2(cols)),
        },
        "total_phys_words": total_phys_words,
        "logical_words": logical_words,
        "spare_words": spare_words,
        "total_phys_bits": total_phys_bits,
        "total_phys_MiB": round(total_phys_bits / (8 * 1024 * 1024), 4),
        "logical_payload_bits": logical_payload_bits,
        "logical_payload_MiB": round(logical_payload_bits / (8 * 1024 * 1024), 4),
        "ecc_overhead_pct_of_codeword": round(ecc_b / code_b * 100.0, 2),
        "spare_overhead_pct_of_phys_decks": round(spares / phys_decks * 100.0, 2),
        "net_payload_efficiency_pct": round(logical_payload_bits / total_phys_bits * 100.0, 2),
    }


if __name__ == "__main__":
    res = audit_from_params(parse_m3d_pkg_params())
    out = ROOT / "hardware" / "verification" / "phase4_8_capacity_audit.json"
    out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
