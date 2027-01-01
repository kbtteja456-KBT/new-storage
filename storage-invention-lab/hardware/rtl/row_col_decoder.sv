`timescale 1ns/1ps
// =============================================================================
// row_col_decoder.sv — Row and Column Decoder for Selected Vertical Deck
// =============================================================================
module row_col_decoder import m3d_pkg::*; (
  input  logic              en,
  input  logic [ROW_W-1:0]  row_addr,
  input  logic [COL_W-1:0]  col_addr,
  output logic [NUM_ROWS-1:0] wl_one_hot,
  output logic [NUM_COLS-1:0] bl_one_hot
);
  always_comb begin
    wl_one_hot = '0;
    bl_one_hot = '0;
    if (en) begin
      wl_one_hot[row_addr] = 1'b1;
      bl_one_hot[col_addr] = 1'b1;
    end
  end
endmodule : row_col_decoder
