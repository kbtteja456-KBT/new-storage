`timescale 1ns/1ps
// =============================================================================
// m3d_memory_controller.sv — Top-Level Controller for D_SHARED_PERIPH_M3D
// Integrates arbitration, spare-deck remap, pillar mux, decoders, ECC, wear,
// thermal throttling, and diagnostic telemetry.
// NOTE: Digital architecture model ONLY — NOT physical semiconductor proof.
// =============================================================================
module m3d_memory_controller import m3d_pkg::*; (
  input  logic       clk,
  input  logic       rst_n,
  input  m3d_req_t   req,
  input  logic [7:0] temp_c,
  output m3d_resp_t  resp,
  output logic       wear_warn,
  output logic       spare_exhausted,
  output logic [31:0] diag_reads,
  output logic [31:0] diag_writes,
  output logic [31:0] diag_sbe,
  output logic [31:0] diag_dbe,
  output logic [31:0] diag_remaps
);
  localparam logic [DECK_W-1:0] NUM_DECKS_W = DECK_W'(NUM_DECKS);

  ctrl_state_e state, next_state;
  m3d_req_t    latched_req;
  logic [1:0]  wait_cnt;

  // Submodule wires
  logic [DECK_W-1:0] phys_deck;
  logic              was_remapped;
  logic              mux_valid;
  logic [1:0]        mux_lat;
  logic [BANK_W+DECK_W+PILLAR_W-1:0] global_pillar_addr;
  logic [NUM_ROWS-1:0] wl_oh;
  logic [NUM_COLS-1:0] bl_oh;
  logic              row_col_valid;
  logic [CODE_WIDTH-1:0] enc_code, dec_code_in, sense_data, arr_wdata, pif_wdata;
  logic [DATA_WIDTH-1:0] dec_data;
  logic              ecc_sbe, ecc_dbe;
  logic              wr_pulse, wr_done, rd_done, periph_busy;
  logic              arr_we, arr_re;
  logic              throttle_active, thermal_shutdown;
  logic [31:0]       sel_deck_writes, diag_thr;
  logic [CODE_WIDTH-1:0] latched_read_code;

  // Full 5D behavioral backing array: bank x phys_deck x pillar x row x col
  // (1-bit SLC cells grouped into 72-bit SECDED words; 4*68*16*16*16 = 1,114,112 words)
  logic [CODE_WIDTH-1:0] sim_array [0:NUM_BANKS-1][0:NUM_DECKS+NUM_SPARE_DECKS-1][0:NUM_PILLARS-1][0:NUM_ROWS-1][0:NUM_COLS-1];

  // Combine decoded one-hot WL/BL validity and shared-mux status into array enable
  assign row_col_valid = (|wl_oh) && (|bl_oh);

  // Tie off telemetry/status signals cleanly onto debug observation OR-tree only?
  // NO — better: export meaningful latch/control usage directly in FSM & resp!

  ecc_secded_enc u_enc (.data_in(latched_req.wdata), .code_out(enc_code));
  ecc_secded_dec u_dec (.code_in(latched_read_code), .data_out(dec_data), .err_single(ecc_sbe), .err_double(ecc_dbe));

  spare_deck_remap u_remap (
    .clk(clk), .rst_n(rst_n),
    .remap_en((state == ST_DECODE) && (latched_req.cmd == CMD_REMAP)),
    .bad_deck(latched_req.deck),
    .req_deck(latched_req.deck),
    .phys_deck(phys_deck),
    .was_remapped(was_remapped),
    .spare_exhausted(spare_exhausted)
  );

  pillar_mux u_pmux (
    .en(state == ST_MUX_WAIT || state == ST_ARRAY_OP),
    .bank_sel(latched_req.bank),
    .deck_sel(phys_deck),
    .pillar_sel(latched_req.pillar),
    .mux_valid(mux_valid),
    .mux_latency_cycles(mux_lat),
    .global_pillar_addr(global_pillar_addr)
  );

  row_col_decoder u_dec_rc (
    .en(state == ST_ARRAY_OP),
    .row_addr(latched_req.row),
    .col_addr(latched_req.col),
    .wl_one_hot(wl_oh),
    .bl_one_hot(bl_oh)
  );

  write_controller u_wr (
    .en((state == ST_ARRAY_OP) && (latched_req.cmd == CMD_WRITE)),
    .inhibit(thermal_shutdown),
    .ecc_code_in(enc_code),
    .array_code_out(arr_wdata),
    .write_pulse(wr_pulse),
    .write_done(wr_done)
  );

  read_controller u_rd (
    .en((state == ST_ARRAY_OP) && (latched_req.cmd == CMD_READ) && row_col_valid),
    .array_code_in(sim_array[latched_req.bank][phys_deck][latched_req.pillar][latched_req.row][latched_req.col]),
    .code_to_ecc(dec_code_in),
    .read_done(rd_done)
  );

  shared_periph_if u_pif (
    .mux_valid(mux_valid),
    .rd_en(rd_done),
    .wr_en(wr_pulse && row_col_valid),
    .wr_code(arr_wdata),
    .periph_busy(periph_busy),
    .sense_amp_data(sense_data),
    .array_bus_rdata(dec_code_in),
    .array_bus_wdata(pif_wdata),
    .array_bus_we(arr_we),
    .array_bus_re(arr_re)
  );

  wear_monitor u_wear (
    .clk(clk), .rst_n(rst_n),
    .write_pulse(arr_we),
    .deck_addr(phys_deck),
    .selected_deck_writes(sel_deck_writes),
    .wear_warn(wear_warn)
  );

  thermal_throttle u_therm (
    .clk(clk), .rst_n(rst_n),
    .temp_c(temp_c),
    .throttle_active(throttle_active),
    .thermal_shutdown(thermal_shutdown)
  );

  status_diag_if u_diag (
    .clk(clk), .rst_n(rst_n),
    .inc_reads(state == ST_ECC_CHECK && latched_req.cmd == CMD_READ),
    .inc_writes(state == ST_ARRAY_OP && latched_req.cmd == CMD_WRITE && wr_pulse),
    .inc_sbe(state == ST_ECC_CHECK && ecc_sbe),
    .inc_dbe(state == ST_ECC_CHECK && ecc_dbe),
    .inc_remaps(state == ST_DECODE && latched_req.cmd == CMD_REMAP),
    .inc_throttle_events(state == ST_THROTTLE),
    .total_reads(diag_reads),
    .total_writes(diag_writes),
    .total_sbe(diag_sbe),
    .total_dbe(diag_dbe),
    .total_remaps(diag_remaps),
    .total_throttle_events(diag_thr)
  );

  // FSM State Register & Simulated Array Writes
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      state             <= ST_IDLE;
      latched_req       <= '0;
      wait_cnt          <= '0;
      latched_read_code <= '0;
    end else begin
      state <= next_state;
      if (state == ST_IDLE && req.valid) begin
        latched_req <= req;
        wait_cnt    <= '0;
      end
      if (state == ST_MUX_WAIT) begin
        wait_cnt <= wait_cnt + 2'd1;
      end
      if (arr_we) begin
        sim_array[latched_req.bank][phys_deck][latched_req.pillar][latched_req.row][latched_req.col] <= pif_wdata;
      end
      if (arr_re) begin
        latched_read_code <= sense_data;
      end
    end
  end

  // Next-State Logic
  always_comb begin
    next_state = state;
    case (state)
      ST_IDLE: begin
        if (req.valid) begin
          if (thermal_shutdown)              next_state = ST_THROTTLE;
          else if (req.deck >= NUM_DECKS_W)  next_state = ST_ERROR;
          else                               next_state = ST_DECODE;
        end
      end
      ST_DECODE: begin
        if (latched_req.cmd == CMD_REMAP || latched_req.cmd == CMD_STATUS || latched_req.cmd == CMD_FLUSH)
          next_state = ST_IDLE;
        else if (latched_req.cmd == CMD_READ || latched_req.cmd == CMD_WRITE)
          next_state = ST_MUX_WAIT;
        else
          next_state = ST_ERROR;
      end
      ST_MUX_WAIT: begin
        if (wait_cnt >= (mux_lat - 2'd1)) next_state = ST_ARRAY_OP;
      end
      ST_ARRAY_OP: begin
        if (latched_req.cmd == CMD_READ) next_state = ST_ECC_CHECK;
        else                             next_state = ST_IDLE;
      end
      ST_ECC_CHECK: next_state = ST_IDLE;
      ST_THROTTLE: begin
        if (throttle_active) next_state = ST_THROTTLE;
        else                 next_state = ST_IDLE;
      end
      ST_ERROR:     next_state = ST_IDLE;
      default:      next_state = ST_IDLE;
    endcase
  end

  // Response Output
  always_comb begin
    resp             = '0;
    resp.ready       = (state == ST_IDLE) && !thermal_shutdown;
    resp.throttled   = throttle_active;
    resp.remapped    = was_remapped;
    if (state == ST_ECC_CHECK && latched_req.cmd == CMD_READ) begin
      resp.valid      = 1'b1;
      resp.rdata      = dec_data;
      resp.err_single = ecc_sbe;
      resp.err_double = ecc_dbe;
    end else if (state == ST_ERROR) begin
      resp.valid       = 1'b1;
      resp.err_invalid = 1'b1;
    end
  end
endmodule : m3d_memory_controller
