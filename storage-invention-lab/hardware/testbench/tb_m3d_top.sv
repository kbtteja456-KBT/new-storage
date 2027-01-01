// =============================================================================
// tb_m3d_top.sv — Comprehensive SystemVerilog Testbench for D_SHARED_PERIPH_M3D
// NOTE: Requires Verilator or Icarus Verilog (not installed locally in Phase 4).
// =============================================================================
`timescale 1ns/1ps
module tb_m3d_top;
  import m3d_pkg::*;

  logic        clk = 0, rst_n = 0;
  m3d_req_t    req;
  logic [7:0]  temp_c = 8'd55;
  m3d_resp_t   resp;
  logic        wear_warn, spare_exhausted;
  logic [31:0] diag_reads, diag_writes, diag_sbe, diag_dbe, diag_remaps;

  always #5 clk = ~clk;

  m3d_memory_controller dut (
    .clk(clk), .rst_n(rst_n), .req(req), .temp_c(temp_c), .resp(resp),
    .wear_warn(wear_warn), .spare_exhausted(spare_exhausted),
    .diag_reads(diag_reads), .diag_writes(diag_writes),
    .diag_sbe(diag_sbe), .diag_dbe(diag_dbe), .diag_remaps(diag_remaps)
  );

  initial begin
    req = '0;
    #20 rst_n = 1;

    // 1. Basic Write
    @(posedge clk);
    req = '{valid:1, cmd:CMD_WRITE, bank:0, deck:3, pillar:5, row:2, col:7, wdata:64'hDEAD_BEEF_CAFE_BABE};
    @(posedge clk); req.valid = 0;
    repeat (6) @(posedge clk);

    // 2. Basic Read
    @(posedge clk);
    req = '{valid:1, cmd:CMD_READ, bank:0, deck:3, pillar:5, row:2, col:7, wdata:'0};
    @(posedge clk); req.valid = 0;
    repeat (6) @(posedge clk);

    // 3. Remap Deck 3 -> Spare Deck
    @(posedge clk);
    req = '{valid:1, cmd:CMD_REMAP, bank:0, deck:3, pillar:0, row:0, col:0, wdata:'0};
    @(posedge clk); req.valid = 0;
    repeat (4) @(posedge clk);

    // 4. Thermal Throttle Trigger
    temp_c = 8'd88;
    repeat (4) @(posedge clk);
    temp_c = 8'd60;
    repeat (4) @(posedge clk);

    // 5. Invalid Deck Request
    @(posedge clk);
    req = '{valid:1, cmd:CMD_READ, bank:0, deck:7'd100, pillar:0, row:0, col:0, wdata:'0};
    @(posedge clk); req.valid = 0;
    repeat (4) @(posedge clk);

    $display("tb_m3d_top complete: writes=%0d reads=%0d remaps=%0d sbe=%0d dbe=%0d",
             diag_writes, diag_reads, diag_remaps, diag_sbe, diag_dbe);
    $finish;
  end
endmodule : tb_m3d_top
