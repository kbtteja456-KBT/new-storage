`timescale 1ns/1ps
// =============================================================================
// shared_periph_if.sv — Shared CMOS-Under-Array Peripheral Bus Interface
// =============================================================================
module shared_periph_if import m3d_pkg::*; (
  input  logic        mux_valid,
  input  logic        rd_en,
  input  logic        wr_en,
  input  logic [71:0] wr_code,
  output logic        periph_busy,
  output logic [71:0] sense_amp_data,
  input  logic [71:0] array_bus_rdata,
  output logic [71:0] array_bus_wdata,
  output logic        array_bus_we,
  output logic        array_bus_re
);
  always_comb begin
    array_bus_we    = mux_valid && wr_en;
    array_bus_re    = mux_valid && rd_en;
    array_bus_wdata = array_bus_we ? wr_code : 72'd0;
    sense_amp_data  = array_bus_re ? array_bus_rdata : 72'd0;
    periph_busy     = array_bus_we || array_bus_re;
  end
endmodule : shared_periph_if
