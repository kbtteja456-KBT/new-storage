"""Encoding models for scalar MLC, QBD-FeNAND (H1), and drift-invariant coding (H3)."""

import math
import numpy as np


def scalar_level_centers(memory_window_v: float, n_levels: int) -> np.ndarray:
    """Equally spaced nominal Vth levels centered around 0 V across `memory_window_v`."""
    return np.linspace(-memory_window_v / 2.0, memory_window_v / 2.0, n_levels)


def qbd_domain_level_centers(
    memory_window_v: float,
    n_domains: int,
    domain_area_mismatch: float,
    rng: np.random.Generator,
    n_cells: int,
) -> np.ndarray:
    """Generate per-cell binary-weighted quantized target levels for QBD-FeNAND (H1).

    Ideal weights are 1, 2, 4, ... summing to (2^N - 1).
    Each cell receives random multiplicative litho/ALD area mismatch per domain.
    """
    ideal_weights = np.array([2**i for i in range(n_domains)], dtype=np.float64)
    ideal_weights = ideal_weights / np.sum(ideal_weights) * memory_window_v

    # Per-cell domain weight perturbation (area mismatch)
    perturb = rng.normal(loc=1.0, scale=domain_area_mismatch, size=(n_cells, n_domains))
    perturb = np.clip(perturb, 0.5, 1.5)
    cell_weights = ideal_weights[None, :] * perturb  # (n_cells, n_domains)

    # Bit matrix for all 2^N states
    n_states = 2**n_domains
    bit_matrix = np.array(
        [[(s >> b) & 1 for b in range(n_domains)] for s in range(n_states)],
        dtype=np.float64,
    )  # (n_states, n_domains)

    # Center states around 0 V
    bipolar_matrix = 2.0 * bit_matrix - 1.0  # -1 or +1
    # Per-cell state voltage shift relative to ideal symmetric sum
    cell_levels = 0.5 * (cell_weights @ bipolar_matrix.T)  # (n_cells, n_states)
    return cell_levels


def differential_pair_code_rate(physical_bits_per_cell: float, group_size: int = 4) -> float:
    """Information rate (bits/physical cell) for H3 drift-invariant differential coding.

    Uses a balanced reference + (M-1) signed-difference encoding:
    By anchoring each M-cell cluster to a common-mode reference (mean of the cluster),
    the cluster loses 1 symbol's worth of degree of freedom to gain common-mode drift
    cancellation, i.e., effective rate = physical_bits_per_cell * (M - 1) / M.
    """
    if group_size < 2:
        raise ValueError("group_size must be >= 2")
    return physical_bits_per_cell * (group_size - 1.0) / group_size


def rank_permutation_bits_per_cell(group_size: int) -> float:
    """Exact theoretical rate log2(M!)/M for strict permutation rank modulation."""
    if group_size < 2:
        raise ValueError("group_size must be >= 2")
    return math.log2(math.factorial(group_size)) / group_size


def gray_bit_error_factor(n_levels: int) -> float:
    """With Gray coding, an adjacent-level symbol error flips ~1 bit out of log2(L) bits."""
    bits = math.log2(n_levels)
    return 1.0 / max(1.0, bits)
