"""Audited parameter registry for Phase 2 storage modeling.

Every parameter explicitly declares its epistemic status:
- VERIFIED: Directly sourced from Phase 1 literature/industry specs ([R*]/[S*]).
- CONSENSUS_RANGE: Broad IEEE/IRDS device-physics consensus range ([R10]).
- ESTIMATED: Derived from verified baselines or standard physics scaling.
- HYPOTHETICAL: Unmeasured modeling assumption for H1/H3/H4 (must be swept!).
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple


@dataclass(frozen=True)
class AuditedParam:
    value: float
    low: float   # best-case (typically lower noise / higher capability)
    high: float  # worst-case
    unit: str
    status: str  # VERIFIED | CONSENSUS_RANGE | ESTIMATED | HYPOTHETICAL
    ref: str
    note: str = ""

    def get(self, scenario: str) -> float:
        if scenario == "best":
            return self.low
        if scenario == "worst":
            return self.high
        return self.value


# ---------------------------------------------------------------------------
# Common Smartphone Package Envelope (JEDEC UFS 4.0/4.1, [S1])
# ---------------------------------------------------------------------------
PACKAGE_AREA_MM2 = AuditedParam(117.0, 117.0, 117.0, "mm^2", "VERIFIED", "[S1]", "9 mm x 13 mm BGA")
PACKAGE_HEIGHT_MM = AuditedParam(1.0, 1.0, 1.0, "mm", "VERIFIED", "[S1]", "0.8-1.0 mm standard height")
ACTIVE_DIE_FRACTION = AuditedParam(0.68, 0.75, 0.60, "fraction", "ESTIMATED", "[S1]", "Die area inside BGA mold/substrate")
DIES_PER_PACKAGE = AuditedParam(8.0, 12.0, 8.0, "dies", "ESTIMATED", "[S1]", "Thinned <=50 um dies in <=1.0 mm")

# Reference NAND baseline areal density (2025-2026 commercial/roadmap, [S2]-[S5])
REF_NAND_DENSITY_GB_MM2 = AuditedParam(29.0, 42.0, 21.0, "Gb/mm^2", "VERIFIED", "[S2],[S3]", "BiCS10 TLC >29; G11 target ~42; G9 21")
REF_NAND_TLC_BITS = 3.0

# LDPC hard/soft-decision threshold and system overhead
LDPC_MAX_RBER = 0.015          # ~1.5e-2 typical soft-decision LDPC raw BER budget
LDPC_RATE_EFFICIENCY = 0.88    # Finite-blocklength efficiency factor relative to Shannon capacity (ESTIMATED)
SYSTEM_OP_FRACTION_NAND = 0.14 # Over-provisioning + FTL metadata + bad-block reserve for block-erase NAND (CONSENSUS_RANGE)
SYSTEM_OP_FRACTION_NVM = 0.06  # Lower OP for fine-granularity in-place-overwrite NVM (ESTIMATED)

# Thermal defaults (smartphone passive cooling)
TEMP_ROOM_K = 300.15       # 27 C
TEMP_MOBILE_TYP_K = 328.15 # 55 C typical active SoC/storage region
TEMP_BAKE_WORST_K = 358.15 # 85 C JEDEC/mobile worst-case retention test
K_BOLTZMANN_EV = 8.617333e-5


@dataclass(frozen=True)
class TechnologySpec:
    name: str
    short_id: str
    bits_per_cell_raw: float
    n_levels: int
    memory_window_v: AuditedParam         # Total Vth (or normalized sense) window
    sigma_prog_v: AuditedParam            # Initial programming placement sigma (V)
    sigma_rtn_v: AuditedParam             # Read/RTN + thermal noise sigma (V)
    crosstalk_sigma_v: AuditedParam       # Neighbor cell-to-cell electrostatic interference (V)
    drift_rate_v_per_dec: AuditedParam    # Retention/depolarization drift coefficient @ 55 C (V/decade-s)
    drift_ea_ev: AuditedParam             # Arrhenius activation energy for drift/retention (eV)
    imprint_shift_v: AuditedParam         # Systematic imprint shift at mid-life (V)
    wakeup_shift_v: AuditedParam          # Wake-up window expansion/shift (V)
    endurance_trap_coeff: AuditedParam    # Sigma growth per log10(cycles)^2 or power law (V)
    endurance_ref_cycles: AuditedParam    # Nominal endurance cycles before severe degradation
    read_disturb_per_dec: AuditedParam    # Vth shift per decade of read cycles (V)
    cell_area_ratio_vs_tlc: AuditedParam  # Physical cell footprint relative to baseline 3D TLC cell (lower = denser)
    energy_read_pj_per_bit: AuditedParam  # Array+sense energy per raw bit (pJ/bit)
    energy_write_pj_per_bit: AuditedParam # Program/erase amortized energy per raw bit (pJ/bit)
    latency_read_ns: AuditedParam         # Typical random array read latency (ns)
    latency_write_ns: AuditedParam        # Typical write latency (ns)
    op_fraction: float                    # System over-provisioning fraction
    extra: Dict[str, AuditedParam] = field(default_factory=dict)


def build_technology_specs() -> Dict[str, TechnologySpec]:
    """Return audited parameter sets for all Phase 2 candidates."""
    return {
        "QLC_NAND": TechnologySpec(
            name="3D QLC NAND (Baseline)",
            short_id="QLC_NAND",
            bits_per_cell_raw=4.0,
            n_levels=16,
            memory_window_v=AuditedParam(6.0, 6.5, 5.5, "V", "CONSENSUS_RANGE", "[S2],[S4]", "Charge-trap Vth window"),
            sigma_prog_v=AuditedParam(0.055, 0.042, 0.072, "V", "ESTIMATED", "[R10]", "After ISPP verify loop"),
            sigma_rtn_v=AuditedParam(0.025, 0.018, 0.036, "V", "ESTIMATED", "[R10]", "RTN + sense amp noise"),
            crosstalk_sigma_v=AuditedParam(0.035, 0.025, 0.050, "V", "ESTIMATED", "[R10]", "Cell-to-cell FG/CT coupling"),
            drift_rate_v_per_dec=AuditedParam(0.022, 0.015, 0.035, "V/dec", "ESTIMATED", "[R10]", "Charge detrapping @ 55C"),
            drift_ea_ev=AuditedParam(0.70, 0.80, 0.55, "eV", "CONSENSUS_RANGE", "[R10]", "Typical Si3N4 trap Ea"),
            imprint_shift_v=AuditedParam(0.015, 0.008, 0.025, "V", "ESTIMATED", "[R10]", "Residual P/E shift"),
            wakeup_shift_v=AuditedParam(0.0, 0.0, 0.0, "V", "VERIFIED", "[R10]", "Not applicable to charge-trap"),
            endurance_trap_coeff=AuditedParam(0.0045, 0.0030, 0.0070, "V", "ESTIMATED", "[R10]", "Tunnel-oxide wear slope"),
            endurance_ref_cycles=AuditedParam(1.0e3, 3.0e3, 5.0e2, "cycles", "CONSENSUS_RANGE", "[S4],[R10]", "Typical QLC P/E limit"),
            read_disturb_per_dec=AuditedParam(0.010, 0.006, 0.018, "V/dec", "ESTIMATED", "[R10]", "Pass-voltage disturb"),
            cell_area_ratio_vs_tlc=AuditedParam(1.0, 0.95, 1.05, "ratio", "VERIFIED", "[S2],[S3]", "Same 3D string geometry"),
            energy_read_pj_per_bit=AuditedParam(1.2, 0.8, 1.8, "pJ/bit", "ESTIMATED", "[S1]", "Includes string pass + sense"),
            energy_write_pj_per_bit=AuditedParam(18.0, 12.0, 26.0, "pJ/bit", "ESTIMATED", "[S1],[R8]", "High-V charge pump + ISPP + block erase"),
            latency_read_ns=AuditedParam(55000.0, 35000.0, 85000.0, "ns", "CONSENSUS_RANGE", "[R10]", "35-85 us page read"),
            latency_write_ns=AuditedParam(1.8e6, 1.0e6, 3.0e6, "ns", "CONSENSUS_RANGE", "[R10]", "1-3 ms TLC/QLC program"),
            op_fraction=SYSTEM_OP_FRACTION_NAND,
        ),
        "PLC_NAND": TechnologySpec(
            name="3D PLC NAND (R&D Baseline)",
            short_id="PLC_NAND",
            bits_per_cell_raw=5.0,
            n_levels=32,
            memory_window_v=AuditedParam(6.2, 6.8, 5.6, "V", "ESTIMATED", "[S2]", "32 levels compressed into ~6.2V"),
            sigma_prog_v=AuditedParam(0.042, 0.032, 0.058, "V", "ESTIMATED", "[R10]", "Tighter slow ISPP verify"),
            sigma_rtn_v=AuditedParam(0.025, 0.018, 0.036, "V", "ESTIMATED", "[R10]", "Physical RTN floor unchanged"),
            crosstalk_sigma_v=AuditedParam(0.032, 0.022, 0.048, "V", "ESTIMATED", "[R10]", "Neighbor coupling"),
            drift_rate_v_per_dec=AuditedParam(0.022, 0.015, 0.035, "V/dec", "ESTIMATED", "[R10]", "Same physics as QLC"),
            drift_ea_ev=AuditedParam(0.70, 0.80, 0.55, "eV", "CONSENSUS_RANGE", "[R10]", "Si3N4 trap Ea"),
            imprint_shift_v=AuditedParam(0.015, 0.008, 0.025, "V", "ESTIMATED", "[R10]", ""),
            wakeup_shift_v=AuditedParam(0.0, 0.0, 0.0, "V", "VERIFIED", "[R10]", ""),
            endurance_trap_coeff=AuditedParam(0.0055, 0.0035, 0.0080, "V", "ESTIMATED", "[R10]", "Stressed by ultra-tight ISPP"),
            endurance_ref_cycles=AuditedParam(3.0e2, 8.0e2, 1.5e2, "cycles", "ESTIMATED", "[R10]", "Severely limited endurance"),
            read_disturb_per_dec=AuditedParam(0.012, 0.007, 0.020, "V/dec", "ESTIMATED", "[R10]", ""),
            cell_area_ratio_vs_tlc=AuditedParam(1.0, 0.95, 1.05, "ratio", "ESTIMATED", "[S2]", "Same 3D string pitch"),
            energy_read_pj_per_bit=AuditedParam(2.0, 1.3, 3.0, "pJ/bit", "ESTIMATED", "[R10]", "Multiple soft-read retries"),
            energy_write_pj_per_bit=AuditedParam(28.0, 20.0, 42.0, "pJ/bit", "ESTIMATED", "[R10]", "Longer ISPP verify loop"),
            latency_read_ns=AuditedParam(80000.0, 50000.0, 140000.0, "ns", "ESTIMATED", "[R10]", ""),
            latency_write_ns=AuditedParam(4.0e6, 2.5e6, 7.0e6, "ns", "ESTIMATED", "[R10]", ""),
            op_fraction=0.18,
        ),
        "MLC_FEFET": TechnologySpec(
            name="Staircase MLC 3D FeFET (Baseline)",
            short_id="MLC_FEFET",
            bits_per_cell_raw=3.0,
            n_levels=8,
            memory_window_v=AuditedParam(3.2, 4.0, 2.4, "V", "VERIFIED", "[R7]", "HZO/laminate FeFET MW"),
            sigma_prog_v=AuditedParam(0.075, 0.050, 0.110, "V", "ESTIMATED", "[R7]", "Partial-polarization pulse spread"),
            sigma_rtn_v=AuditedParam(0.028, 0.018, 0.042, "V", "ESTIMATED", "[R7]", "Grain/interface trapping noise"),
            crosstalk_sigma_v=AuditedParam(0.022, 0.014, 0.036, "V", "ESTIMATED", "[R6],[R8]", "Lower pass-V reduces disturb"),
            drift_rate_v_per_dec=AuditedParam(0.028, 0.016, 0.048, "V/dec", "ESTIMATED", "[R7]", "Intermediate-state depolarization"),
            drift_ea_ev=AuditedParam(0.65, 0.78, 0.48, "eV", "ESTIMATED", "[R7]", "Depolarization + IL detrapping"),
            imprint_shift_v=AuditedParam(0.045, 0.022, 0.085, "V", "ESTIMATED", "[R7]", "HZO imprint shift"),
            wakeup_shift_v=AuditedParam(0.035, 0.015, 0.070, "V", "ESTIMATED", "[R7]", "Early-cycle wake-up drift"),
            endurance_trap_coeff=AuditedParam(0.0085, 0.0050, 0.0140, "V", "ESTIMATED", "[R7]", "Staircase partial-switch IL fatigue"),
            endurance_ref_cycles=AuditedParam(5.0e4, 2.0e5, 1.0e4, "cycles", "VERIFIED", "[R7]", "Standard MLC FeFET 1e4-1e5"),
            read_disturb_per_dec=AuditedParam(0.006, 0.003, 0.012, "V/dec", "ESTIMATED", "[R8]", "Ultra-low pass voltage"),
            cell_area_ratio_vs_tlc=AuditedParam(0.95, 0.85, 1.10, "ratio", "ESTIMATED", "[R6],[R8]", "Comparable 3D string pitch"),
            energy_read_pj_per_bit=AuditedParam(0.18, 0.10, 0.35, "pJ/bit", "ESTIMATED", "[R8]", "Low-V pass & sense"),
            energy_write_pj_per_bit=AuditedParam(0.95, 0.50, 1.80, "pJ/bit", "ESTIMATED", "[R8]", "Staircase pulsing overhead"),
            latency_read_ns=AuditedParam(1200.0, 500.0, 3000.0, "ns", "ESTIMATED", "[R8]", ""),
            latency_write_ns=AuditedParam(500.0, 200.0, 1200.0, "ns", "ESTIMATED", "[R7]", "Multiple staircase verify pulses"),
            op_fraction=SYSTEM_OP_FRACTION_NVM,
        ),
        "H1_QBD_3BIT": TechnologySpec(
            name="H1: QBD-FeNAND (3-Domain, 3-bit)",
            short_id="H1_QBD_3BIT",
            bits_per_cell_raw=3.0,
            n_levels=8,
            memory_window_v=AuditedParam(3.6, 4.4, 2.6, "V", "HYPOTHETICAL", "[R1],[R7]", "Aggregate MW across 3 saturated domains"),
            sigma_prog_v=AuditedParam(0.055, 0.032, 0.090, "V", "HYPOTHETICAL", "[R7]", "Lower partial-switch spread, but includes domain area mismatch"),
            sigma_rtn_v=AuditedParam(0.026, 0.017, 0.040, "V", "ESTIMATED", "[R7]", "Same physical oxide/IGZO channel"),
            crosstalk_sigma_v=AuditedParam(0.042, 0.022, 0.075, "V", "HYPOTHETICAL", "Phase2", "Intra-cell inter-domain electrostatic coupling"),
            drift_rate_v_per_dec=AuditedParam(0.016, 0.009, 0.030, "V/dec", "HYPOTHETICAL", "[R7]", "Saturated +/-Pr resists depolarization better"),
            drift_ea_ev=AuditedParam(0.72, 0.85, 0.52, "eV", "HYPOTHETICAL", "[R7]", ""),
            imprint_shift_v=AuditedParam(0.032, 0.015, 0.068, "V", "HYPOTHETICAL", "[R7]", "Domain-level imprint variation"),
            wakeup_shift_v=AuditedParam(0.028, 0.012, 0.060, "V", "HYPOTHETICAL", "[R7]", "HZO wake-up shifts Ec separation"),
            endurance_trap_coeff=AuditedParam(0.0038, 0.0022, 0.0075, "V", "HYPOTHETICAL", "[R7]", "Hypothesis: avoiding staircase slows fatigue"),
            endurance_ref_cycles=AuditedParam(1.0e6, 1.0e7, 1.0e5, "cycles", "HYPOTHETICAL", "[R7]", "Target band between MLC FeFET and SLC"),
            read_disturb_per_dec=AuditedParam(0.005, 0.0025, 0.011, "V/dec", "ESTIMATED", "[R8]", "Low-V single-pulse read"),
            cell_area_ratio_vs_tlc=AuditedParam(1.15, 0.95, 1.40, "ratio", "HYPOTHETICAL", "Phase2", "Area overhead for 3 segmented pockets"),
            energy_read_pj_per_bit=AuditedParam(0.14, 0.08, 0.25, "pJ/bit", "ESTIMATED", "[R8]", "Single aggregate read pulse"),
            energy_write_pj_per_bit=AuditedParam(0.45, 0.22, 0.95, "pJ/bit", "HYPOTHETICAL", "[R8]", "No long staircase verify loop"),
            latency_read_ns=AuditedParam(600.0, 250.0, 1500.0, "ns", "ESTIMATED", "[R8]", ""),
            latency_write_ns=AuditedParam(180.0, 80.0, 450.0, "ns", "HYPOTHETICAL", "[R8]", "Direct saturated pulses"),
            op_fraction=SYSTEM_OP_FRACTION_NVM,
            extra={
                "n_domains": AuditedParam(3.0, 3.0, 3.0, "count", "HYPOTHETICAL", "Phase2"),
                "ec_mean_mv_cm": AuditedParam(1.2, 1.2, 1.2, "MV/cm", "VERIFIED", "[R1],[R7]", "Typical HZO coercive field"),
                "ec_spacing_mv_cm": AuditedParam(0.45, 0.60, 0.30, "MV/cm", "HYPOTHETICAL", "Phase2", "Engineered Ec gap between adjacent domains"),
                "ec_sigma_mv_cm": AuditedParam(0.13, 0.07, 0.22, "MV/cm", "HYPOTHETICAL", "[R7]", "Polycrystalline grain-to-grain Ec spread"),
                "domain_area_mismatch": AuditedParam(0.05, 0.025, 0.10, "fraction", "HYPOTHETICAL", "Phase2", "Litho/ALD weighting mismatch"),
            },
        ),
        "H1_QBD_4BIT": TechnologySpec(
            name="H1: QBD-FeNAND (4-Domain, 4-bit)",
            short_id="H1_QBD_4BIT",
            bits_per_cell_raw=4.0,
            n_levels=16,
            memory_window_v=AuditedParam(4.0, 4.8, 2.8, "V", "HYPOTHETICAL", "[R1],[R7]", "Aggregate MW across 4 saturated domains"),
            sigma_prog_v=AuditedParam(0.052, 0.030, 0.088, "V", "HYPOTHETICAL", "[R7]", ""),
            sigma_rtn_v=AuditedParam(0.026, 0.017, 0.040, "V", "ESTIMATED", "[R7]", ""),
            crosstalk_sigma_v=AuditedParam(0.048, 0.026, 0.085, "V", "HYPOTHETICAL", "Phase2", "Tighter spacing increases intra-cell crosstalk"),
            drift_rate_v_per_dec=AuditedParam(0.016, 0.009, 0.030, "V/dec", "HYPOTHETICAL", "[R7]", ""),
            drift_ea_ev=AuditedParam(0.72, 0.85, 0.52, "eV", "HYPOTHETICAL", "[R7]", ""),
            imprint_shift_v=AuditedParam(0.032, 0.015, 0.068, "V", "HYPOTHETICAL", "[R7]", ""),
            wakeup_shift_v=AuditedParam(0.028, 0.012, 0.060, "V", "HYPOTHETICAL", "[R7]", ""),
            endurance_trap_coeff=AuditedParam(0.0042, 0.0024, 0.0080, "V", "HYPOTHETICAL", "[R7]", ""),
            endurance_ref_cycles=AuditedParam(5.0e5, 5.0e6, 5.0e4, "cycles", "HYPOTHETICAL", "[R7]", ""),
            read_disturb_per_dec=AuditedParam(0.005, 0.0025, 0.011, "V/dec", "ESTIMATED", "[R8]", ""),
            cell_area_ratio_vs_tlc=AuditedParam(1.28, 1.02, 1.58, "ratio", "HYPOTHETICAL", "Phase2", "Area overhead for 4 segmented pockets"),
            energy_read_pj_per_bit=AuditedParam(0.11, 0.06, 0.22, "pJ/bit", "ESTIMATED", "[R8]", ""),
            energy_write_pj_per_bit=AuditedParam(0.38, 0.18, 0.85, "pJ/bit", "HYPOTHETICAL", "[R8]", ""),
            latency_read_ns=AuditedParam(650.0, 280.0, 1600.0, "ns", "ESTIMATED", "[R8]", ""),
            latency_write_ns=AuditedParam(220.0, 95.0, 520.0, "ns", "HYPOTHETICAL", "[R8]", ""),
            op_fraction=SYSTEM_OP_FRACTION_NVM,
            extra={
                "n_domains": AuditedParam(4.0, 4.0, 4.0, "count", "HYPOTHETICAL", "Phase2"),
                "ec_mean_mv_cm": AuditedParam(1.2, 1.2, 1.2, "MV/cm", "VERIFIED", "[R1],[R7]"),
                "ec_spacing_mv_cm": AuditedParam(0.34, 0.48, 0.22, "MV/cm", "HYPOTHETICAL", "Phase2", "4 distinct Ec levels in finite window"),
                "ec_sigma_mv_cm": AuditedParam(0.13, 0.07, 0.22, "MV/cm", "HYPOTHETICAL", "[R7]"),
                "domain_area_mismatch": AuditedParam(0.055, 0.025, 0.11, "fraction", "HYPOTHETICAL", "Phase2"),
            },
        ),
        "H1_PLUS_H3": TechnologySpec(
            name="H1+H3: QBD-FeNAND (4-bit) + Drift-Invariant Coding",
            short_id="H1_PLUS_H3",
            bits_per_cell_raw=4.0, # Physical cell capacity; H3 encoding rate applied in encoding_models.py
            n_levels=16,
            memory_window_v=AuditedParam(4.0, 4.8, 2.8, "V", "HYPOTHETICAL", "[R1],[R7]"),
            sigma_prog_v=AuditedParam(0.052, 0.030, 0.088, "V", "HYPOTHETICAL", "[R7]"),
            sigma_rtn_v=AuditedParam(0.026, 0.017, 0.040, "V", "ESTIMATED", "[R7]"),
            crosstalk_sigma_v=AuditedParam(0.048, 0.026, 0.085, "V", "HYPOTHETICAL", "Phase2"),
            drift_rate_v_per_dec=AuditedParam(0.016, 0.009, 0.030, "V/dec", "HYPOTHETICAL", "[R7]"),
            drift_ea_ev=AuditedParam(0.72, 0.85, 0.52, "eV", "HYPOTHETICAL", "[R7]"),
            imprint_shift_v=AuditedParam(0.032, 0.015, 0.068, "V", "HYPOTHETICAL", "[R7]"),
            wakeup_shift_v=AuditedParam(0.028, 0.012, 0.060, "V", "HYPOTHETICAL", "[R7]"),
            endurance_trap_coeff=AuditedParam(0.0042, 0.0024, 0.0080, "V", "HYPOTHETICAL", "[R7]"),
            endurance_ref_cycles=AuditedParam(5.0e5, 5.0e6, 5.0e4, "cycles", "HYPOTHETICAL", "[R7]"),
            read_disturb_per_dec=AuditedParam(0.005, 0.0025, 0.011, "V/dec", "ESTIMATED", "[R8]"),
            cell_area_ratio_vs_tlc=AuditedParam(1.28, 1.02, 1.58, "ratio", "HYPOTHETICAL", "Phase2"),
            energy_read_pj_per_bit=AuditedParam(0.13, 0.07, 0.26, "pJ/bit", "ESTIMATED", "[R8]", "Slightly higher due to diff comparator"),
            energy_write_pj_per_bit=AuditedParam(0.42, 0.20, 0.90, "pJ/bit", "HYPOTHETICAL", "[R8]"),
            latency_read_ns=AuditedParam(520.0, 220.0, 1300.0, "ns", "ESTIMATED", "[R8]", "Single-pass differential read"),
            latency_write_ns=AuditedParam(240.0, 105.0, 560.0, "ns", "HYPOTHETICAL", "[R8]"),
            op_fraction=SYSTEM_OP_FRACTION_NVM,
            extra={
                "n_domains": AuditedParam(4.0, 4.0, 4.0, "count", "HYPOTHETICAL", "Phase2"),
                "ec_mean_mv_cm": AuditedParam(1.2, 1.2, 1.2, "MV/cm", "VERIFIED", "[R1],[R7]"),
                "ec_spacing_mv_cm": AuditedParam(0.34, 0.48, 0.22, "MV/cm", "HYPOTHETICAL", "Phase2"),
                "ec_sigma_mv_cm": AuditedParam(0.13, 0.07, 0.22, "MV/cm", "HYPOTHETICAL", "[R7]"),
                "domain_area_mismatch": AuditedParam(0.055, 0.025, 0.11, "fraction", "HYPOTHETICAL", "Phase2"),
                "drift_correlation_rho": AuditedParam(0.75, 0.92, 0.40, "corr", "HYPOTHETICAL", "Phase2", "Common-mode drift correlation between paired cells"),
                "h3_group_size": AuditedParam(4.0, 4.0, 4.0, "cells", "HYPOTHETICAL", "Phase2", "4-cell rank/diff cluster"),
            },
        ),
        "H4_SR_VRX": TechnologySpec(
            name="H4: SR-VRx (Selectorless 3D Vertical ReRAM)",
            short_id="H4_SR_VRX",
            bits_per_cell_raw=2.0,
            n_levels=4,
            memory_window_v=AuditedParam(2.8, 3.4, 2.1, "V_eq", "ESTIMATED", "[R9]", "Log-conductance normalized to V_eq"),
            sigma_prog_v=AuditedParam(0.14, 0.08, 0.24, "V_eq", "ESTIMATED", "[R9],[R10]", "Filament stochasticity"),
            sigma_rtn_v=AuditedParam(0.045, 0.028, 0.075, "V_eq", "ESTIMATED", "[R9]", "Conductance fluctuation / RTN"),
            crosstalk_sigma_v=AuditedParam(0.065, 0.030, 0.120, "V_eq", "HYPOTHETICAL", "[R9]", "Sneak-path/IR-drop effective shift"),
            drift_rate_v_per_dec=AuditedParam(0.032, 0.018, 0.055, "V_eq/dec", "ESTIMATED", "[R9],[R10]", "Filament relaxation"),
            drift_ea_ev=AuditedParam(0.62, 0.78, 0.45, "eV", "ESTIMATED", "[R10]", ""),
            imprint_shift_v=AuditedParam(0.030, 0.015, 0.055, "V_eq", "ESTIMATED", "[R9]", ""),
            wakeup_shift_v=AuditedParam(0.0, 0.0, 0.0, "V_eq", "VERIFIED", "[R9]", ""),
            endurance_trap_coeff=AuditedParam(0.009, 0.005, 0.015, "V_eq", "ESTIMATED", "[R9]", "Bilayer degradation"),
            endurance_ref_cycles=AuditedParam(5.0e5, 1.0e6, 1.0e5, "cycles", "VERIFIED", "[R9]", "1e5-1e6 cycles in SR-ReRAM demos"),
            read_disturb_per_dec=AuditedParam(0.008, 0.004, 0.016, "V_eq/dec", "ESTIMATED", "[R9]", ""),
            cell_area_ratio_vs_tlc=AuditedParam(0.72, 0.58, 0.90, "ratio", "ESTIMATED", "[R9]", "Compact 4F^2 passive node"),
            energy_read_pj_per_bit=AuditedParam(0.35, 0.15, 0.90, "pJ/bit", "ESTIMATED", "[R9]", "Includes half-select sneak leakage"),
            energy_write_pj_per_bit=AuditedParam(1.80, 0.80, 4.20, "pJ/bit", "ESTIMATED", "[R9]", "fJ core + IR/array overhead"),
            latency_read_ns=AuditedParam(120.0, 45.0, 400.0, "ns", "ESTIMATED", "[R9]", ""),
            latency_write_ns=AuditedParam(150.0, 60.0, 450.0, "ns", "ESTIMATED", "[R9]", ""),
            op_fraction=SYSTEM_OP_FRACTION_NVM,
            extra={
                "rectification_ratio": AuditedParam(1.0e4, 1.0e5, 1.0e3, "ratio", "VERIFIED", "[R9]", "1e3-1e4 typical demos"),
                "subarray_size": AuditedParam(1024.0, 512.0, 4096.0, "cells/side", "ESTIMATED", "[R9]", "N x N passive array"),
            },
        ),
    }
