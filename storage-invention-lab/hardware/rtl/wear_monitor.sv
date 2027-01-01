`timescale 1ns/1ps
// =============================================================================
// wear_monitor.sv — Per-Deck Write Wear Counter & Alert Controller
// =============================================================================
module wear_monitor import m3d_pkg::*; #(
  parameter int WEAR_WARN_THRESHOLD = 32'd100000
) (
  input  logic              clk,
  input  logic              rst_n,
  input  logic              write_pulse,
  input  logic [DECK_W-1:0] deck_addr,
  output logic [31:0]       selected_deck_writes,
  output logic              wear_warn
);
  localparam logic [DECK_W-1:0] TOTAL_DECKS_W = DECK_W'(NUM_DECKS + NUM_SPARE_DECKS);
  logic [31:0] deck_writes [0:NUM_DECKS+NUM_SPARE_DECKS-1];

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      for (int i = 0; i < NUM_DECKS + NUM_SPARE_DECKS; i++) begin
        deck_writes[i] <= 32'd0;
      end
    end else if (write_pulse && (deck_addr < TOTAL_DECKS_W)) begin
      deck_writes[deck_addr] <= deck_writes[deck_addr] + 32'd1;
    end
  end

  always_comb begin
    selected_deck_writes = (deck_addr < TOTAL_DECKS_W) ? deck_writes[deck_addr] : 32'd0;
    wear_warn            = (selected_deck_writes >= WEAR_WARN_THRESHOLD);
  end
endmodule : wear_monitor
