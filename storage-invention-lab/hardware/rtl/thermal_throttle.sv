`timescale 1ns/1ps
// =============================================================================
// thermal_throttle.sv — On-Die Thermal Throttling Controller
// =============================================================================
module thermal_throttle #(
  parameter logic [7:0] TEMP_THROTTLE_C = 8'd75,
  parameter logic [7:0] TEMP_RESUME_C   = 8'd68,
  parameter logic [7:0] TEMP_CRIT_C     = 8'd85
) (
  input  logic       clk,
  input  logic       rst_n,
  input  logic [7:0] temp_c,
  output logic       throttle_active,
  output logic       thermal_shutdown
);
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      throttle_active  <= 1'b0;
      thermal_shutdown <= 1'b0;
    end else begin
      if (temp_c >= TEMP_CRIT_C) begin
        thermal_shutdown <= 1'b1;
        throttle_active  <= 1'b1;
      end else if (temp_c >= TEMP_THROTTLE_C) begin
        throttle_active  <= 1'b1;
        thermal_shutdown <= 1'b0;
      end else if (temp_c <= TEMP_RESUME_C) begin
        throttle_active  <= 1'b0;
        thermal_shutdown <= 1'b0;
      end
    end
  end
endmodule : thermal_throttle
