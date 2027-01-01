`timescale 1ns/1ps
// =============================================================================
// status_diag_if.sv — Memory Status & Diagnostic Telemetry Interface
// =============================================================================
module status_diag_if (
  input  logic        clk,
  input  logic        rst_n,
  input  logic        inc_reads,
  input  logic        inc_writes,
  input  logic        inc_sbe,
  input  logic        inc_dbe,
  input  logic        inc_remaps,
  input  logic        inc_throttle_events,
  output logic [31:0] total_reads,
  output logic [31:0] total_writes,
  output logic [31:0] total_sbe,
  output logic [31:0] total_dbe,
  output logic [31:0] total_remaps,
  output logic [31:0] total_throttle_events
);
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      total_reads           <= 32'd0;
      total_writes          <= 32'd0;
      total_sbe             <= 32'd0;
      total_dbe             <= 32'd0;
      total_remaps          <= 32'd0;
      total_throttle_events <= 32'd0;
    end else begin
      if (inc_reads)           total_reads           <= total_reads + 32'd1;
      if (inc_writes)          total_writes          <= total_writes + 32'd1;
      if (inc_sbe)             total_sbe             <= total_sbe + 32'd1;
      if (inc_dbe)             total_dbe             <= total_dbe + 32'd1;
      if (inc_remaps)          total_remaps          <= total_remaps + 32'd1;
      if (inc_throttle_events) total_throttle_events <= total_throttle_events + 32'd1;
    end
  end
endmodule : status_diag_if
