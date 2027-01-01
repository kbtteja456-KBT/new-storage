`timescale 1ns/1ps
// =============================================================================
// read_controller.sv — 1-Bit SLC Array Read Sequencing Controller
// =============================================================================
module read_controller import m3d_pkg::*; (
  input  logic        en,
  input  logic [71:0] array_code_in,
  output logic [71:0] code_to_ecc,
  output logic        read_done
);
  always_comb begin
    code_to_ecc = en ? array_code_in : 72'd0;
    read_done   = en;
  end
endmodule : read_controller
