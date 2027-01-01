"""Information-theoretic density, LDPC ECC overhead, and smartphone package scaling."""

import math
from typing import Dict

from theory.parameters import (
    ACTIVE_DIE_FRACTION,
    DIES_PER_PACKAGE,
    LDPC_MAX_RBER,
    LDPC_RATE_EFFICIENCY,
    PACKAGE_AREA_MM2,
    PACKAGE_HEIGHT_MM,
    REF_NAND_DENSITY_GB_MM2,
    REF_NAND_TLC_BITS,
    TechnologySpec,
)


def binary_entropy(p: float) -> float:
    """Shannon binary entropy H2(p) in bits."""
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -p * math.log2(p) - (1.0 - p) * math.log2(1.0 - p)


def ldpc_code_rate(rber: float, efficiency: float = LDPC_RATE_EFFICIENCY) -> float:
    """Practical finite-blocklength LDPC code rate estimate for raw BER `rber`.

    Returns 0.0 if `rber` exceeds the practical LDPC decoding cliff.
    Uses C = 1 - H2(rber) scaled by finite-blocklength efficiency.
    """
    rber_clamped = max(0.0, min(0.499999, rber))
    shannon_rate = 1.0 - binary_entropy(rber_clamped)
    # Practical code rate never exceeds 0.96 (minimum parity for UBER < 1e-15)
    rate = min(0.96, shannon_rate * efficiency)
    return max(0.0, rate)


def compute_density_metrics(
    spec: TechnologySpec,
    scenario: str,
    rber: float,
    effective_raw_bits_per_cell: float,
    ldpc_cliff: float = LDPC_MAX_RBER,
) -> Dict[str, float]:
    """Compute raw and net usable areal/volumetric density and smartphone package capacity."""
    ref_tlc_gb_mm2 = REF_NAND_DENSITY_GB_MM2.get(scenario)
    area_ratio = spec.cell_area_ratio_vs_tlc.get(scenario)

    # Raw areal density scales linearly with bits/cell and inversely with cell footprint
    raw_areal_gb_mm2 = ref_tlc_gb_mm2 * (effective_raw_bits_per_cell / REF_NAND_TLC_BITS) / area_ratio

    # ECC rate & over-provisioning
    ecc_correctable = rber <= ldpc_cliff
    code_rate = ldpc_code_rate(rber) if ecc_correctable else 0.0
    net_bits_per_cell = effective_raw_bits_per_cell * code_rate * (1.0 - spec.op_fraction)

    net_areal_gb_mm2 = raw_areal_gb_mm2 * code_rate * (1.0 - spec.op_fraction)

    # Smartphone BGA package volume (9 x 13 x 1.0 mm = 117 mm^3)
    pkg_area = PACKAGE_AREA_MM2.get(scenario)
    pkg_height = PACKAGE_HEIGHT_MM.get(scenario)
    pkg_volume_mm3 = pkg_area * pkg_height
    active_die_area = pkg_area * ACTIVE_DIE_FRACTION.get(scenario)
    dies = DIES_PER_PACKAGE.get(scenario)

    # Total usable Gigabytes (GB = Gb / 8) inside the single smartphone UFS package
    raw_pkg_gb = (raw_areal_gb_mm2 * active_die_area * dies) / 8.0
    net_pkg_gb = (net_areal_gb_mm2 * active_die_area * dies) / 8.0
    net_vol_gb_mm3 = (net_areal_gb_mm2 * active_die_area * dies) / pkg_volume_mm3  # Gb/mm^3

    return {
        "raw_bits_per_cell": round(effective_raw_bits_per_cell, 4),
        "ecc_code_rate": round(code_rate, 4),
        "ecc_parity_overhead_pct": round((1.0 - code_rate) * 100.0, 2) if ecc_correctable else 100.0,
        "ecc_correctable": bool(ecc_correctable),
        "op_fraction_pct": round(spec.op_fraction * 100.0, 2),
        "net_bits_per_cell": round(net_bits_per_cell, 4),
        "raw_areal_gb_mm2": round(raw_areal_gb_mm2, 3),
        "net_areal_gb_mm2": round(net_areal_gb_mm2, 3),
        "net_vol_gb_mm3": round(net_vol_gb_mm3, 3),
        "raw_package_GB": round(raw_pkg_gb, 1),
        "net_package_GB": round(net_pkg_gb, 1),
        "vs_64GB_multiplier": round(net_pkg_gb / 64.0, 2),
    }
