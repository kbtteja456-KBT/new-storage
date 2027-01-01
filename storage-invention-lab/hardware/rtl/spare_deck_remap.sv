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
  logic [NUM_DECKS-1:0]       bad_flag;
  logic [DECK_W-1:0]          remap_lut [0:NUM_DECKS-1];
  logic [$clog2(NUM_SPARE_DECKS+1)-1:0] spares_used;

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      bad_flag    <= '0;
      spares_used <= '0;
      for (int i = 0; i < NUM_DECKS; i++) begin
        remap_lut[i] <= DECK_W'(i);
      end
    end else if (remap_en && (bad_deck < NUM_DECKS) && !bad_flag[bad_deck]) begin
      if (spares_used < NUM_SPARE_DECKS) begin
        bad_flag[bad_deck]  <= 1'b1;
        remap_lut[bad_deck] <= DECK_W'(NUM_DECKS + spares_used);
        spares_used         <= spares_used + 1'b1;
      end
    end
  end

  always_comb begin
    spare_exhausted = (spares_used >= NUM_SPARE_DECKS);
    if (req_deck < NUM_DECKS) begin
      phys_deck    = remap_lut[req_deck];
      was_remapped = bad_flag[req_deck];
    end else begin
      phys_deck    = req_deck;
      was_remapped = 1'b0;
    end
  end
endmodule : spare_deck_remap
