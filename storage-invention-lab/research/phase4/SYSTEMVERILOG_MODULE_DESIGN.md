# SystemVerilog Module Design Inventory

All 14 synthesizable-style SystemVerilog files live in [hardware/rtl/](../../hardware/rtl/):

| File | Role | Key Ports / Behavior |
| :--- | :--- | :--- |
| `m3d_pkg.sv` | Shared package | Parameters (`NUM_BANKS`, `NUM_DECKS`, `NUM_SPARE_DECKS`), enums (`m3d_cmd_e`, `ctrl_state_e`), packed structs |
| `m3d_memory_controller.sv` | Top-level FSM controller | Coordinates `IDLE → DECODE → MUX_WAIT → ARRAY_OP → ECC_CHECK → IDLE`, error & throttle paths |
| `bank_selector.sv` | Bank arbiter | Priority grant across 4 banks + `conflict_detected` flag |
| `pillar_mux.sv` | Shared vertical pillar mux | Global `{bank, phys_deck, pillar}` routing + `mux_latency_cycles` (`1` for ≤32d, `2` for >32d) |
| `row_col_decoder.sv` | WL/BL decoder | One-hot row/column enables for selected vertical deck |
| `read_controller.sv` | SLC read sequencer | Routes array 72-bit codeword to ECC decoder |
| `write_controller.sv` | SLC write sequencer | Issues write pulse with `thermal_shutdown` inhibit |
| `shared_periph_if.sv` | CMOS-under-array bus IF | Gates array read/write enables via `mux_valid` |
| `ecc_secded_enc.sv` | SECDED(72,64) encoder | Generates 7 Hamming parity + 1 overall parity bit |
| `ecc_secded_dec.sv` | SECDED(72,64) decoder | Computes syndrome + flags `err_single` / `err_double` *(production H-matrix noted)* |
| `spare_deck_remap.sv` | Spare-deck LUT | Maps defective decks to spare BEOL decks; reports `spare_exhausted` |
| `wear_monitor.sv` | Wear telemetry | Per-deck write counter + `wear_warn` alert |
| `thermal_throttle.sv` | Thermal FSM | Hysteresis: throttle ≥75 °C, shutdown ≥85 °C, resume ≤68 °C |
| `status_diag_if.sv` | Diagnostics | Tracks total reads, writes, SBE, DBE, remaps, throttle events |
