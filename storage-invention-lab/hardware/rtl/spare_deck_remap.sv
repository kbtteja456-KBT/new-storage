`timescale 1ns/1ps
// =============================================================================
// spare_deck_remap.sv — Faulty-Deck Detection & Spare-Deck Remapping LUT
// =============================================================================
module spare_deck_remap import m3d_pkg::*; (
  input  logic              clk,
  input  logic              rst_n,
  input  logic              remap_en,
  input  logic [DECK_W-1:0] bad_deck,
  input  logic [DECK_W-1:0] req_deck,
  output logic [DECK_W-1:0] phys_deck,
  output logic              was_remapped,
  output logic              spare_exhausted
);
  localparam int SPARE_CNT_W = $clog2(NUM_SPARE_DECKS + 1);
  localparam logic [DECK_W-1:0]      NUM_DECKS_W      = DECK_W'(NUM_DECKS);
  localparam logic [SPARE_CNT_W-1:0] NUM_SPARES_CNT_W = SPARE_CNT_W'(NUM_SPARE_DECKS);

  logic [NUM_DECKS-1:0]       bad_flag;
  logic [DECK_W-1:0]          remap_lut [0:NUM_DECKS-1];
  logic [SPARE_CNT_W-1:0]     spares_used;

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      bad_flag    <= '0;
      spares_used <= '0;
      for (int i = 0; i < NUM_DECKS; i++) begin
        remap_lut[i] <= DECK_W'(i);
      end
    end else if (remap_en && (bad_deck < NUM_DECKS_W) && !bad_flag[bad_deck[LOG_DECK_W-1:0]]) begin
      if (spares_used < NUM_SPARES_CNT_W) begin
        bad_flag[bad_deck[LOG_DECK_W-1:0]]  <= 1'b1;
        remap_lut[bad_deck[LOG_DECK_W-1:0]] <= NUM_DECKS_W + DECK_W'(spares_used);
        spares_used                         <= spares_used + SPARE_CNT_W'(1);
      end
    end
  end

  always_comb begin
    spare_exhausted = (spares_used >= NUM_SPARES_CNT_W);
    if (req_deck < NUM_DECKS_W) begin
      phys_deck    = remap_lut[req_deck[LOG_DECK_W-1:0]];
      was_remapped = bad_flag[req_deck[LOG_DECK_W-1:0]];
    end else begin
      phys_deck    = req_deck;
      was_remapped = 1'b0;
    end
  end
endmodule : spare_deck_remap
