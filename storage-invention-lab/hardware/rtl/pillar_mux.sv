`timescale 1ns/1ps
// =============================================================================
// pillar_mux.sv — Shared Vertical Pillar Multiplexer (D_SHARED_PERIPH_M3D)
// Routes shared peripheral sense-amp/write-driver bus to selected bank/deck/pillar.
// =============================================================================
module pillar_mux import m3d_pkg::*; (
  input  logic                en,
  input  logic [BANK_W-1:0]   bank_sel,
  input  logic [DECK_W-1:0]   deck_sel,
  input  logic [PILLAR_W-1:0] pillar_sel,
  output logic                mux_valid,
  output logic [1:0]          mux_latency_cycles,
  output logic [BANK_W+DECK_W+PILLAR_W-1:0] global_pillar_addr
);
  localparam logic [DECK_W-1:0] TOTAL_DECKS_W = DECK_W'(NUM_DECKS + NUM_SPARE_DECKS);
  always_comb begin
    mux_valid = en && (deck_sel < TOTAL_DECKS_W);
    global_pillar_addr = {bank_sel, deck_sel, pillar_sel};
    // Shared mux settling scales mildly with deck count (modeled: 1 cycle <=32d, 2 cycles >32d)
    mux_latency_cycles = (NUM_DECKS > 32) ? 2'd2 : 2'd1;
  end
endmodule : pillar_mux
