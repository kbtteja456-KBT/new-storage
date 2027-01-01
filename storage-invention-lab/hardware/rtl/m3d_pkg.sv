`timescale 1ns/1ps
// =============================================================================
// m3d_pkg.sv — Shared parameters and types for D_SHARED_PERIPH_M3D
// NOTE: Digital architecture model ONLY. Does NOT prove physical feasibility.
// =============================================================================
package m3d_pkg;
  parameter int NUM_BANKS       = 4;
  parameter int NUM_DECKS       = 64;   // Configurable: 8, 16, 32, 64, 80
  parameter int NUM_SPARE_DECKS = 4;    // Redundant BEOL decks for remapping
  parameter int NUM_PILLARS     = 16;   // Vertical pillar group per bank (scaled for RTL sim)
  parameter int NUM_ROWS        = 16;
  parameter int NUM_COLS        = 16;
  parameter int DATA_WIDTH      = 64;   // Raw user payload width
  parameter int ECC_WIDTH       = 8;    // SECDED Hamming(72,64) parity bits
  parameter int CODE_WIDTH      = DATA_WIDTH + ECC_WIDTH; // 72 bits

  parameter int BANK_W     = $clog2(NUM_BANKS);
  parameter int LOG_DECK_W = $clog2(NUM_DECKS);
  parameter int DECK_W     = $clog2(NUM_DECKS + NUM_SPARE_DECKS);
  parameter int PILLAR_W   = $clog2(NUM_PILLARS);
  parameter int ROW_W      = $clog2(NUM_ROWS);
  parameter int COL_W      = $clog2(NUM_COLS);

  typedef enum logic [2:0] {
    CMD_NOP     = 3'd0,
    CMD_READ    = 3'd1,
    CMD_WRITE   = 3'd2,
    CMD_REMAP   = 3'd3,
    CMD_STATUS  = 3'd4,
    CMD_FLUSH   = 3'd5
  } m3d_cmd_e;

  typedef enum logic [2:0] {
    ST_IDLE      = 3'd0,
    ST_DECODE    = 3'd1,
    ST_MUX_WAIT  = 3'd2,
    ST_ARRAY_OP  = 3'd3,
    ST_ECC_CHECK = 3'd4,
    ST_THROTTLE  = 3'd5,
    ST_ERROR     = 3'd6
  } ctrl_state_e;

  typedef struct packed {
    logic                valid;
    m3d_cmd_e            cmd;
    logic [BANK_W-1:0]   bank;
    logic [DECK_W-1:0]   deck;
    logic [PILLAR_W-1:0] pillar;
    logic [ROW_W-1:0]    row;
    logic [COL_W-1:0]    col;
    logic [DATA_WIDTH-1:0] wdata;
  } m3d_req_t;

  typedef struct packed {
    logic                ready;
    logic                valid;
    logic [DATA_WIDTH-1:0] rdata;
    logic                err_single;   // Corrected 1-bit SECDED error
    logic                err_double;   // Uncorrectable 2-bit SECDED error
    logic                err_invalid;  // Invalid deck/command/address
    logic                throttled;    // Thermal throttle active
    logic                remapped;     // Served via spare deck
  } m3d_resp_t;
endpackage : m3d_pkg
