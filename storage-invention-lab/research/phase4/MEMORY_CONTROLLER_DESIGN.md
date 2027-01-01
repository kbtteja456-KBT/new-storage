# Memory Controller & Pillar Mux Design Notes

Covers both **`MEMORY_CONTROLLER_DESIGN.md`** and **`PILLAR_MUX_DESIGN.md`** requirements concisely (see standalone `PILLAR_MUX_DESIGN.md` alongside this file).

## 1. Controller FSM (`m3d_memory_controller.sv`)

- **`ST_IDLE`**: Accepts `m3d_req_t` when `resp.ready`. Routes immediately to `ST_THROTTLE` on `thermal_shutdown`, or `ST_ERROR` on out-of-range deck (`deck >= NUM_DECKS`).
- **`ST_DECODE`**: Executes `CMD_REMAP` / `CMD_STATUS` / `CMD_FLUSH` in 1 cycle; routes `CMD_READ` / `CMD_WRITE` to `ST_MUX_WAIT`; rejects unknown commands to `ST_ERROR`.
- **`ST_MUX_WAIT`**: Holds `mux_latency_cycles` (`1` cycle for 8–32 decks, `2` cycles for 64–80 decks) while the shared vertical pillar bus settles.
- **`ST_ARRAY_OP`**: Enables `row_col_decoder` + `write_controller`/`read_controller` through `shared_periph_if`. Writes commit to the backing array and return to `ST_IDLE`; reads proceed to `ST_ECC_CHECK`.
- **`ST_ECC_CHECK`**: Evaluates SECDED syndrome, asserts `resp.valid`, `err_single`, or `err_double`, updates diagnostic counters, and returns to `ST_IDLE`.
- **`ST_THROTTLE`**: Pauses array operations while `throttle_active` remains asserted (hysteresis clears ≤ 68 °C).

## 2. Power-Loss Recovery Assumption
Because the underlying storage cells are non-volatile 1-bit SLC resistive elements, resetting controller registers (`rst_n = 0`) clears volatile telemetry/FSM state while preserving stored data (verified in `test_invalid_address_and_power_loss_recovery`). Note: persistent storage of the **spare-deck remap LUT** must be backed by a dedicated non-volatile metadata deck in production hardware.
