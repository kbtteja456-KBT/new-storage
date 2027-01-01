# Ten Distinct Storage Invention Hypotheses

**Document Status:** Phase 1 Hypothesis Portfolio (Unvalidated Concepts — **Not** Proven Devices)
**Governance Rule:** Every hypothesis is a *falsifiable research proposal* explicitly distinguishing known physics from speculative mechanisms. None has been physically fabricated or simulated in this repository yet. All hypotheses target one or more gaps from [UNSOLVED_RESEARCH_PROBLEMS.md](UNSOLVED_RESEARCH_PROBLEMS.md) (`P1`–`P8`).

---

## Hypothesis H1 — Quantized Binary-Domain Coupled 3D FeNAND (QBD-FeNAND)

- **Target Gaps:** `P1`, `P2`, `P3`, `P7`
1. **Scientific principle:** Replace continuous partial-polarization MLC switching in HZO FeFETs with **spatially segmented binary (±Pᵣ) sub-domains** of geometrically weighted area (or capacitance), producing deterministic quantized Vₜₕ levels via aggregate capacitive coupling.
2. **Proposed physical mechanism:** Each memory cell integrates $N$ (e.g., 3 or 4) binary-switched HZO ferroelectric segments coupled to a shared low-leakage oxide-semiconductor channel (e.g., IGZO `[R6]`, `[R8]`). Each sub-domain is driven only to saturated ±Pᵣ—eliminating delicate partial-switching staircase pulses.
3. **Memory-cell architecture:** Vertical 3D cylindrical/split-gate channel surrounded by **axially or azimuthally segmented** weighted-coercive-field (or area-weighted) HZO gate pockets sharing one word-line read path.
4. **Write operation:** Saturated ±Pᵣ pulses tailored by coercive-field offset (via thickness/doping gradient, e.g., Hf:Zr ratio grading) or split-gate select line. No incremental program-verify loop required for nominal states.
5. **Read operation:** Single low-voltage sense pulse measures aggregate drain current / Vₜₕ quantized into $2^N$ discrete levels (e.g., 8 or 16 states for 3–4 bits/cell). Non-destructive.
6. **Erase operation:** Single saturated opposite-polarity reset pulse; **no multi-MB block erase required** if paired with split-gate local reset.
7. **Physical storage mechanism:** Saturated orthorhombic-phase ferroelectric dipole orientation in distinct doped-HfO₂ sub-domains (`[R1]`, `[R7]`).
8. **Expected density (Estimated):** **~35–65 Gb/mm² per 300–400L tier** (competitive w/ BiCS10/G11 `[S2]`–`[S3]`), with higher *net usable* density from lower ECC/OP overhead.
9. **Retention characteristics (Estimated):** Potentially >10 yrs RT (saturated ±Pᵣ resists depolarization far better than shallow partial-polarization states).
10. **Endurance (Estimated):** **10⁶–10⁸ cycles** (hypothesis: avoiding staircase partial-switching slows IL trap generation relative to 10⁴–10⁵ std MLC `[R7]`).
11. **Energy consumption (Estimated):** Very low (fJ–tens of fJ per cell; eliminates 15–22 V NAND charge pumps `[R8]`).
12. **Read/write latency (Estimated):** Read ~50–500 ns (string dependent); Write ~20–200 ns.
13. **Error probability (Estimated):** Lower tail error rate than continuous MLC QLC due to discrete saturated gaps, bounded by domain-to-domain imprint variation.
14. **Manufacturing feasibility:** Moderate–High (uses ALD HZO & IGZO already on imec/Samsung/SK hynix roadmaps `[R6]`, `[R8]`).
15. **Fabrication complexity:** High (patterning or grading coercive fields of sub-domains inside a vertical 3D hole is non-trivial).
16. **Relevant prior art:** Standard 3D FeNAND (`[R8]`, `[P3]`, `[P4]`), dual-bit/segmented-gate planar FeFET (`[R7]`).
17. **Novelty uncertainty:** Medium. Planar segmented-gate FeFETs exist (`[R7]`); *3D vertical coercive-field-graded quantized binary-domain coupling* with single-pulse aggregate readout needs a targeted claim search (`PRIOR_ART_AND_PATENT_REVIEW.md` §3).
18. **Falsifiable experiment:** Fabricate a planar 3-segment area/E_c-graded HZO/IGZO test structure; compare endurance (Vₜₕ-window collapse cycles) and 85 °C bake retention of its 8 quantized states against a single-domain HZO FeFET programmed with staircase partial-polarization pulses. *Falsified if:* quantized states merge faster than staircase MLC or E_c separation collapses during wake-up.
19. **Main reasons it might fail:** Coercive-field distributions across HZO polycrystalline grains overlap too broadly; electrostatic crosstalk between adjacent sub-domains; complex 3D lithography/ALD grading.

---

## Hypothesis H2 — Orthogonal Dual-Observable FeFET-ReRAM Cell (DO-NVM)

- **Target Gaps:** `P1`
1. **Scientific principle:** Encode bits across **two independent physical observables** inside one cell footprint rather than subdividing a single Vₜₕ axis—e.g., ferroelectric polarization **±Pᵣ** (shift in Vₜₕ) × resistive filament state **LRS/HRS** (channel/drain conductance modulation).
2. **Proposed physical mechanism:** A hybrid HZO gate stack controls the electrostatic potential (bits $b_0, b_1$), while an integrated thin TaOₓ/HfO₂ interfacial resistive element in series modulates peak conductance (bits $b_2, b_3$), yielding $2^2 \times 2^2 = 16$ states (4 bits/cell) with only 4 levels per physical axis.
3. **Memory-cell architecture:** Vertical 1T-1R merged cell where the drain-side contact hosts the self-limiting TaOₓ/HfO₂ resistive layer.
4. **Write operation:** Orthogonal write regimes: short low-current field pulse switches FeFET polarization; compliance-limited current pulse sets/resets resistive filament.
5. **Read operation:** Two-point I–V read (subthreshold slope/Vₜₕ extracts Pᵣ; linear-region saturation current extracts R).
6. **Erase operation:** Independent polarity reset for each axis; no block erase.
7. **Physical storage mechanism:** Combined ferroelectric dipole state + oxygen-vacancy filament state.
8. **Expected density (Estimated):** **4 bits/cell** at TLC-or-better noise margins, potentially scaling to **5–6 bits/cell** (32–64 states) if each axis holds 3 bits.
9. **Retention (Estimated):** Limited by whichever axis degrades faster (typically filament relaxation in ReRAM at >85 °C).
10. **Endurance (Estimated):** **10⁵–10⁶ cycles** (bottlenecked by filament switching fatigue).
11. **Energy (Estimated):** Moderate (ReRAM set/reset higher than pure FeFET field switching).
12. **Latency (Estimated):** Read ~20–100 ns (two-point sense); Write ~50–200 ns.
13. **Error probability:** Potentially lower than 16-level scalar QLC *if* axes remain decoupled; severe if filament electric field disturbs HZO polarization.
14. **Manufacturing feasibility:** Low–Moderate (combines two distinct material stacks and thermal budgets).
15. **Fabrication complexity:** Very High.
16. **Prior art:** Separate FeFET (`[R7]`) and ReRAM (`[R10]`) stacks; hybrid ferroelectric-resistive memristors exist in neuromorphic literature.
17. **Novelty uncertainty:** High (multi-modal hybrid devices are frequently studied for CiM; mass-storage decoupling is the differentiator).
18. **Falsifiable experiment:** Measure Vₜₕ shift during 10³ ReRAM SET/RESET cycles on a merged HZO/TaOₓ test device. *Falsified if:* cross-coupling shifts Vₜₕ by >25% of one state margin.
19. **Main reasons it might fail:** Electrical/thermal cross-coupling destroys orthogonality; filament variability swamps the ferroelectric read margin; yield penalty from two defect-sensitive layers.

---

## Hypothesis H3 — Drift-Invariant Differential Pair & Permutation Encoding (DIPE-Array)

- **Target Gaps:** `P1`, `P3`, `P6`
1. **Scientific principle:** Store information in the **relative ordering (rank / permutation)** or **signed difference** of a small group of co-located physical cells rather than absolute voltage thresholds. Common-mode temporal retention drift, temperature shifts, and imprint cancel out mathematically before ECC.
2. **Proposed physical mechanism:** Not a new atomistic phenomenon—a **physics-aware cell-array encoding architecture** paired with analog differential comparator sense amplifiers. For example, grouping 4 adjacent cells with 4 distinguishable levels yields $4! = 24$ permutations (4.58 bits per group) or rank-modulated multi-level symbols resistant to monotonic drift.
3. **Memory-cell architecture:** Works over **any** drift-prone NVM (3D NAND, FeNAND `[R8]`, or selectorless ReRAM `[R9]`). Pairs adjacent cells on the same word-line so they share identical thermal/wear history.
4. **Write operation:** Encode codeword via permutation/differential mapping; program cells concurrently with relaxed verify tolerances.
5. **Read operation:** Analog winner-take-all / differential comparator chain reads relative ordering in one pass—eliminating multiple soft-read retry loops.
6. **Erase operation:** Inherits underlying memory medium.
7. **Physical storage mechanism:** Relative physical state differences within a thermally matched cell cluster.
8. **Expected density (Estimated):** **Trade-off!** Raw bits/cell *drops* vs. absolute MLC unless paired with tighter cell pitch or drastically reduced LDPC parity (e.g., reclaiming 8–12% ECC overhead + enabling PLC-like spacing safely). Net gain is **system-level usable bits/mm²**, not raw physics.
9. **Retention (Estimated):** Major extension (2×–10× effective retention window under uniform drift, theoretical).
10. **Endurance (Estimated):** Higher effective endurance (wider permissible drift before UBER limit).
11. **Energy (Estimated):** Lower read energy (fewer soft-decision retries).
12. **Latency (Estimated):** Faster tail read latency (single differential pass).
13. **Error probability:** Sharply reduced under correlated common-mode drift; vulnerable to uncorrelated cell-to-cell RTN.
14. **Manufacturing feasibility:** **Very High** (pure CMOS sense-amp & controller change; compatible with existing fabs).
15. **Fabrication complexity:** Low–Moderate.
16. **Prior art:** Rank Modulation for Flash (Jiang et al., 2009 ISIT — *note: classic information-theory literature, verify exact ref in Phase 1.5*), differential SLC/MLC in FeRAM/ReRAM.
17. **Novelty uncertainty:** **High** — basic rank modulation is well-known prior art; novelty would require *joint* hardware co-design with e.g. QBD-FeNAND (`H1`) + adaptive asymmetric LDPC.
18. **Falsifiable experiment:** Monte Carlo noise + drift simulation in Python (`theory/noise_models.py`) comparing net *post-ECC usable bits/cell* of absolute QLC/PLC vs. differential/rank-coded clusters across realistic correlated-drift ratios ($\rho \in [0, 0.95]$). *Falsified if:* net post-ECC density loses to standard LDPC-protected QLC across $\rho \le 0.8$.
19. **Main reasons it might fail:** Independent random noise (RTN, shot noise) dominates over correlated drift in scaled cells, meaning differential coding wastes raw state entropy.

---

## Hypothesis H4 — Monolithic BEOL-Stacked Self-Rectifying 3D Vertical ReRAM with Phase-Engineered Barrier (SR-VRx)

- **Target Gaps:** `P4`, `P5`, `P8`
1. **Scientific principle:** Eliminate discrete OTS selectors and access transistors completely by embedding a **quantum-tunneling asymmetric barrier** directly inside every cell node, enabling ultra-dense passive 4F² 3D vertical crossbars fabricated below 400 °C (BEOL-compatible over active CMOS).
2. **Proposed physical mechanism:** Bilayer dielectric stack (e.g., HfO₂/TaOₓ or graded Al₂O₃/TiO₂) where oxygen-vacancy migration alters the effective tunneling barrier width asymmetrically under forward vs. reverse bias (`[R9]`).
3. **Memory-cell architecture:** Vertical pillar electrode intersecting horizontal word-line planes—no channel etch doping needed.
4. **Write / Read / Erase:** Bipolar pulse sets/resets barrier resistance; unipolar low-voltage read senses current while unselected cells sit in reverse/low-bias blocking regime (rectification ratio >10⁴ target `[R9]`).
5. **Physical storage mechanism:** Tunable asymmetric tunneling barrier / localized oxygen-vacancy distribution.
6. **Expected density (Estimated):** **~40–100+ Gb/mm²** at 100–200+ stacked layers (theoretical geometric 4F² × $L$ tiers), heavily contingent on array-size limits from IR drop.
7. **Retention (Estimated):** Unproven at >85 °C for MLC; binary ~1–10 yrs target.
8. **Endurance (Estimated):** 10⁵–10⁶ cycles reported in select lab bilayers `[R9]`; needs >10⁷ for broad SCM.
9. **Energy (Estimated):** Very low (fJ-level switching reported in small demos `[R9]`).
10. **Latency (Estimated):** ~10–100 ns.
11. **Error probability:** Moderate–High at gigabit scale due to half-select sneak leakage accumulation and filament stochasticity.
12. **Manufacturing feasibility:** Moderate (ALD bilayers are CMOS-friendly, low thermal budget).
13. **Fabrication complexity:** Moderate (much simpler mask count than transistor-based vertical arrays).
14. **Prior art:** Pt/HfO₂/TaOₓ/Ta, NiOₓ/Al₂O₃, Si/SiO₂/Si self-rectifying crossbars (`[R9]`, `[P5]`).
15. **Novelty uncertainty:** Medium–High (incremental bilayer material choice alone has crowded prior art).
16. **Falsifiable experiment:** Simulate array-level IR drop and read margin for 128×128 to 4096×4096 passive crossbars across rectification ratios $10^2$–$10^6$; test 10⁵ cycle barrier stability in a bilayer junction. *Falsified if:* gigabit-feasible sub-arrays require RR > 10⁷ (physically unachievable with usable read current).
17. **Main reasons it might fail:** Fundamental trade-off between **high read current** (for fast smartphone reads) and **ultra-high rectification ratio** (for sneak-path blocking); filament drift.

---

## Hypothesis H5 — Dual-Mode Volatile/Non-Volatile Hybrid Cell (Unifying LPDDR + Storage Tier)

- **Target Gaps:** `P7`, `P8`
1. **Scientific principle:** Use a **charge-assisted ferroelectric or low-retention fast state** alongside a **deep non-volatile state** inside the same vertical cell array, allowing mobile apps to treat hot working pages as near-DRAM speed while cold data stays non-volatile—saving PCB area and copy energy.
2. **Physical mechanism:** Low-amplitude pulse writes volatile/short-retention capacitive charge state (fast, near-infinite endurance); high-amplitude pulse switches permanent HZO polarization (`[R1]`).
3. **Architecture:** Vertical 1T-1FeCAP or IGZO-channel FeFET stack (`[R6]`) with dual-mode controller.
4. **Expected density:** Does **not** beat pure 3D FeNAND density alone, but saves total **motherboard silicon footprint** (merging part of DRAM + Flash).
5. **Retention / Endurance:** Fast mode: ms–s retention, >10¹² endurance; NV mode: >10 yrs, 10⁶–10⁸ cycles.
6. **Energy / Latency:** ~10–50 ns fast mode; ~100–500 ns NV mode.
7. **Manufacturing feasibility:** Moderate.
8. **Novelty uncertainty:** Medium (hybrid FeRAM/DRAM concepts exist in literature).
9. **Falsifiable experiment:** Device TCAD + cycle-endurance test separating capacitive-only vs. ferroelectric switching regimes. *Falsified if:* capacitive cycling still fatigues the HZO lattice.
10. **Main reasons it might fail:** Hard to isolate volatile vs. non-volatile domains cleanly; Android OS/kernel assumes separate DRAM + block storage abstractions.

---

## Hypothesis H6 — Ferroelectric-Modulated 2D-Material (MoS₂ / WSe₂) Ultra-Thin Stacked Channel

- **Target Gaps:** `P4`, `P1`
1. **Scientific principle:** Replace poly-Si (~20–30 nm thick) or IGZO channels with atomically thin (~0.7 nm monolayer) **transition metal dichalcogenide (TMD)** channels (e.g., MoS₂), drastically shrinking vertical pitch per tier and boosting electrostatic gate control.
2. **Physical mechanism:** Atomic-thickness channel eliminates short-channel effects and grain-boundary scattering while coupling strongly to ultra-thin (<5 nm) HZO gate dielectrics.
3. **Architecture:** Multi-tier horizontal/vertical nanosheet FeFET stacks.
4. **Expected density (Estimated):** **Potentially >2× layer density** per vertical micrometer compared to poly-Si 3D NAND if pitch shrinks proportionally.
5. **Retention / Endurance:** Promising in single-device demos; wafer-scale defect density remains poor.
6. **Manufacturing feasibility:** **Low** (large-area defect-free TMD deposition at BEOL temps with low contact resistance is still unsolved).
7. **Novelty uncertainty:** Medium (2D FeFETs are heavily published, less so for 3D mass-storage strings).
8. **Falsifiable experiment:** Measure wafer-scale mobility/Vₜₕ variability across 10⁴ ALD/CVD MoS₂-HZO devices. *Falsified if:* σ(Vₜₕ) exceeds 150 mV (breaks MLC).
9. **Main reasons it might fail:** High contact resistance, sulfur-vacancy defects, poor wafer-scale uniformity, lack of foundry readiness.

---

## Hypothesis H7 — Proton/Ion-Gated Electrochemical Solid-State Memory (ECRAM-3D)

- **Target Gaps:** `P1`, `P2`
1. **Scientific principle:** Modulate channel conductivity reversibly and analogously via solid-state intercalation of ultra-small ions (H⁺, Li⁺, or O²⁻) into a transition-metal oxide (e.g., WO₃, NiO, LiCoO₂) across a solid electrolyte.
2. **Physical mechanism:** Deterministic bulk ion concentration shift—unlike stochastic ReRAM filament creation—enables symmetric, low-noise multi-level conductance states (potentially 3–5+ bits/cell).
3. **Architecture:** 3-terminal vertical electrochemical transistor array.
4. **Expected density:** Lower geometric density than 2-terminal crossbars (3-terminal routing), offset *if* >5 bits/cell succeeds reliably.
5. **Retention / Endurance:** High endurance potential (>10⁶–10⁸); **retention at 85 °C is fragile** due to thermally activated ion diffusion.
6. **Energy / Latency:** Very low write energy (sub-pJ), moderate-to-slow write latency (µs–ms due to ion drift).
7. **Manufacturing feasibility:** Low (mobile ions like Li⁺ are strict CMOS contaminants; H⁺ requires hermetic encapsulation).
8. **Novelty uncertainty:** Medium (ECRAM widely researched for AI analog synapses, rarely viable for mass storage).
9. **Falsifiable experiment:** 85 °C accelerated retention bake on 32-level H⁺/WO₃ cell. *Falsified if:* >10% state overlap occurs within 1 hour at 85 °C.
10. **Main reasons it might fail:** CMOS contamination, ion leakage/self-discharge at smartphone temperatures, poor encapsulation yield.

---

## Hypothesis H8 — Skyrmion / Chiral Domain-Wall 3D Racetrack Array

- **Target Gaps:** `P2`, `P7`
1. **Scientific principle:** Store strings of magnetic bits as nanoscale topological spin textures (skyrmions) or domain walls inside vertical ferromagnetic nanowires, shifted sequentially past a single fixed read/write MTJ head via spin-orbit torque pulses.
2. **Physical mechanism:** Topological protection makes skyrmions resistant to small defects; shifting a 64–256 bit nanowire past one MTJ amortizes transistor footprint to **≪1F² per bit**.
3. **Architecture:** Vertical magnetic nanowire "forest" integrated above CMOS drivers.
4. **Expected density (Estimated):** Very high theoretical volumetric density if skyrmion diameter scales <10 nm.
5. **Retention / Endurance:** Near-infinite endurance (>10¹⁵ cycles); good retention if thermal barrier Δ > 40–60 k_B T.
6. **Energy / Latency:** Low shifting energy, sequential access latency (~ns–µs per shift).
7. **Manufacturing feasibility:** **Very Low** (pinning at wire edge roughness, Skyrmion Hall effect deflecting textures into walls, extreme thermal stability vs. size trade-off).
8. **Novelty uncertainty:** Low–Medium (racetrack memory pioneered by Parkin/IBM; vertical skyrmion mass storage faces steep engineering prior art).
9. **Falsifiable experiment:** Micromagnetic simulation (MuMax3) + nanofab nanowire test under realistic 1–2 nm edge roughness at 350 K. *Falsified if:* >1% shift bit-error rate due to pinning or thermal annihilation.
10. **Main reasons it might fail:** Stochastic pinning/depinning errors ruin shift synchronization; Skyrmion Hall deflection; high aspect-ratio magnetic etching.

---

## Hypothesis H9 — Phase-Change + Integrated Thermoelectric Self-Thermal-Reset Cell (TE-PCM)

- **Target Gaps:** `P8`
1. **Scientific principle:** Reduce PCM's prohibitive melt-reset power and adjacent-cell thermal crosstalk by embedding ultra-low thermal conductivity superlattice barriers (e.g., TiTe₂/Sb₂Te₃ or graphene thermal spacers) around a confined nanoscale phase-change volume.
2. **Physical mechanism:** Phonon scattering at mismatched interfaces traps Joule heat strictly inside the active chalcogenide voxel during reset, lowering melt current by 5×–10× while isolating neighbors.
3. **Architecture:** 3D cross-point PCM with confined interfacial thermal barrier layer + OTS selector.
4. **Expected density:** Competitive with 3D XPoint (~4F² × tiers).
5. **Retention / Endurance:** >10 yrs binary; 10⁸–10⁹ cycles (`[R10]`).
6. **Energy / Latency:** Moderate–Low (better than std PCM, still above FeFET).
7. **Manufacturing feasibility:** Low–Moderate (atomic-scale superlattice deposition inside 3D vias is costly).
8. **Novelty uncertainty:** Medium (interfacial PCM / iPCM well-studied in literature).
9. **Falsifiable experiment:** Electro-thermal FEM simulation comparing peak reset power & adjacent-cell temperature rise with/without superlattice barrier. *Falsified if:* thermal leakage through metal electrodes dominates (>70% heat loss).
10. **Main reasons it might fail:** Metal bit-line/word-line electrodes act as massive heat sinks defeating barrier isolation; amorphous resistance drift remains unsolved.

---

## Hypothesis H10 — Photonic / Solid-State Micro-Resonator Spectral Multiplexing Cell

- **Target Gaps:** `P1`
1. **Scientific principle:** Store multiple bits at one physical location using **distinct optical wavelengths (spectral hole burning / multi-resonant micro-cavities)** rather than voltage levels, inspired by volumetric optical storage (`[R5]`).
2. **Physical mechanism:** Coupled phase-change or electro-optic nanoresonators tuned to different resonant frequencies shift their reflection/transmission dip independently upon writing.
3. **Architecture:** Chip-scale silicon-photonic waveguide matrix with embedded PCM nanoresonators.
4. **Expected density:** **Very Low** for smartphone mass storage—optical diffraction limit (~λ/2n ≈ 200–500 nm) makes each resonator **100×–1000× larger** in area than a 10–20 nm electronic memory cell!
5. **Retention / Endurance:** High if PCM/glass-based.
6. **Energy / Latency:** Low optical read energy; laser integration & thermal tuning overhead high.
7. **Manufacturing feasibility:** Very Low for consumer mobile BGA package.
8. **Novelty uncertainty:** Low (photonic WDM memories widely published).
9. **Falsifiable experiment:** Calculate physical footprint per bit including laser/mux overhead vs. Micron G11's **~42 Gb/mm²** (`[S2]`). *Already effectively falsified for smartphone mass-storage density by the optical diffraction limit.*
10. **Main reasons it might fail:** Fundamental diffraction limit prevents matching nanoscale electronic cell density inside a 117 mm³ package without exotic near-field optics (unsuitable for mobile).

---

## Summary Comparison Across Hypotheses

| ID | Short Name | Primary Attack | Density Potential vs. 2026 NAND | Mobile Fit | Key Risk |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **H1** | QBD-FeNAND | `P1, P2, P3, P7` | High (1.3–2.5× net usable) | **Very High** | E_c overlap across HZO grains |
| **H2** | DO-NVM (FeFET+ReRAM) | `P1` | High (4–6 bits/cell) | Moderate | Cross-coupling between axes |
| **H3** | DIPE-Array (Encoding) | `P1, P3, P6` | Moderate (net ECC/drift reclaim) | **Very High** | Fails if RTN > correlated drift |
| **H4** | SR-VRx (Selectorless 3D) | `P4, P5, P8` | High (4F² × tiers) | High | Read current vs. RR trade-off |
| **H5** | Hybrid Volatile/NV Cell | `P7, P8` | Low–Moderate (system area win) | Moderate | OS/controller complexity |
| **H6** | 2D-TMD FeFET Stack | `P4, P1` | Very High (>2× vertical pitch) | Low (near term) | Wafer-scale defects/contacts |
| **H7** | ECRAM-3D | `P1, P2` | Moderate (analog MLC) | Very Low | Li⁺/H⁺ contamination & drift |
| **H8** | 3D Skyrmion Racetrack | `P2, P7` | Very High (≪1F²/bit) | Very Low | Pinning errors & Skyrmion Hall |
| **H9** | TE-PCM | `P8` | Moderate | Low–Moderate | Electrode heat-sinking losses |
| **H10** | Photonic WDM Cell | `P1` | **Very Low** (diffraction limit) | Very Low | Fails area density by 100×+ |
