"""Phase 3 Volumetric-Scaling-First Multi-Tier Storage Simulator.

All candidates are bounded by the EXACT SAME JEDEC UFS 4.0/4.1 smartphone package:
- Package footprint: 9 mm x 13 mm = 117.0 mm^2
- Package height:    1.0 mm -> total package volume = 117.0 mm^3
- Usable vertical cavity inside package (after substrate/mold cap): 0.80 mm (800 um)
- Active die footprint inside package: 68% typical (79.56 mm^2)

No candidate is tuned to pass the 1.15x target.
"""

from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from theory.encoding_models import gray_bit_error_factor, scalar_level_centers
from theory.information_density import ldpc_code_rate
from theory.noise_models import arrhenius_acceleration, h4_crossbar_read_margin_factor
from theory.parameters import AuditedParam, LDPC_MAX_RBER, REF_NAND_DENSITY_GB_MM2, REF_NAND_TLC_BITS, TEMP_MOBILE_TYP_K

RESULTS_DIR = ROOT / "simulation" / "results"
ONE_YEAR_S = 365.25 * 24.0 * 3600.0

# Common smartphone UFS 4.0/4.1 package boundary [S1]
PKG_AREA_MM2 = 117.0
PKG_HEIGHT_MM = 1.0
PKG_VOL_MM3 = PKG_AREA_MM2 * PKG_HEIGHT_MM  # 117.0 mm^3
CAVITY_HEIGHT_UM = 800.0                    # Usable height after substrate & mold cap
ACTIVE_DIE_FRAC = 0.68                      # Die area inside BGA package
ACTIVE_DIE_MM2 = PKG_AREA_MM2 * ACTIVE_DIE_FRAC  # 79.56 mm^2


@dataclass(frozen=True)
class ArchSpec:
    id: str
    name: str
    kind: str  # "NAND_DIE" or "BEOL_MULTITIER"
    bits_per_cell_raw: float
    n_levels: int
    cell_area_ratio_vs_tlc: AuditedParam    # Single-tier cell footprint vs 3D TLC NAND cell
    ref_single_tier_gb_mm2_base: float      # Effective 2D density per tier before bits/cell & area ratio
    n_tiers_default: int                    # Memory tiers per die (for BEOL)
    tier_pitch_um: float                    # Vertical pitch per tier (um)
    die_base_thickness_um: float            # Thinned CMOS/Si substrate thickness (um)
    inter_die_spacer_um: float              # DAF/adhesive/bond gap between dies (um)
    periph_area_frac_base: AuditedParam     # Base peripheral CMOS area fraction (1 tier)
    routing_via_frac_per_tier: AuditedParam # Additional routing/via area fraction per added tier
    tier_yield_per_deck: AuditedParam       # Manufacturing yield factor per stacked tier
    defect_redundancy_frac: AuditedParam    # Spare blocks/redundancy overhead fraction
    op_ecc_system_overhead: AuditedParam    # Non-ECC system OP/metadata fraction
    thermal_rise_c_per_tier: AuditedParam   # Extra steady-state delta-T (C) per stacked tier (active write)
    # Electrical / reliability parameters (consistent with Phase 2 noise model)
    mw_v: AuditedParam
    sigma_prog_v: AuditedParam
    sigma_rtn_v: AuditedParam
    sigma_xtalk_v: AuditedParam
    drift_rate_v_per_dec: AuditedParam
    drift_ea_ev: AuditedParam
    endurance_trap_coeff: AuditedParam
    endurance_ref_cycles: AuditedParam
    rectification_ratio: AuditedParam       # Set very high (1e9) if active transistor/selector removes sneak paths
    subarray_side: int
    energy_write_pj_per_raw_bit: AuditedParam
    energy_read_pj_per_raw_bit: AuditedParam
    latency_read_ns: AuditedParam
    latency_write_ns: AuditedParam
    thermal_budget_c: str


def build_phase3_specs() -> Dict[str, ArchSpec]:
    # Reference: single-die 3D NAND (332L BiCS10 TLC = 29 Gb/mm^2 typ, 42 best, 21 worst [S2],[S3])
    # For single BEOL ReRAM tier (4F^2 @ ~20 nm half-pitch): F=20nm -> 4F^2 = 1600 nm^2 -> 625 Mcells/mm^2 = 0.625 Gb/mm^2 (1b/cell)
    # WAIT: that single-plane 2D density MUST be multiplied by stacked BEOL decks!
    # At F=15 nm, 4F^2 = 900 nm^2 -> 1.11 Gb/mm^2 per 1-bit deck; at F=12 nm, 4F^2 = 576 nm^2 -> 1.74 Gb/mm^2 per 1-bit deck.
    # Let's use realistic advanced node F=15 nm (1.11 Gb/mm^2 per 1-bit deck) so we DON'T cheat with 2010 pitch or magic density!
    # That immediately reveals how many BEOL decks (e.g., 32-128!) are required to beat a single 332L 3D NAND die!
    reram_1bit_deck_gb_mm2 = 1.11  # Verified arithmetic: 1 / (4 * (15e-6 mm)^2) = 1.111e9 cells/mm^2 = 1.11 Gb/mm^2

    return {
        "QLC_NAND": ArchSpec(
            id="QLC_NAND",
            name="Commercial 3D QLC NAND (Baseline)",
            kind="NAND_DIE",
            bits_per_cell_raw=4.0,
            n_levels=16,
            cell_area_ratio_vs_tlc=AuditedParam(1.0, 0.95, 1.05, "ratio", "VERIFIED", "[S2],[S3]"),
            ref_single_tier_gb_mm2_base=29.0,  # BiCS10 TLC ref (multiplied by 4/3 inside model)
            n_tiers_default=1,
            tier_pitch_um=0.0,
            die_base_thickness_um=40.0,        # Thinned 25-50 um commercial die [R10]
            inter_die_spacer_um=12.0,          # DAF adhesive film
            periph_area_frac_base=AuditedParam(0.08, 0.06, 0.12, "frac", "ESTIMATED", "[S3]", "CBA/CuA bonded peripheral CMOS"),
            routing_via_frac_per_tier=AuditedParam(0.0, 0.0, 0.0, "frac", "VERIFIED", "[S3]", "Included in 3D NAND ref density"),
            tier_yield_per_deck=AuditedParam(0.95, 0.98, 0.88, "frac", "ESTIMATED", "Phase3", "Mature wafer-level NAND yield"),
            defect_redundancy_frac=AuditedParam(0.04, 0.025, 0.07, "frac", "ESTIMATED", "[R10]"),
            op_ecc_system_overhead=AuditedParam(0.14, 0.10, 0.18, "frac", "CONSENSUS_RANGE", "[R10]"),
            thermal_rise_c_per_tier=AuditedParam(0.4, 0.2, 0.8, "C", "ESTIMATED", "Phase3"),
            mw_v=AuditedParam(6.0, 6.5, 5.5, "V", "CONSENSUS_RANGE", "[S2]"),
            sigma_prog_v=AuditedParam(0.055, 0.042, 0.072, "V", "ESTIMATED", "[R10]"),
            sigma_rtn_v=AuditedParam(0.025, 0.018, 0.036, "V", "ESTIMATED", "[R10]"),
            sigma_xtalk_v=AuditedParam(0.035, 0.025, 0.050, "V", "ESTIMATED", "[R10]"),
            drift_rate_v_per_dec=AuditedParam(0.022, 0.015, 0.035, "V/dec", "ESTIMATED", "[R10]"),
            drift_ea_ev=AuditedParam(0.70, 0.80, 0.55, "eV", "CONSENSUS_RANGE", "[R10]"),
            endurance_trap_coeff=AuditedParam(0.0045, 0.0030, 0.0070, "V", "ESTIMATED", "[R10]"),
            endurance_ref_cycles=AuditedParam(1.0e3, 3.0e3, 5.0e2, "cycles", "CONSENSUS_RANGE", "[S4],[R10]"),
            rectification_ratio=AuditedParam(1e9, 1e9, 1e9, "ratio", "VERIFIED", "[S2]", "Active vertical string gates"),
            subarray_side=1024,
            energy_write_pj_per_raw_bit=AuditedParam(18.0, 12.0, 26.0, "pJ/bit", "ESTIMATED", "[S1]"),
            energy_read_pj_per_raw_bit=AuditedParam(1.2, 0.8, 1.8, "pJ/bit", "ESTIMATED", "[S1]"),
            latency_read_ns=AuditedParam(55000.0, 35000.0, 85000.0, "ns", "CONSENSUS_RANGE", "[R10]"),
            latency_write_ns=AuditedParam(1.8e6, 1.0e6, 3.0e6, "ns", "CONSENSUS_RANGE", "[R10]"),
            thermal_budget_c="FEOL ~900-1050 C (separate wafer)",
        ),
        "PLC_NAND": ArchSpec(
            id="PLC_NAND",
            name="3D PLC NAND (R&D Baseline)",
            kind="NAND_DIE",
            bits_per_cell_raw=5.0,
            n_levels=32,
            cell_area_ratio_vs_tlc=AuditedParam(1.0, 0.95, 1.05, "ratio", "ESTIMATED", "[S2]"),
            ref_single_tier_gb_mm2_base=29.0,
            n_tiers_default=1,
            tier_pitch_um=0.0,
            die_base_thickness_um=40.0,
            inter_die_spacer_um=12.0,
            periph_area_frac_base=AuditedParam(0.09, 0.07, 0.14, "frac", "ESTIMATED", "[S2]"),
            routing_via_frac_per_tier=AuditedParam(0.0, 0.0, 0.0, "frac", "ESTIMATED", "[S2]"),
            tier_yield_per_deck=AuditedParam(0.90, 0.95, 0.78, "frac", "ESTIMATED", "Phase3"),
            defect_redundancy_frac=AuditedParam(0.06, 0.04, 0.10, "frac", "ESTIMATED", "[R10]"),
            op_ecc_system_overhead=AuditedParam(0.18, 0.14, 0.24, "frac", "ESTIMATED", "[R10]"),
            thermal_rise_c_per_tier=AuditedParam(0.5, 0.25, 0.9, "C", "ESTIMATED", "Phase3"),
            mw_v=AuditedParam(6.2, 6.8, 5.6, "V", "ESTIMATED", "[S2]"),
            sigma_prog_v=AuditedParam(0.042, 0.032, 0.058, "V", "ESTIMATED", "[R10]"),
            sigma_rtn_v=AuditedParam(0.025, 0.018, 0.036, "V", "ESTIMATED", "[R10]"),
            sigma_xtalk_v=AuditedParam(0.032, 0.022, 0.048, "V", "ESTIMATED", "[R10]"),
            drift_rate_v_per_dec=AuditedParam(0.022, 0.015, 0.035, "V/dec", "ESTIMATED", "[R10]"),
            drift_ea_ev=AuditedParam(0.70, 0.80, 0.55, "eV", "CONSENSUS_RANGE", "[R10]"),
            endurance_trap_coeff=AuditedParam(0.0055, 0.0035, 0.0080, "V", "ESTIMATED", "[R10]"),
            endurance_ref_cycles=AuditedParam(3.0e2, 8.0e2, 1.5e2, "cycles", "ESTIMATED", "[R10]"),
            rectification_ratio=AuditedParam(1e9, 1e9, 1e9, "ratio", "VERIFIED", "[S2]"),
            subarray_side=1024,
            energy_write_pj_per_raw_bit=AuditedParam(28.0, 20.0, 42.0, "pJ/bit", "ESTIMATED", "[R10]"),
            energy_read_pj_per_raw_bit=AuditedParam(2.0, 1.3, 3.0, "pJ/bit", "ESTIMATED", "[R10]"),
            latency_read_ns=AuditedParam(80000.0, 50000.0, 140000.0, "ns", "ESTIMATED", "[R10]"),
            latency_write_ns=AuditedParam(4.0e6, 2.5e6, 7.0e6, "ns", "ESTIMATED", "[R10]"),
            thermal_budget_c="FEOL ~900-1050 C",
        ),
        "H4_SINGLE": ArchSpec(
            id="H4_SINGLE",
            name="H4 SR-VRx Single-Tier (2-bit)",
            kind="BEOL_MULTITIER",
            bits_per_cell_raw=2.0,
            n_levels=4,
            cell_area_ratio_vs_tlc=AuditedParam(1.0, 0.85, 1.15, "ratio", "ESTIMATED", "[R9]"),
            ref_single_tier_gb_mm2_base=reram_1bit_deck_gb_mm2,
            n_tiers_default=1,
            tier_pitch_um=0.18,
            die_base_thickness_um=35.0,
            inter_die_spacer_um=10.0,
            periph_area_frac_base=AuditedParam(0.14, 0.10, 0.20, "frac", "ESTIMATED", "[R9]"),
            routing_via_frac_per_tier=AuditedParam(0.008, 0.004, 0.015, "frac", "ESTIMATED", "Phase3"),
            tier_yield_per_deck=AuditedParam(0.992, 0.997, 0.978, "frac", "ESTIMATED", "Phase3"),
            defect_redundancy_frac=AuditedParam(0.05, 0.03, 0.09, "frac", "ESTIMATED", "Phase3"),
            op_ecc_system_overhead=AuditedParam(0.06, 0.04, 0.10, "frac", "ESTIMATED", "Phase3"),
            thermal_rise_c_per_tier=AuditedParam(0.35, 0.20, 0.65, "C", "ESTIMATED", "Phase3"),
            mw_v=AuditedParam(2.8, 3.4, 2.1, "V_eq", "ESTIMATED", "[R9]"),
            sigma_prog_v=AuditedParam(0.14, 0.08, 0.24, "V_eq", "ESTIMATED", "[R9]"),
            sigma_rtn_v=AuditedParam(0.045, 0.028, 0.075, "V_eq", "ESTIMATED", "[R9]"),
            sigma_xtalk_v=AuditedParam(0.055, 0.028, 0.100, "V_eq", "HYPOTHETICAL", "[R9]"),
            drift_rate_v_per_dec=AuditedParam(0.032, 0.018, 0.055, "V_eq/dec", "ESTIMATED", "[R9]"),
            drift_ea_ev=AuditedParam(0.62, 0.78, 0.45, "eV", "ESTIMATED", "[R10]"),
            endurance_trap_coeff=AuditedParam(0.009, 0.005, 0.015, "V_eq", "ESTIMATED", "[R9]"),
            endurance_ref_cycles=AuditedParam(5.0e5, 1.0e6, 1.0e5, "cycles", "VERIFIED", "[R9]"),
            rectification_ratio=AuditedParam(1.0e4, 1.0e5, 1.0e3, "ratio", "VERIFIED", "[R9]"),
            subarray_side=1024,
            energy_write_pj_per_raw_bit=AuditedParam(1.8, 0.8, 4.2, "pJ/bit", "ESTIMATED", "[R9]"),
            energy_read_pj_per_raw_bit=AuditedParam(0.35, 0.15, 0.90, "pJ/bit", "ESTIMATED", "[R9]"),
            latency_read_ns=AuditedParam(120.0, 45.0, 400.0, "ns", "ESTIMATED", "[R9]"),
            latency_write_ns=AuditedParam(150.0, 60.0, 450.0, "ns", "ESTIMATED", "[R9]"),
            thermal_budget_c="BEOL <=400 C",
        ),
        "H4_SLC_MULTI": ArchSpec(
            id="H4_SLC_MULTI",
            name="A1: H4 SR-VRx Multi-Tier (1-bit SLC, 64-deck)",
            kind="BEOL_MULTITIER",
            bits_per_cell_raw=1.0,
            n_levels=2,
            cell_area_ratio_vs_tlc=AuditedParam(1.0, 0.85, 1.15, "ratio", "ESTIMATED", "[R9]"),
            ref_single_tier_gb_mm2_base=reram_1bit_deck_gb_mm2,
            n_tiers_default=64,
            tier_pitch_um=0.18,
            die_base_thickness_um=35.0,
            inter_die_spacer_um=10.0,
            periph_area_frac_base=AuditedParam(0.14, 0.10, 0.20, "frac", "ESTIMATED", "[R9]"),
            routing_via_frac_per_tier=AuditedParam(0.008, 0.004, 0.015, "frac", "ESTIMATED", "Phase3"),
            tier_yield_per_deck=AuditedParam(0.992, 0.997, 0.978, "frac", "HYPOTHETICAL", "Phase3", "Requires ALD defect control across 64 decks"),
            defect_redundancy_frac=AuditedParam(0.06, 0.035, 0.11, "frac", "ESTIMATED", "Phase3"),
            op_ecc_system_overhead=AuditedParam(0.05, 0.03, 0.09, "frac", "ESTIMATED", "Phase3"),
            thermal_rise_c_per_tier=AuditedParam(0.28, 0.15, 0.55, "C", "ESTIMATED", "Phase3"),
            mw_v=AuditedParam(2.8, 3.4, 2.1, "V_eq", "ESTIMATED", "[R9]"),
            sigma_prog_v=AuditedParam(0.18, 0.10, 0.30, "V_eq", "ESTIMATED", "[R9]"),
            sigma_rtn_v=AuditedParam(0.050, 0.030, 0.085, "V_eq", "ESTIMATED", "[R9]"),
            sigma_xtalk_v=AuditedParam(0.055, 0.028, 0.100, "V_eq", "HYPOTHETICAL", "[R9]"),
            drift_rate_v_per_dec=AuditedParam(0.032, 0.018, 0.055, "V_eq/dec", "ESTIMATED", "[R9]"),
            drift_ea_ev=AuditedParam(0.62, 0.78, 0.45, "eV", "ESTIMATED", "[R10]"),
            endurance_trap_coeff=AuditedParam(0.007, 0.004, 0.012, "V_eq", "ESTIMATED", "[R9]"),
            endurance_ref_cycles=AuditedParam(1.0e6, 5.0e6, 2.0e5, "cycles", "ESTIMATED", "[R9]"),
            rectification_ratio=AuditedParam(1.0e4, 1.0e5, 1.0e3, "ratio", "VERIFIED", "[R9]"),
            subarray_side=1024,
            energy_write_pj_per_raw_bit=AuditedParam(1.2, 0.5, 2.8, "pJ/bit", "ESTIMATED", "[R9]"),
            energy_read_pj_per_raw_bit=AuditedParam(0.25, 0.12, 0.65, "pJ/bit", "ESTIMATED", "[R9]"),
            latency_read_ns=AuditedParam(80.0, 35.0, 260.0, "ns", "ESTIMATED", "[R9]"),
            latency_write_ns=AuditedParam(100.0, 45.0, 320.0, "ns", "ESTIMATED", "[R9]"),
            thermal_budget_c="BEOL <=400 C",
        ),
        "H4_2BIT_MULTI": ArchSpec(
            id="H4_2BIT_MULTI",
            name="A2: H4 SR-VRx Multi-Tier (2-bit MLC, 64-deck)",
            kind="BEOL_MULTITIER",
            bits_per_cell_raw=2.0,
            n_levels=4,
            cell_area_ratio_vs_tlc=AuditedParam(1.0, 0.85, 1.15, "ratio", "ESTIMATED", "[R9]"),
            ref_single_tier_gb_mm2_base=reram_1bit_deck_gb_mm2,
            n_tiers_default=64,
            tier_pitch_um=0.18,
            die_base_thickness_um=35.0,
            inter_die_spacer_um=10.0,
            periph_area_frac_base=AuditedParam(0.14, 0.10, 0.20, "frac", "ESTIMATED", "[R9]"),
            routing_via_frac_per_tier=AuditedParam(0.008, 0.004, 0.015, "frac", "ESTIMATED", "Phase3"),
            tier_yield_per_deck=AuditedParam(0.992, 0.997, 0.978, "frac", "HYPOTHETICAL", "Phase3"),
            defect_redundancy_frac=AuditedParam(0.06, 0.035, 0.11, "frac", "ESTIMATED", "Phase3"),
            op_ecc_system_overhead=AuditedParam(0.06, 0.04, 0.10, "frac", "ESTIMATED", "Phase3"),
            thermal_rise_c_per_tier=AuditedParam(0.35, 0.20, 0.65, "C", "ESTIMATED", "Phase3"),
            mw_v=AuditedParam(2.8, 3.4, 2.1, "V_eq", "ESTIMATED", "[R9]"),
            sigma_prog_v=AuditedParam(0.14, 0.08, 0.24, "V_eq", "ESTIMATED", "[R9]"),
            sigma_rtn_v=AuditedParam(0.045, 0.028, 0.075, "V_eq", "ESTIMATED", "[R9]"),
            sigma_xtalk_v=AuditedParam(0.055, 0.028, 0.100, "V_eq", "HYPOTHETICAL", "[R9]"),
            drift_rate_v_per_dec=AuditedParam(0.032, 0.018, 0.055, "V_eq/dec", "ESTIMATED", "[R9]"),
            drift_ea_ev=AuditedParam(0.62, 0.78, 0.45, "eV", "ESTIMATED", "[R10]"),
            endurance_trap_coeff=AuditedParam(0.009, 0.005, 0.015, "V_eq", "ESTIMATED", "[R9]"),
            endurance_ref_cycles=AuditedParam(5.0e5, 1.0e6, 1.0e5, "cycles", "VERIFIED", "[R9]"),
            rectification_ratio=AuditedParam(1.0e4, 1.0e5, 1.0e3, "ratio", "VERIFIED", "[R9]"),
            subarray_side=1024,
            energy_write_pj_per_raw_bit=AuditedParam(1.8, 0.8, 4.2, "pJ/bit", "ESTIMATED", "[R9]"),
            energy_read_pj_per_raw_bit=AuditedParam(0.35, 0.15, 0.90, "pJ/bit", "ESTIMATED", "[R9]"),
            latency_read_ns=AuditedParam(120.0, 45.0, 400.0, "ns", "ESTIMATED", "[R9]"),
            latency_write_ns=AuditedParam(150.0, 60.0, 450.0, "ns", "ESTIMATED", "[R9]"),
            thermal_budget_c="BEOL <=400 C",
        ),
        "B_BEOL_1T1R": ArchSpec(
            id="B_BEOL_1T1R",
            name="B: Low-Temp BEOL Oxide-Channel 1T-1R (1-bit, 32-deck)",
            kind="BEOL_MULTITIER",
            bits_per_cell_raw=1.0,
            n_levels=2,
            cell_area_ratio_vs_tlc=AuditedParam(1.85, 1.50, 2.30, "ratio", "ESTIMATED", "Phase3", "Oxide-channel selector transistor area tax (~7-8F^2)"),
            ref_single_tier_gb_mm2_base=reram_1bit_deck_gb_mm2,
            n_tiers_default=32,
            tier_pitch_um=0.28,
            die_base_thickness_um=35.0,
            inter_die_spacer_um=10.0,
            periph_area_frac_base=AuditedParam(0.12, 0.08, 0.16, "frac", "ESTIMATED", "Phase3"),
            routing_via_frac_per_tier=AuditedParam(0.011, 0.006, 0.020, "frac", "ESTIMATED", "Phase3"),
            tier_yield_per_deck=AuditedParam(0.988, 0.994, 0.970, "frac", "ESTIMATED", "Phase3"),
            defect_redundancy_frac=AuditedParam(0.05, 0.03, 0.09, "frac", "ESTIMATED", "Phase3"),
            op_ecc_system_overhead=AuditedParam(0.05, 0.03, 0.08, "frac", "ESTIMATED", "Phase3"),
            thermal_rise_c_per_tier=AuditedParam(0.22, 0.12, 0.42, "C", "ESTIMATED", "Phase3"),
            mw_v=AuditedParam(3.0, 3.6, 2.3, "V_eq", "ESTIMATED", "[R10]"),
            sigma_prog_v=AuditedParam(0.14, 0.08, 0.22, "V_eq", "ESTIMATED", "[R10]"),
            sigma_rtn_v=AuditedParam(0.040, 0.025, 0.068, "V_eq", "ESTIMATED", "[R10]"),
            sigma_xtalk_v=AuditedParam(0.022, 0.012, 0.040, "V_eq", "ESTIMATED", "Phase3", "Active transistor suppresses sneak paths"),
            drift_rate_v_per_dec=AuditedParam(0.028, 0.016, 0.048, "V_eq/dec", "ESTIMATED", "[R10]"),
            drift_ea_ev=AuditedParam(0.65, 0.80, 0.48, "eV", "ESTIMATED", "[R10]"),
            endurance_trap_coeff=AuditedParam(0.006, 0.0035, 0.010, "V_eq", "ESTIMATED", "[R10]"),
            endurance_ref_cycles=AuditedParam(1.0e7, 1.0e8, 1.0e6, "cycles", "CONSENSUS_RANGE", "[R10]"),
            rectification_ratio=AuditedParam(1e8, 1e8, 1e8, "ratio", "VERIFIED", "Phase3", "1T selector eliminates sneak path"),
            subarray_side=1024,
            energy_write_pj_per_raw_bit=AuditedParam(0.95, 0.45, 2.20, "pJ/bit", "ESTIMATED", "[R10]"),
            energy_read_pj_per_raw_bit=AuditedParam(0.18, 0.09, 0.40, "pJ/bit", "ESTIMATED", "[R10]"),
            latency_read_ns=AuditedParam(25.0, 10.0, 60.0, "ns", "CONSENSUS_RANGE", "[R10]"),
            latency_write_ns=AuditedParam(40.0, 18.0, 110.0, "ns", "CONSENSUS_RANGE", "[R10]"),
            thermal_budget_c="BEOL <=350-400 C (IGZO/IWO)",
        ),
        "C_HYBRID_OTS_1S1R": ArchSpec(
            id="C_HYBRID_OTS_1S1R",
            name="C: Hybrid CMOS + 1S1R OTS Crossbar (1-bit, 64-deck)",
            kind="BEOL_MULTITIER",
            bits_per_cell_raw=1.0,
            n_levels=2,
            cell_area_ratio_vs_tlc=AuditedParam(1.05, 0.92, 1.25, "ratio", "ESTIMATED", "[P2]", "4F^2 1S1R vertical pore"),
            ref_single_tier_gb_mm2_base=reram_1bit_deck_gb_mm2,
            n_tiers_default=64,
            tier_pitch_um=0.22,
            die_base_thickness_um=35.0,
            inter_die_spacer_um=10.0,
            periph_area_frac_base=AuditedParam(0.13, 0.09, 0.18, "frac", "ESTIMATED", "Phase3"),
            routing_via_frac_per_tier=AuditedParam(0.009, 0.005, 0.016, "frac", "ESTIMATED", "Phase3"),
            tier_yield_per_deck=AuditedParam(0.985, 0.993, 0.965, "frac", "HYPOTHETICAL", "Phase3", "ALD chalcogenide OTS stoichiometry sensitivity"),
            defect_redundancy_frac=AuditedParam(0.06, 0.035, 0.11, "frac", "ESTIMATED", "Phase3"),
            op_ecc_system_overhead=AuditedParam(0.05, 0.03, 0.09, "frac", "ESTIMATED", "Phase3"),
            thermal_rise_c_per_tier=AuditedParam(0.45, 0.25, 0.85, "C", "ESTIMATED", "Phase3", "OTS/Joule-heat thermal crosstalk"),
            mw_v=AuditedParam(3.0, 3.5, 2.2, "V_eq", "ESTIMATED", "[R10]"),
            sigma_prog_v=AuditedParam(0.12, 0.07, 0.20, "V_eq", "ESTIMATED", "[R10]"),
            sigma_rtn_v=AuditedParam(0.038, 0.024, 0.064, "V_eq", "ESTIMATED", "[R10]"),
            sigma_xtalk_v=AuditedParam(0.065, 0.032, 0.120, "V_eq", "ESTIMATED", "Phase3", "Thermal crosstalk shifts neighbor OTS Vth"),
            drift_rate_v_per_dec=AuditedParam(0.026, 0.015, 0.045, "V_eq/dec", "ESTIMATED", "[R10]"),
            drift_ea_ev=AuditedParam(0.64, 0.78, 0.46, "eV", "ESTIMATED", "[R10]"),
            endurance_trap_coeff=AuditedParam(0.006, 0.0035, 0.010, "V_eq", "ESTIMATED", "[R10]"),
            endurance_ref_cycles=AuditedParam(5.0e6, 2.0e7, 5.0e5, "cycles", "ESTIMATED", "[R10]"),
            rectification_ratio=AuditedParam(1.0e5, 1.0e6, 1.0e4, "ratio", "ESTIMATED", "Phase3", "Discrete OTS selector"),
            subarray_side=1024,
            energy_write_pj_per_raw_bit=AuditedParam(2.4, 1.1, 5.0, "pJ/bit", "ESTIMATED", "[R10]"),
            energy_read_pj_per_raw_bit=AuditedParam(0.30, 0.14, 0.70, "pJ/bit", "ESTIMATED", "[R10]"),
            latency_read_ns=AuditedParam(50.0, 20.0, 140.0, "ns", "ESTIMATED", "[R10]"),
            latency_write_ns=AuditedParam(80.0, 35.0, 200.0, "ns", "ESTIMATED", "[R10]"),
            thermal_budget_c="BEOL <=400-450 C (chalcogenide cap)",
        ),
        "D_SHARED_PERIPH_M3D": ArchSpec(
            id="D_SHARED_PERIPH_M3D",
            name="D: Shared-Peripheral M3D SR-VRx (1-bit, 64-deck)",
            kind="BEOL_MULTITIER",
            bits_per_cell_raw=1.0,
            n_levels=2,
            cell_area_ratio_vs_tlc=AuditedParam(1.0, 0.85, 1.15, "ratio", "ESTIMATED", "[R9]"),
            ref_single_tier_gb_mm2_base=reram_1bit_deck_gb_mm2,
            n_tiers_default=64,
            tier_pitch_um=0.18,
            die_base_thickness_um=35.0,
            inter_die_spacer_um=10.0,
            periph_area_frac_base=AuditedParam(0.05, 0.035, 0.08, "frac", "HYPOTHETICAL", "Phase3", "Interleaved CMOS-under-array shared mux/sense"),
            routing_via_frac_per_tier=AuditedParam(0.0045, 0.0025, 0.009, "frac", "HYPOTHETICAL", "Phase3", "Shared vertical pillar/wordline muxing"),
            tier_yield_per_deck=AuditedParam(0.992, 0.997, 0.978, "frac", "HYPOTHETICAL", "Phase3"),
            defect_redundancy_frac=AuditedParam(0.06, 0.035, 0.11, "frac", "ESTIMATED", "Phase3"),
            op_ecc_system_overhead=AuditedParam(0.05, 0.03, 0.09, "frac", "ESTIMATED", "Phase3"),
            thermal_rise_c_per_tier=AuditedParam(0.28, 0.15, 0.55, "C", "ESTIMATED", "Phase3"),
            mw_v=AuditedParam(2.8, 3.4, 2.1, "V_eq", "ESTIMATED", "[R9]"),
            sigma_prog_v=AuditedParam(0.18, 0.10, 0.30, "V_eq", "ESTIMATED", "[R9]"),
            sigma_rtn_v=AuditedParam(0.050, 0.030, 0.085, "V_eq", "ESTIMATED", "[R9]"),
            sigma_xtalk_v=AuditedParam(0.055, 0.028, 0.100, "V_eq", "HYPOTHETICAL", "[R9]"),
            drift_rate_v_per_dec=AuditedParam(0.032, 0.018, 0.055, "V_eq/dec", "ESTIMATED", "[R9]"),
            drift_ea_ev=AuditedParam(0.62, 0.78, 0.45, "eV", "ESTIMATED", "[R10]"),
            endurance_trap_coeff=AuditedParam(0.007, 0.004, 0.012, "V_eq", "ESTIMATED", "[R9]"),
            endurance_ref_cycles=AuditedParam(1.0e6, 5.0e6, 2.0e5, "cycles", "ESTIMATED", "[R9]"),
            rectification_ratio=AuditedParam(1.0e4, 1.0e5, 1.0e3, "ratio", "VERIFIED", "[R9]"),
            subarray_side=1024,
            energy_write_pj_per_raw_bit=AuditedParam(1.15, 0.48, 2.6, "pJ/bit", "ESTIMATED", "[R9]"),
            energy_read_pj_per_raw_bit=AuditedParam(0.24, 0.11, 0.60, "pJ/bit", "ESTIMATED", "[R9]"),
            latency_read_ns=AuditedParam(90.0, 40.0, 290.0, "ns", "ESTIMATED", "[R9]"),
            latency_write_ns=AuditedParam(110.0, 50.0, 350.0, "ns", "ESTIMATED", "[R9]"),
            thermal_budget_c="BEOL <=400 C (shared M3D CMOS-under-array)",
        ),
    }


def simulate_arch(
    spec: ArchSpec,
    scenario: str,
    n_tiers_override: int | None = None,
    cycles: float = 1e4,
    n_cells: int = 40000,
    seed: int = 20270301,
) -> Dict[str, Any]:
    """Compute full package-bounded volumetric density, reliability, yield, and thermal metrics."""
    rng = np.random.default_rng(seed)
    n_tiers = n_tiers_override if n_tiers_override is not None else spec.n_tiers_default

    # 1. Die height and number of stacked dies fitting inside the 800 um UFS cavity
    if spec.kind == "NAND_DIE":
        die_height_um = spec.die_base_thickness_um + spec.inter_die_spacer_um
        n_dies = int(math.floor(CAVITY_HEIGHT_UM / die_height_um))
        raw_die_gb_mm2 = (spec.ref_single_tier_gb_mm2_base * (spec.bits_per_cell_raw / REF_NAND_TLC_BITS)) / spec.cell_area_ratio_vs_tlc.get(scenario)
        periph_frac = spec.periph_area_frac_base.get(scenario)
        routing_frac = 0.0
        array_area_eff = max(0.05, 1.0 - periph_frac)
        raw_die_gb_mm2_after_overhead = raw_die_gb_mm2 * array_area_eff
        yield_stack = spec.tier_yield_per_deck.get(scenario)
        temp_k = TEMP_MOBILE_TYP_K + spec.thermal_rise_c_per_tier.get(scenario) * min(n_dies, 12)
        eval_cycles = 1e3 if spec.id == "QLC_NAND" else (3e2 if spec.id == "PLC_NAND" else cycles)
    else:
        stack_height_um = n_tiers * spec.tier_pitch_um
        die_height_um = spec.die_base_thickness_um + stack_height_um + spec.inter_die_spacer_um
        n_dies = int(math.floor(CAVITY_HEIGHT_UM / die_height_um))
        periph_frac = spec.periph_area_frac_base.get(scenario)
        routing_frac = spec.routing_via_frac_per_tier.get(scenario) * max(0, n_tiers - 1)
        # Overhead cannot exceed 1.0 (beyond which tiers stop fitting/routing)
        array_area_eff = max(0.0, 1.0 - periph_frac - routing_frac)
        raw_tier_gb_mm2 = (spec.ref_single_tier_gb_mm2_base * spec.bits_per_cell_raw) / spec.cell_area_ratio_vs_tlc.get(scenario)
        raw_die_gb_mm2 = raw_tier_gb_mm2 * n_tiers
        raw_die_gb_mm2_after_overhead = raw_die_gb_mm2 * array_area_eff
        # Cumulative yield with redundancy mitigating single-deck defects mildly
        y_deck = spec.tier_yield_per_deck.get(scenario)
        yield_stack = y_deck ** (n_tiers ** 0.72)  # Sub-linear exponent reflects spare-block/deck repair
        temp_k = TEMP_MOBILE_TYP_K + spec.thermal_rise_c_per_tier.get(scenario) * math.sqrt(n_tiers)
        eval_cycles = cycles

    # 2. Monte Carlo reliability (consistent with Phase 2 noise & 85% adaptive Vref model)
    mw = spec.mw_v.get(scenario)
    rr = spec.rectification_ratio.get(scenario)
    sneak_factor = h4_crossbar_read_margin_factor(rr, spec.subarray_side) if rr < 1e7 else 1.0
    log_c = max(0.0, math.log10(max(1.0, eval_cycles)))
    wear_ratio = max(0.0, eval_cycles / max(1.0, spec.endurance_ref_cycles.get(scenario)))
    mw_eff = mw * sneak_factor * (1.0 - min(0.65, 0.004 * (log_c ** 1.3) + 0.08 * max(0.0, wear_ratio - 1.0) ** 0.85))

    ea = spec.drift_ea_ev.get(scenario)
    accel = arrhenius_acceleration(temp_k, TEMP_MOBILE_TYP_K, ea)
    log_t = math.log10(max(1.0, ONE_YEAR_S * accel))
    drift_rate = spec.drift_rate_v_per_dec.get(scenario)
    drift_common_mean = drift_rate * log_t * 0.12
    drift_random_sigma = drift_rate * log_t * 0.18
    sigma_wear = spec.endurance_trap_coeff.get(scenario) * (log_c ** 2) * (1.0 + 2.5 * max(0.0, wear_ratio - 1.0) ** 1.15)
    sigma_tot = math.sqrt(
        spec.sigma_prog_v.get(scenario) ** 2
        + spec.sigma_rtn_v.get(scenario) ** 2
        + spec.sigma_xtalk_v.get(scenario) ** 2
        + sigma_wear ** 2
        + drift_random_sigma ** 2
    )

    centers = scalar_level_centers(mw_eff, spec.n_levels)
    tx_idx = rng.integers(0, spec.n_levels, size=n_cells)
    v_target = centers[tx_idx]
    drift_sign = np.where(v_target >= 0, -1.0, 1.0)
    v_rx = v_target + drift_common_mean * drift_sign + rng.normal(0.0, sigma_tot, size=n_cells)
    spacing = mw_eff / max(1, spec.n_levels - 1)
    boundaries = centers[:-1] + 0.5 * spacing
    rx_idx = np.searchsorted(boundaries, v_rx)
    ser = float(np.mean(rx_idx != tx_idx))
    rber = ser * gray_bit_error_factor(spec.n_levels)

    # 3. ECC, redundancy, OP, and yield-adjusted net volumetric density (Gb/mm^3)
    ecc_ok = rber <= LDPC_MAX_RBER
    ecc_rate = ldpc_code_rate(rber) if ecc_ok else 0.0
    red_keep = 1.0 - spec.defect_redundancy_frac.get(scenario)
    op_keep = 1.0 - spec.op_ecc_system_overhead.get(scenario)

    raw_pkg_gb = raw_die_gb_mm2 * ACTIVE_DIE_MM2 * n_dies          # Total raw Gb in package
    raw_vol_gb_mm3 = raw_pkg_gb / PKG_VOL_MM3

    net_die_gb_mm2 = raw_die_gb_mm2_after_overhead * ecc_rate * red_keep * op_keep * yield_stack
    net_pkg_gb = net_die_gb_mm2 * ACTIVE_DIE_MM2 * n_dies          # Usable Gb in package
    net_vol_gb_mm3 = net_pkg_gb / PKG_VOL_MM3
    net_pkg_GB = net_pkg_gb / 8.0

    raw_to_net = (raw_die_gb_mm2 / max(1e-6, net_die_gb_mm2)) if net_die_gb_mm2 > 0 else None
    ew_net = spec.energy_write_pj_per_raw_bit.get(scenario) * raw_to_net if raw_to_net else None
    er_net = spec.energy_read_pj_per_raw_bit.get(scenario) * raw_to_net if raw_to_net else None

    return {
        "id": spec.id,
        "name": spec.name,
        "scenario": scenario,
        "n_tiers_per_die": n_tiers,
        "die_height_um": round(die_height_um, 2),
        "n_dies_in_800um": n_dies,
        "array_area_eff_frac": round(array_area_eff, 4),
        "periph_frac": round(periph_frac, 4),
        "routing_via_frac": round(routing_frac, 4),
        "effective_yield": round(yield_stack, 4),
        "active_temp_c": round(temp_k - 273.15, 2),
        "sneak_factor": round(sneak_factor, 4),
        "eval_cycles": eval_cycles,
        "rber": round(rber, 6),
        "ecc_ok": bool(ecc_ok),
        "ecc_rate": round(ecc_rate, 4),
        "raw_die_gb_mm2": round(raw_die_gb_mm2, 2),
        "net_die_gb_mm2": round(net_die_gb_mm2, 2),
        "raw_vol_gb_mm3": round(raw_vol_gb_mm3, 2),
        "net_vol_gb_mm3": round(net_vol_gb_mm3, 2),
        "net_pkg_GB": round(net_pkg_GB, 1),
        "net_bits_per_cell": round(spec.bits_per_cell_raw * ecc_rate * red_keep * op_keep, 4),
        "energy_write_pj_net": round(ew_net, 3) if ew_net is not None else None,
        "energy_read_pj_net": round(er_net, 3) if er_net is not None else None,
        "read_latency_ns": spec.latency_read_ns.get(scenario),
        "write_latency_ns": spec.latency_write_ns.get(scenario),
        "thermal_budget_c": spec.thermal_budget_c,
    }


def run_phase3() -> Dict[str, Any]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = build_phase3_specs()
    out: Dict[str, Any] = {
        "metadata": {
            "package_mm": "9 x 13 x 1.0",
            "package_vol_mm3": PKG_VOL_MM3,
            "cavity_height_um": CAVITY_HEIGHT_UM,
            "active_die_mm2": round(ACTIVE_DIE_MM2, 2),
            "reram_1bit_deck_pitch_nm": 15,
            "reram_1bit_deck_gb_mm2": 1.11,
            "seed": 20270301,
        },
        "scenarios": {},
        "tier_scaling_sweep": {},
    }

    for sc in ("best", "typical", "worst"):
        out["scenarios"][sc] = {k: simulate_arch(sp, sc) for k, sp in specs.items()}
        qlc_vol = out["scenarios"][sc]["QLC_NAND"]["net_vol_gb_mm3"]
        for k, d in out["scenarios"][sc].items():
            d["vol_ratio_vs_qlc"] = round(d["net_vol_gb_mm3"] / qlc_vol, 3) if qlc_vol > 0 else 0.0

    # Multi-tier scaling sweep (1 to 160 decks) for key BEOL architectures (Typical scenario)
    tier_grid = [1, 4, 8, 16, 24, 32, 48, 64, 80, 96, 128, 160]
    for arch_id in ("H4_SLC_MULTI", "D_SHARED_PERIPH_M3D", "C_HYBRID_OTS_1S1R", "B_BEOL_1T1R"):
        sp = specs[arch_id]
        sweep = []
        for t in tier_grid:
            r = simulate_arch(sp, "typical", n_tiers_override=t, n_cells=25000)
            sweep.append({
                "tiers": t,
                "die_height_um": r["die_height_um"],
                "n_dies": r["n_dies_in_800um"],
                "array_area_eff": r["array_area_eff_frac"],
                "yield": r["effective_yield"],
                "temp_c": r["active_temp_c"],
                "rber": r["rber"],
                "net_vol_gb_mm3": r["net_vol_gb_mm3"],
                "vol_ratio_vs_qlc": round(r["net_vol_gb_mm3"] / max(1e-6, out["scenarios"]["typical"]["QLC_NAND"]["net_vol_gb_mm3"]), 3),
            })
        out["tier_scaling_sweep"][arch_id] = sweep

    out_path = RESULTS_DIR / "PHASE_3_SIMULATION_RESULTS.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== PHASE 3 VOLUMETRIC COMPARISON (Gb/mm^3 inside 117 mm^3 UFS Pkg) ===")
    for sc in ("best", "typical", "worst"):
        print(f"\n[{sc.upper()}]")
        for k, d in out["scenarios"][sc].items():
            print(f"  {k:20s} | tiers={d['n_tiers_per_die']:2d} | dies={d['n_dies_in_800um']:2d} | effArea={d['array_area_eff_frac']:.2f} | Y={d['effective_yield']:.2f} | T={d['active_temp_c']:4.1f}C | rber={d['rber']:.4e} | net={d['net_vol_gb_mm3']:6.2f} Gb/mm3 ({d['vol_ratio_vs_qlc']:.2f}x QLC) | {d['net_pkg_GB']:6.1f} GB")

    print("\n=== PEAK TIER COUNT (TYPICAL) ===")
    for aid, sw in out["tier_scaling_sweep"].items():
        peak = max(sw, key=lambda x: x["net_vol_gb_mm3"])
        print(f"  {aid:20s} | peak @ {peak['tiers']:3d} decks -> {peak['net_vol_gb_mm3']:6.2f} Gb/mm3 ({peak['vol_ratio_vs_qlc']:.2f}x QLC) | Y={peak['yield']:.2f} | effArea={peak['array_area_eff']:.2f} | T={peak['temp_c']:.1f}C | rber={peak['rber']:.4e}")
    return out


if __name__ == "__main__":
    run_phase3()
