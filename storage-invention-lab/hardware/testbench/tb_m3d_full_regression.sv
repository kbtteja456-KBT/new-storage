`timescale 1ns/1ps
// =============================================================================
// tb_m3d_full_regression.sv — Self-Checking Top-Level Regression Testbench
// Tests ALL mandatory Phase 4.6 scenarios with explicit PASS/FAIL assertions.
// NOTE: Digital architecture verification ONLY — NOT physical silicon proof.
// =============================================================================
module tb_m3d_full_regression;
  import m3d_pkg::*;

  logic        clk = 0, rst_n = 0;
  m3d_req_t    req;
  logic [7:0]  temp_c = 8'd55;
  m3d_resp_t   resp;
  logic        wear_warn, spare_exhausted;
  logic [31:0] diag_reads, diag_writes, diag_sbe, diag_dbe, diag_remaps;

  // Standalone bank_selector instance to verify multi-bank arbitration
  logic [NUM_BANKS-1:0] bs_req, bs_grant;
  logic [BANK_W-1:0]    bs_active;
  logic                 bs_gvalid, bs_conflict;

  always #5 clk = ~clk;

  m3d_memory_controller dut (
    .clk(clk), .rst_n(rst_n), .req(req), .temp_c(temp_c), .resp(resp),
    .wear_warn(wear_warn), .spare_exhausted(spare_exhausted),
    .diag_reads(diag_reads), .diag_writes(diag_writes),
    .diag_sbe(diag_sbe), .diag_dbe(diag_dbe), .diag_remaps(diag_remaps)
  );

  bank_selector u_bs (
    .req_valid(bs_req), .bank_grant(bs_grant),
    .active_bank(bs_active), .grant_valid(bs_gvalid),
    .conflict_detected(bs_conflict)
  );

  integer pass_cnt = 0;
  integer fail_cnt = 0;

  task automatic check(input string name, input logic cond);
    if (cond) begin
      pass_cnt = pass_cnt + 1;
      $display("PASS: %s", name);
    end else begin
      fail_cnt = fail_cnt + 1;
      $display("FAIL: %s", name);
    end
  endtask

  task automatic do_write(input int b, input int d, input int p, input int r, input int c, input logic [63:0] data);
    @(posedge clk);
    req.valid  = 1'b1;
    req.cmd    = CMD_WRITE;
    req.bank   = BANK_W'(b);
    req.deck   = DECK_W'(d);
    req.pillar = PILLAR_W'(p);
    req.row    = ROW_W'(r);
    req.col    = COL_W'(c);
    req.wdata  = data;
    @(posedge clk);
    req.valid  = 1'b0;
    // Wait until controller returns to idle (ready)
    repeat (6) @(posedge clk);
  endtask

  task automatic do_read_check(
    input string label,
    input int b, input int d, input int p, input int r, input int c,
    input logic [63:0] exp_data,
    input logic exp_sbe, input logic exp_dbe, input logic exp_remapped
  );
    logic seen;
    logic [63:0] got_data;
    logic got_sbe, got_dbe, got_rm;
    seen = 1'b0; got_data = '0; got_sbe = 1'b0; got_dbe = 1'b0; got_rm = 1'b0;
    @(posedge clk);
    req.valid  = 1'b1;
    req.cmd    = CMD_READ;
    req.bank   = BANK_W'(b);
    req.deck   = DECK_W'(d);
    req.pillar = PILLAR_W'(p);
    req.row    = ROW_W'(r);
    req.col    = COL_W'(c);
    req.wdata  = '0;
    @(posedge clk);
    req.valid  = 1'b0;
    repeat (8) begin
      @(posedge clk);
      if (resp.valid && !seen) begin
        seen     = 1'b1;
        got_data = resp.rdata;
        got_sbe  = resp.err_single;
        got_dbe  = resp.err_double;
        got_rm   = resp.remapped;
      end
    end
    check(label,
          seen &&
          (got_sbe === exp_sbe) &&
          (got_dbe === exp_dbe) &&
          (got_rm  === exp_remapped) &&
          (exp_dbe || (got_data === exp_data)));
  endtask

  task automatic do_remap(input int d);
    @(posedge clk);
    req.valid = 1'b1; req.cmd = CMD_REMAP; req.deck = DECK_W'(d);
    @(posedge clk);
    req.valid = 1'b0;
    repeat (3) @(posedge clk);
  endtask

  logic [31:0] w_before;
  logic        saw_invalid;

  initial begin
    req = '0; bs_req = '0;
    #20 rst_n = 1;
    repeat (2) @(posedge clk);

    // 1. Basic write + read back exact payload
    do_write(0, 1, 2, 3, 4, 64'hDEAD_BEEF_CAFE_BABE);
    do_read_check("1_basic_rw_exact", 0, 1, 2, 3, 4, 64'hDEAD_BEEF_CAFE_BABE, 0, 0, 0);

    // 2. Different rows do NOT overwrite each other
    do_write(0, 1, 2, 5, 4, 64'h1111_2222_3333_4444);
    do_read_check("2a_row_3_preserved", 0, 1, 2, 3, 4, 64'hDEAD_BEEF_CAFE_BABE, 0, 0, 0);
    do_read_check("2b_row_5_exact",     0, 1, 2, 5, 4, 64'h1111_2222_3333_4444, 0, 0, 0);

    // 3. Different columns do NOT overwrite each other
    do_write(0, 1, 2, 3, 9, 64'hAAAA_BBBB_CCCC_DDDD);
    do_read_check("3a_col_4_preserved", 0, 1, 2, 3, 4, 64'hDEAD_BEEF_CAFE_BABE, 0, 0, 0);
    do_read_check("3b_col_9_exact",     0, 1, 2, 3, 9, 64'hAAAA_BBBB_CCCC_DDDD, 0, 0, 0);

    // 4. Independent banks
    do_write(2, 1, 2, 3, 4, 64'h2222_0000_0000_2222);
    do_read_check("4a_bank_0_intact", 0, 1, 2, 3, 4, 64'hDEAD_BEEF_CAFE_BABE, 0, 0, 0);
    do_read_check("4b_bank_2_exact",  2, 1, 2, 3, 4, 64'h2222_0000_0000_2222, 0, 0, 0);

    // 5. Independent decks
    do_write(0, 7, 2, 3, 4, 64'h7777_8888_9999_0000);
    do_read_check("5a_deck_1_intact", 0, 1, 2, 3, 4, 64'hDEAD_BEEF_CAFE_BABE, 0, 0, 0);
    do_read_check("5b_deck_7_exact",  0, 7, 2, 3, 4, 64'h7777_8888_9999_0000, 0, 0, 0);

    // 6. Spare-deck remap, repeated remap, R/W after remap, spare exhaustion
    do_remap(10);
    do_remap(10); // repeated remap should NOT consume a second spare
    check("6a_repeated_remap_no_dup_spare", (diag_remaps == 32'd2) && !spare_exhausted);
    do_write(0, 10, 1, 1, 1, 64'h0123_4567_89AB_CDEF);
    do_read_check("6b_rw_after_remap", 0, 10, 1, 1, 1, 64'h0123_4567_89AB_CDEF, 0, 0, 1);
    do_remap(11);
    do_remap(12);
    do_remap(13);
    check("6c_spare_exhausted_asserted", spare_exhausted === 1'b1);

    // 7. Invalid deck request (>= NUM_DECKS)
    saw_invalid = 1'b0;
    @(posedge clk);
    req.valid = 1'b1; req.cmd = CMD_READ; req.deck = 7'd100;
    @(posedge clk);
    req.valid = 1'b0;
    repeat (4) begin
      @(posedge clk);
      if (resp.valid && resp.err_invalid) saw_invalid = 1'b1;
    end
    check("7_invalid_deck_rejected", saw_invalid);

    // 8. Thermal throttling, shutdown write-inhibit, cooling recovery
    temp_c = 8'd76; repeat (3) @(posedge clk);
    check("8a_throttle_76C", resp.throttled === 1'b1);
    temp_c = 8'd88; repeat (3) @(posedge clk);
    w_before = diag_writes;
    do_write(1, 2, 0, 0, 0, 64'hBAD0_BAD0_BAD0_BAD0);
    check("8b_shutdown_blocks_write", diag_writes === w_before);
    temp_c = 8'd65; repeat (3) @(posedge clk);
    check("8c_cooling_resumes", resp.throttled === 1'b0);

    // 9. SECDED single-bit error injection via scalar force on dec_code_in (IEEE 1800-2023 & Icarus legal)
    do_write(3, 4, 0, 2, 2, 64'hFEED_FACE_1234_5678);
    force dut.dec_code_in = dut.sim_array[3][4][0][2][2] ^ (72'd1 << 23);
    do_read_check("9_secded_sbe_corrected_in_ctrl", 3, 4, 0, 2, 2, 64'hFEED_FACE_1234_5678, 1, 0, 0);
    release dut.dec_code_in;

    // 10. SECDED double-bit error injection via scalar force on dec_code_in
    do_write(3, 5, 0, 2, 2, 64'hCAFE_BABE_DEAD_BEEF);
    force dut.dec_code_in = dut.sim_array[3][5][0][2][2] ^ (72'd1 << 5) ^ (72'd1 << 50);
    do_read_check("10_secded_dbe_detected_in_ctrl", 3, 5, 0, 2, 2, 64'hCAFE_BABE_DEAD_BEEF, 0, 1, 0);
    release dut.dec_code_in;

    // 11. Reset behavior preserves non-volatile array contents
    rst_n = 0; repeat (3) @(posedge clk);
    rst_n = 1; repeat (2) @(posedge clk);
    check("11a_diag_cleared_on_reset", (diag_reads == 32'd0) && (diag_writes == 32'd0));
    do_read_check("11b_nv_data_survives_reset", 0, 7, 2, 3, 4, 64'h7777_8888_9999_0000, 0, 0, 0);

    // 12. Standalone bank_selector concurrent arbitration check
    bs_req = 4'b0110; #1;
    check("12a_bank_arb_conflict", bs_conflict && bs_gvalid && (bs_active == 2'd1) && (bs_grant == 4'b0010));
    bs_req = 4'b0100; #1;
    check("12b_bank_arb_single", !bs_conflict && bs_gvalid && (bs_active == 2'd2) && (bs_grant == 4'b0100));

    $display("FULL_REGRESSION_SUMMARY: pass=%0d fail=%0d", pass_cnt, fail_cnt);
    if (fail_cnt != 0) $fatal(1, "TOP_LEVEL_REGRESSION_FAILED");
    $finish;
  end
endmodule
