# Phase 4 Track 1 — Patent & Prior-Art Claim Verification

**CPC Scope:** `H10N 70/` (memristive/multistable vertical switching devices), `H10B` (electronic memory arrays / 3D integration).
**Governance Note:** *No patentability or freedom-to-operate (FTO) clearance is claimed here.* Verified US grant numbers retrieved via Google Patents search are listed below; full independent claim charts and filing-history audits require direct legal/patent-counsel export from USPTO, Espacenet, and WIPO PATENTSCOPE.

## 1. Verified Related Patents Identified

| Patent Number | Title / Focus | Relevance to `D_SHARED_PERIPH_M3D` | Verification Status |
| :--- | :--- | :--- | :--- |
| **`US12232327B2`** | 3D non-volatile / ferroelectric / resistive memory array (Phase 1 Google Patents hit) | Closest prior-art cluster check for 3D vertical selection | `VERIFIED_NUMBER` (claims audit pending) |
| **`US12198759B2`** | *Memory circuit and method for reading memory circuit* | 3D crossbar memory array architectures (1S1R-class) with read/decoding controls | `VERIFIED_NUMBER` (Google Patents) |
| **`US11538989B2`** / `US20190051825A1` | *3-D crossbar architecture for fast energy-efficient in-memory computing of graph transitive closure* | 3D resistive crossbar array decoding/routing structures | `VERIFIED_NUMBER` (Google Patents) |
| **`US11018133B2`** | *3D integrated circuit* | Multi-layer/multi-tier resistance-based memory integrated over underlying BEOL peripheral circuits | `VERIFIED_NUMBER` (Google Patents) |
| **`US9812638B2`** | *BEOL compatible high current density access device for high density arrays* | BEOL-compatible multi-tier 3D vertical crossbar arrays connected to driver/decoder circuitry | `VERIFIED_NUMBER` (Google Patents) |

*(Note: Exact inventor lists, filing dates, and verbatim independent claim text must be exported directly from USPTO/Google Patents prior to any formal filing—none are fabricated here.)*

## 2. Infringement & Novelty Risk Assessment

- **High Overlap (Not Novel Alone):**
  - Self-rectifying metal-oxide bilayers (`Pt/HfO₂/TaOₓ/Ta`, `NiOₓ/Al₂O₃`, etc.)
  - CMOS-under-array (CuA/CBA) shared peripheral placement
  - Generic BEOL-stacked 3D resistive crossbars and row/column/bank decoding
- **Potential Differentiation Zone (Requires Formal FTO Audit):**
  - Specific **shared vertical pillar muxing & spare-deck remapping topology** engineered to hold `routing_via_frac ≤ 0.0045/deck` across **64–80 self-rectifying SLC decks** with integrated wear/thermal-throttle telemetry.
- **Conclusion:** **Do not claim patentability** at this stage. Commission a formal prior-art claim chart against `US12198759B2`, `US11018133B2`, `US9812638B2`, and `US12232327B2` before any disclosure or filing.
