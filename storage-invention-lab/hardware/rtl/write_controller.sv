`timescale 1ns/1ps
// =============================================================================
// write_controller.sv — 1-Bit SLC Array Write Sequencing Controller
// =============================================================================
module write_controller import m3d_pkg::*; (
  input  logic        en,
  input  logic        inhibit,
  input  logic [71:0] ecc_code_in,
  output logic [71:0] array_code_out,
  output logic        write_pulse,
  output logic        write_done
);
  always_comb begin
    write_pulse    = en && !inhibit;
    array_code_out = write_pulse ? ecc_code_in : 72'd0;
    write_done     = write_pulse;
  end
endmodule : write_controller
