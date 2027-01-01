`timescale 1ns/1ps
// =============================================================================
// tb_remap_data_preservation.sv — Tests whether existing data survives CMD_REMAP
// Explicitly exposes the LUT-only remap defect (no automatic physical migration).
// =============================================================================
module tb_remap_data_preservation;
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

  task automatic do_write(input int b, input int d, input int p, input int r, input int c, input logic [63:0] data);
    @(posedge clk);
    req.valid = 1'b1; req.cmd = CMD_WRITE;
    req.bank = BANK_W'(b); req.deck = DECK_W'(d); req.pillar = PILLAR_W'(p);
    req.row = ROW_W'(r); req.col = COL_W'(c); req.wdata = data;
    @(posedge clk); req.valid = 1'b0;
    repeat (6) @(posedge clk);
  endtask

  task automatic do_read(input int b, input int d, input int p, input int r, input int c, output logic [63:0] data_out, output logic rm_out);
    logic seen;
    seen = 1'b0; data_out = '0; rm_out = 1'b0;
    @(posedge clk);
    req.valid = 1'b1; req.cmd = CMD_READ;
    req.bank = BANK_W'(b); req.deck = DECK_W'(d); req.pillar = PILLAR_W'(p);
    req.row = ROW_W'(r); req.col = COL_W'(c); req.wdata = '0;
    @(posedge clk); req.valid = 1'b0;
    repeat (8) begin
      @(posedge clk);
      if (resp.valid && !seen) begin
        seen = 1'b1; data_out = resp.rdata; rm_out = resp.remapped;
      end
    end
  endtask

  task automatic do_remap(input int d);
    @(posedge clk);
    req.valid = 1'b1; req.cmd = CMD_REMAP; req.deck = DECK_W'(d);
    @(posedge clk); req.valid = 1'b0;
    repeat (3) @(posedge clk);
  endtask

  logic [63:0] rd_before, rd_after;
  logic        rm_before, rm_after;

  initial begin
    req = '0;
    #20 rst_n = 1;
    repeat (2) @(posedge clk);

    // A. Write payload to logical deck 4
    do_write(0, 4, 3, 2, 1, 64'hCAFE_BABE_1234_5678);
    // B. Read back successfully before remap
    do_read(0, 4, 3, 2, 1, rd_before, rm_before);
    $display("PRE_REMAP:  data=%h remapped=%b (expect CAFEBABE12345678, remapped=0)", rd_before, rm_before);

    // C. Remap logical deck 4 -> spare physical deck 64
    do_remap(4);

    // D. Read the EXACT SAME logical address again
    do_read(0, 4, 3, 2, 1, rd_after, rm_after);
    $display("POST_REMAP: data=%h remapped=%b (data_preserved=%b)", rd_after, rm_after, (rd_after === rd_before));

    if (rd_after === rd_before)
      $display("REMAP_PRESERVATION_RESULT: DATA_PRESERVED");
    else
      $display("REMAP_PRESERVATION_RESULT: DEFECT_CONFIRMED_DATA_LOST_ON_LUT_ONLY_REMAP");

    $finish;
  end
endmodule
