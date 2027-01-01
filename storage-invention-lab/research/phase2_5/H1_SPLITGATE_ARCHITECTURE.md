# H1-SplitGate Architecture Specification

**Status:** Phase 2.5 Research Specification (No RTL / No Silicon Claims)
**Simulation Source:** [splitgate_simulator.py](../../simulation/splitgate_simulator.py)

## 1. Design Motivation

In Phase 2, the original coercive-field-graded `H1` (QBD-FeNAND) failed its Typical gate because polycrystalline HZO grain dispersion ($\sigma_{E_c} = 0.13\text{ MV/cm}$) overlapped adjacent graded coercive fields, causing **14.87% write-selectivity errors** (`p_ec_write_err`) on a single shared gate.

**H1-SplitGate** removes $E_c$ grading completely. Every cell stores **3 bits** inside **three physically separated, individually addressed binary (`±Pᵣ`) HZO ferroelectric pockets** (`P0`, `P1`, `P2`) weighted geometrically (`1 : 2 : 4` capacitance/area coupling) onto a **shared low-leakage IGZO oxide-semiconductor channel** (`[R6]`, `[R8]`) for single-pulse 8-level aggregate readout.

## 2. Structural Layout

```mermaid
flowchart LR
    subgraph Cell["Single 3-Bit H1-SplitGate Cell"]
        G0["Gate G0 (w=1)<br/>HZO Pocket P0 (±Pr)"]
        G1["Gate G1 (w=2)<br/>HZO Pocket P1 (±Pr)"]
        G2["Gate G2 (w=4)<br/>HZO Pocket P2 (±Pr)"]
        S1["Isolation Spacer"]
        S2["Isolation Spacer"]
        CH["Shared IGZO Aggregate Read Channel"]
        G0 --> CH
        G1 --> CH
        G2 --> CH
        G0 --- S1 --- G1 --- S2 --- G2
    end
```

- **Write paths:** Three independent word-line/split-gate electrodes (`G0`, `G1`, `G2`) drive their respective HZO pocket into saturated `+Pᵣ` or `-Pᵣ` using uniform nominal write overdrive ($E_{\text{write}} \approx 1.90\text{ MV/cm} \approx 1.58\times \mu_{E_c}$).
- **Read path:** One low-voltage aggregate channel read pulse measures combined threshold shift $\Delta V_{\text{th}} \propto \sum_{i=0}^{2} w_i P_{r,i}$ quantized into 8 levels (Gray-mapped for bit-error resilience).
- **In-place overwrite:** Bipolar pulses directly toggle any individual pocket without multi-MB block erase.

## 3. Non-Idealities Explicitly Included

We do **not** assume independent addressing gives zero write error or ideal switching independence:
- Finite overdrive under-switching when $E_{c,i} > E_{\text{write}} + \Delta E_g$.
- Parasitic **inter-pocket electrostatic disturb** ($\alpha_{\text{coup}} E_{\text{write}} + E_{\text{inhibit}}$) applied to the two unaddressed pockets during every write.
- Capacitive dilution of the aggregate read memory window (`c_parasitic_dilution`).
- Explicit physical area penalties for isolation spacers, 3 metal write routes/vias, and split-gate CMOS drivers.
