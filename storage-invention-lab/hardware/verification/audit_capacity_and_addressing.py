"""Independent capacity & addressing audit for m3d_memory_controller.sv backing array."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

NUM_BANKS = 4
NUM_LOGICAL_DECKS = 64
NUM_SPARE_DECKS = 4
NUM_PHYS_DECKS = NUM_LOGICAL_DECKS + NUM_SPARE_DECKS  # 68
NUM_PILLARS = 16
NUM_ROWS = 16
NUM_COLS = 16
DATA_BITS = 64
ECC_BITS = 8
CODE_BITS = DATA_BITS + ECC_BITS  # 72


def audit() -> dict:
    total_phys_words = NUM_BANKS * NUM_PHYS_DECKS * NUM_PILLARS * NUM_ROWS * NUM_COLS
    logical_words = NUM_BANKS * NUM_LOGICAL_DECKS * NUM_PILLARS * NUM_ROWS * NUM_COLS
    spare_words = NUM_BANKS * NUM_SPARE_DECKS * NUM_PILLARS * NUM_ROWS * NUM_COLS

    total_phys_bits = total_phys_words * CODE_BITS
    logical_payload_bits = logical_words * DATA_BITS
    ecc_bits_on_logical = logical_words * ECC_BITS
    spare_total_bits = spare_words * CODE_BITS

    return {
        "dimensions": {
            "banks": NUM_BANKS,
            "logical_decks": NUM_LOGICAL_DECKS,
            "spare_decks": NUM_SPARE_DECKS,
            "physical_decks": NUM_PHYS_DECKS,
            "pillars": NUM_PILLARS,
            "rows": NUM_ROWS,
            "cols": NUM_COLS,
        },
        "total_phys_72b_words": total_phys_words,
        "logical_72b_words": logical_words,
        "spare_72b_words": spare_words,
        "total_phys_bits": total_phys_bits,
        "total_phys_MiB": round(total_phys_bits / (8 * 1024 * 1024), 4),
        "logical_payload_bits": logical_payload_bits,
        "logical_payload_MiB": round(logical_payload_bits / (8 * 1024 * 1024), 4),
        "ecc_overhead_pct_of_codeword": round(ECC_BITS / CODE_BITS * 100.0, 2),
        "spare_overhead_pct_of_phys_decks": round(NUM_SPARE_DECKS / NUM_PHYS_DECKS * 100.0, 2),
        "net_payload_efficiency_pct": round(logical_payload_bits / total_phys_bits * 100.0, 2),
        "address_bits_total_logical": 2 + 6 + 4 + 4 + 4,  # 20 bits (1,048,576 words)
    }


if __name__ == "__main__":
    res = audit()
    out = ROOT / "hardware" / "verification" / "phase4_7_capacity_audit.json"
    out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
