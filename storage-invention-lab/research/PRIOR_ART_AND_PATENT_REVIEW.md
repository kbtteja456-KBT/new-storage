# Prior Art and Patent Review

**Document Status:** Phase 1 Landscape Synthesis
**Research Integrity Note:** This document distinguishes verified patent identifiers and published peer-reviewed literature from broad patent-family summaries. Exact grant numbers for portfolios `[P2]`–`[P5]` are marked `PENDING_EXACT_LOOKUP` in [bibliography.md](../references/bibliography.md) rather than being fabricated. Before any patent filing or freedom-to-operate (FTO) conclusion, full claim charts must be pulled directly from USPTO, Espacenet, WIPO PATENTSCOPE, and Google Patents.

---

## 1. Major Prior-Art Clusters Relevant to High-Density Smartphone Storage

### Cluster A: 3D Vertical Charge-Trap NAND & Hybrid Bonding
- **Key Industry Art:** Micron G9/G11 (`[S2]`), Kioxia/SanDisk BiCS8/BiCS10 (`[S3]`), SK hynix 321L 4D NAND (`[S4]`), Samsung V8–V10 (`[S5]`).
- **Core Innovations Already Patented/Published:**
  - CMOS-under-Array (CuA) / CMOS-directly-Bonded-to-Array (CBA) wafer-on-wafer hybrid bonding separating peripheral logic thermal budgets from array annealing.
  - Multi-tier string stacking (bonding/stacking 2+ vertical NAND tiers to bypass single-shot HAR etch aspect-ratio limits).
  - Molybdenum (Mo) word-line replacement reducing RC delay compared to tungsten (W).
- **Implication for Novelty:** Simply proposing "more 3D NAND layers" or "bonded peripheral CMOS" is **fully anticipated prior art**.

### Cluster B: Hafnium-Oxide Ferroelectric Memories (FeFET & 3D FeNAND)
- **Foundational Paper:** Böscke et al., *Applied Physics Letters* 99, 102903 (2011) (`[R1]`)—established Si-doped HfO₂ orthorhombic-phase ferroelectricity grown by ALD.
- **Recent Academic Art:**
  - Vertically stacked oxide-semiconductor (IGZO) FeFET multi-word-line stacks (imec, `[R6]`).
  - Laminated HSO/HZO stacks with Al₂O₃ interlayers for 2–3 bit/cell MLC (`[R7]`).
  - Ultra-low pass-voltage 3D FeNAND using hafnium-based ferroelectrics + low-leakage oxide channels (`[R8]`).
- **Patent Landscape:**
  - Samsung SAIT & Semiconductor R&D (`[P3]`) and SK hynix (`[P4]`) hold extensive US2023–US2026 filings under CPC `H10B` covering 3D vertical FeNAND strings, oxide-semiconductor channels, and analog CiM modes.
  - Verified Google Patents hit: `US12232327B2` (`[P1]`) — exact claim boundaries pending direct retrieval.
- **Implication for Novelty:** Replacing Si₃N₄ with HZO inside a standard 3D NAND string is **already heavily patented**. Novelty must lie in a *distinct* physical encoding, cell topology, state-readout decoupling, or error-resilient architecture (see `TEN_INVENTION_HYPOTHESES.md`).

### Cluster C: Cross-Point PCM & Ovonic Threshold Switch (OTS) Selectors
- **Key Art:** Intel/Micron 3D XPoint (`[P2]`, chalcogenide PCM + two-terminal OTS selector, `[R10]`).
- **Core Limitations Known in Prior Art:** Thermal crosstalk at sub-20 nm pitch, amorphous-phase resistance drift, OTS leakage/threshold-voltage drift, high melt-reset current, and manufacturing cost per bit that led Intel to exit Optane.
- **Implication for Novelty:** Standard PCM + OTS cross-point arrays are mature prior art and commercially challenged against 3D NAND on cost/GB.

### Cluster D: Self-Rectifying, Selectorless 3D Vertical ReRAM Crossbars
- **Key Art:** Bilayer tunneling/rectifying stacks such as Pt/HfO₂/TaOₓ/Ta, NiOₓ/Al₂O₃, TiO₂/HfO₂, and monolithic Si/SiO₂/Si (`[R9]`, CPC `H10N 70/`, `[P5]`).
- **What Is Already Demonstrated:** Rectification ratios >10³–10⁴ suppressing sneak paths without discrete selectors; fJ-level switching in small demos; 10⁵–10⁶ endurance cycles.
- **What Remains Unsolved:** Sustaining high rectification *simultaneously* with low read latency, tight multi-level resistance distributions, low cycle-to-cycle variability, and gigabit-scale array IR-drop immunity.

### Cluster E: Multi-Dimensional / Archival & Molecular Storage
- **Project Silica (`[R5]`):** Femtosecond laser voxels in glass (~1.59 Gbit/mm³), polarization + intensity + 3D position encoding. Prior art covers multi-dimensional optical encoding; unsuited for smartphone active R/W.
- **DNA Fountain (`[R2]`):** Erlich & Zielinski (2017) demonstrated near-Shannon-limit fountain-code mapping with biochemical constraints (GC balance, no homopolymers). Algorithmic coding ideas (constrained channel codes + rateless ECC) are *transferable* to solid-state multi-level storage!
- **Atomic Vacancy Memory (`[R4]`):** Kalff et al. (2016) demonstrated Cl vacancies on Cu(100) via STM. Physically inspiring, operationally incompatible with ambient mobile electronics.

---

## 2. Prior-Art Novelty Check Protocol (Mandatory for Phase 2+)

Before promoting any invention hypothesis from `TEN_INVENTION_HYPOTHESES.md` to hardware modeling or patent drafting, execute this 7-point check:

1. **Closest existing technology** identified with citation.
2. **Relevant papers & patents** exported directly from IEEE Xplore, arXiv, Nature, Google Patents, WIPO PATENTSCOPE, Espacenet, and USPTO.
3. **Genuinely different element** isolated (mechanism, geometry, material interface, readout physics, or encoding physics).
4. **Scientific meaningfulness** verified (does it improve a fundamental trade-off—e.g., density × endurance × energy—rather than relabeling prior art?).
5. **Independent prior proposals** searched using synonyms and CPC codes (`H10B`, `H10N 70/`, `G11C`).
6. **Unresolved technical questions** logged explicitly.
7. **No novelty claim** made without supporting search records.

---

## 3. Recommended Phase 1.5 Patent Search Queries (To Execute Before Filing/Selection Lock)

- **USPTO / Google Patents CPC `H10B 51/20`, `H10B 51/30`:** `"ferroelectric"` AND `"vertical"` AND (`"multi-domain"` OR `"partial polarization"` OR `"dual-gate"`) AND `"reference"`
- **CPC `H10N 70/20`, `H10N 70/80`:** `"self-rectifying"` AND `"crossbar"` AND (`"multi-level"` OR `"constellation"`) AND `"3D"`
- **CPC `G11C 11/22`, `G11C 16/04`:** `"joint encoding"` OR `"coupled cell"` OR `"differential state"` AND (`"FeNAND"` OR `"charge trap"`)
- **CPC `G11C 29/42`:** `"physics-aware"` OR `"asymmetric"` OR `"drift-invariant"` AND `"LDPC"` AND `"multi-level"`
