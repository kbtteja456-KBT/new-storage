# Physical Test Vehicle Specification — 8 to 16 Deck BEOL Self-Rectifying ReRAM

> **CRITICAL DISCLAIMER:** This is an **experimental fabrication plan** for an external semiconductor lab/foundry collaborator. **No physical chip or test vehicle has been fabricated yet.**

## 1. Purpose
Close the single biggest credibility gap identified in Phase 3: published monolithic BEOL 3DV-ReRAM demonstrations stand at **8–16 decks**, not **64–80 decks**. Before investing in >32-deck scaling, physically measure:
1. Intrinsic rectification ratio (**RR target ≥ 10⁴**).
2. 1-bit **SLC** filament switching spread (`sigma_prog`), retention drift, and endurance (`10⁵–10⁶` cycles).
3. Per-deck yield (`y_deck` target **≥ 0.992**) and inter-tier variability across **8–16 BEOL decks**.

## 2. Proposed Memory-Cell & Stack Structure
- **Candidate material stack (reference `[R9]`):** `TiN / TaOₓ / HfO₂ / Pt (or TiN/W)` asymmetric bilayer inside a vertical pillar pore intersecting horizontal word-line planes.
- **Thermal budget:** **Strict ≤ 400 °C BEOL cap** throughout all memory-deck ALD, metallization, and dielectric CMP steps to preserve underlying silicon CMOS copper interconnects.
- **Integration sequence (requires external foundry/cleanroom):**
  1. Baseline CMOS substrate with test multiplexers, probe pads, and ESD protection.
  2. Inter-layer dielectric (ILD) deposition + planarization (CMP).
  3. Alternating metal word-line / oxide dielectric deposition (8 decks first; 16 decks second lot).
  4. High-aspect-ratio vertical pillar etch + conformal ALD bilayer switching film + pillar electrode fill.
  5. Top interconnect & probe-pad metallization (`≤ 400 °C`).

## 3. Electrical Characterization Protocol
- **Equipment required:** Semiconductor parameter analyzer (Keysight B1500A-class) with fast-pulse I–V module, semi-automated wafer probe station with heated chuck (25–150 °C), switching matrix card.
- **Tests:**
  - **Forming & DC I–V:** Measure forward/reverse asymmetry to extract RR across `100`–`1,000` devices per deck.
  - **Pulsed R/W Endurance:** `10² → 10⁶` cycles; log HRS/LRS distributions (`σ/μ`) vs. cycle count.
  - **Retention Bake:** 85 °C / 125 °C accelerated bake tracking resistance drift (`V_eq/dec`) and activation energy ($E_a$).
  - **Array Sneak-Path Test:** Measure read margin on a `64×64` and `256×256` passive tile under V/3 biasing.
  - **Yield Mapping:** Deck-by-deck defectivity map to compute empirical `y_deck` vs. the Phase 3 `0.992` threshold.

## 4. Go/No-Go Threshold for Extrapolating Beyond 16 Decks
Proceed to 32–64+ deck R&D **only if** the 8–16 deck test vehicle achieves:
- `RR ≥ 10⁴` across ≥ 95% of tested cells after `10⁴` cycles.
- 1-bit SLC `RBER ≤ 5×10⁻³` after 85 °C equivalent 1-year retention.
- Empirical `y_deck ≥ 0.990`.
