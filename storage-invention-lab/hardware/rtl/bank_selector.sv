`timescale 1ns/1ps
// =============================================================================
// bank_selector.sv — Bank Selection & Conflict Arbitration Controller
// =============================================================================
module bank_selector import m3d_pkg::*; (
  input  logic [NUM_BANKS-1:0] req_valid,
  output logic [NUM_BANKS-1:0] bank_grant,
  output logic [BANK_W-1:0]    active_bank,
  output logic                 grant_valid,
  output logic                 conflict_detected
);
  always_comb begin
    bank_grant        = '0;
    active_bank       = '0;
    grant_valid       = 1'b0;
    conflict_detected = ($countones(req_valid) > 1);
    for (int i = 0; i < NUM_BANKS; i++) begin
      if (req_valid[i] && !grant_valid) begin
        bank_grant[i] = 1'b1;
        active_bank   = BANK_W'(i);
        grant_valid   = 1'b1;
      end
    end
  end
endmodule : bank_selector
