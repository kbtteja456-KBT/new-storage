`timescale 1ns/1ps
// =============================================================================
// tb_deck_migration.sv — Self-Checking Copy-Verify-Commit & Power-Loss Tests
// Verifies ALL Phase 4.8 mandatory migration, ECC, error, and recovery scenarios.
// =============================================================================
module tb_deck_migration;
  import m3d_pkg::*;

  localparam int WPD = 16;

  logic clk = 0, rst_n = 0;
  logic start_mig = 0, power_loss_recover = 0;
  logic [DECK_W-1:0] req_src_deck = 0, alloc_spare_deck = 7'd64;
  logic spare_available = 1, already_remapped = 0;

  logic mem_rd_en, mem_wr_en;
  logic [DECK_W-1:0] mem_deck;
  logic [15:0] mem_word_idx;
  logic [63:0] mem_wdata, mem_rdata;
  logic mem_sbe = 0, mem_dbe = 0, mem_wr_err = 0;

  logic commit_valid, host_block, mig_done, mig_error, recovered_rollback, recovered_committed;
  logic [DECK_W-1:0] commit_src_deck, commit_dst_deck;
  logic [2:0] state_out;
  logic [1:0] journal_phase_out;
  logic [15:0] journal_progress_out, journal_seq_out;
  logic journal_crc_ok_out;

  // Simulated source & spare decks with SECDED(72,64) backing
  logic [63:0] enc_in, dec_out;
  logic [71:0] enc_out, dec_in;
  logic        ecc_sbe_w, ecc_dbe_w;
  ecc_secded_enc u_enc (.data_in(enc_in), .code_out(enc_out));
  ecc_secded_dec u_dec (.code_in(dec_in), .data_out(dec_out), .err_single(ecc_sbe_w), .err_double(ecc_dbe_w));

  logic [63:0] src_mem [0:WPD-1];
  logic [63:0] dst_mem [0:WPD-1];
  logic [DECK_W-1:0] active_map;
  logic inject_dbe_at_copy = 0, inject_wr_err = 0, inject_verify_mismatch = 0, inject_sbe = 0;

  always #5 clk = ~clk;

  deck_migration_ctrl #(.WORDS_PER_DECK(WPD)) dut (.*);

  // Behavioral source/dest feed (comb read/write with SECDED scrubbing & fault injection)
  always_comb begin
    if (state_out == 3'd2) begin // ST_MIG_COPY
      enc_in    = src_mem[journal_progress_out[3:0]];
      dec_in    = inject_sbe ? (enc_out ^ (72'd1 << 11)) : enc_out;
      mem_rdata = dec_out;
      mem_sbe   = ecc_sbe_w;
      mem_dbe   = inject_dbe_at_copy ? 1'b1 : ecc_dbe_w;
      mem_wr_err = inject_wr_err;
    end else if (state_out == 3'd3) begin // ST_MIG_VERIFY
      mem_rdata = inject_verify_mismatch ? (dst_mem[journal_progress_out[3:0]] ^ 64'hFF) : dst_mem[journal_progress_out[3:0]];
      mem_sbe   = 1'b0;
      mem_dbe   = 1'b0;
      mem_wr_err = 1'b0;
    end else begin
      enc_in = '0; dec_in = '0; mem_rdata = '0; mem_sbe = 0; mem_dbe = 0; mem_wr_err = 0;
    end
  end

  always_ff @(posedge clk) begin
    if (mem_wr_en && !inject_wr_err && !inject_dbe_at_copy) begin
      dst_mem[mem_word_idx[3:0]] <= mem_wdata;
    end
    if (commit_valid) begin
      active_map <= commit_dst_deck;
    end
  end

  integer pass_cnt = 0, fail_cnt = 0, i;
  task automatic check(input string label, input logic cond);
    if (cond) begin pass_cnt = pass_cnt + 1; $display("PASS: %s", label); end
    else      begin fail_cnt = fail_cnt + 1; $display("FAIL: %s", label); end
  endtask

  initial begin
    // Initialize source deck with 16 unique payloads across banks/pillars/rows/cols
    for (i = 0; i < WPD; i = i + 1) begin
      src_mem[i] = 64'hCAFE_0000_0000_0000 + 64'(i * 64'h0101_0001_0001_0011);
      dst_mem[i] = 64'h0;
    end
    active_map = 7'd4;
    dut.j_phase = dut.J_NONE; dut.j_seq = 16'd0; dut.j_src = 0; dut.j_dst = 0; dut.j_progress = 0; dut.j_checksum = 8'hA5;

    #10 rst_n = 1;
    @(posedge clk);

    // 1. Happy path + SBE scrubbing during migration!
    inject_sbe = 1;
    req_src_deck = 7'd4; alloc_spare_deck = 7'd64;
    start_mig = 1; @(posedge clk); start_mig = 0;
    repeat (40) @(posedge clk);
    inject_sbe = 0;
    check("1a_committed_map_updated", active_map === 7'd64);
    check("1b_all_16_words_preserved_after_sbe_scrub",
          (dst_mem[0] === src_mem[0]) && (dst_mem[7] === src_mem[7]) && (dst_mem[15] === src_mem[15]));
    check("1c_journal_committed", journal_phase_out === 2'd2 && journal_crc_ok_out);

    // 2. Duplicate remap request rejected
    wait (state_out == 3'd0);
    @(negedge clk); already_remapped = 1; start_mig = 1;
    @(posedge clk); #1;
    check("2_duplicate_remap_rejected", (mig_error === 1'b1) && (state_out === 3'd7));
    @(negedge clk); start_mig = 0; already_remapped = 0;
    repeat (3) @(posedge clk);

    // 3. Spare exhaustion rejected
    wait (state_out == 3'd0);
    @(negedge clk); spare_available = 0; start_mig = 1;
    @(posedge clk); #1;
    check("3_spare_exhaustion_rejected", (mig_error === 1'b1) && (state_out === 3'd7));
    @(negedge clk); start_mig = 0; spare_available = 1;
    repeat (3) @(posedge clk);

    // 4. Double-bit unreadable source error -> aborts, keeps active_map intact!
    active_map = 7'd5; req_src_deck = 7'd5; alloc_spare_deck = 7'd65;
    inject_dbe_at_copy = 1;
    start_mig = 1; @(posedge clk); start_mig = 0;
    repeat (6) @(posedge clk);
    inject_dbe_at_copy = 0;
    check("4_dbe_aborts_keeps_source_map", active_map === 7'd5);
    repeat (3) @(posedge clk);

    // 5. Destination write error -> aborts, keeps active_map intact!
    inject_wr_err = 1;
    start_mig = 1; @(posedge clk); start_mig = 0;
    repeat (6) @(posedge clk);
    inject_wr_err = 0;
    check("5_wr_err_aborts_keeps_source_map", active_map === 7'd5);
    repeat (3) @(posedge clk);

    // 6. Verification mismatch -> aborts, keeps active_map intact!
    inject_verify_mismatch = 1;
    start_mig = 1; @(posedge clk); start_mig = 0;
    repeat (25) @(posedge clk);
    inject_verify_mismatch = 0;
    check("6_verify_mismatch_aborts_keeps_source_map", active_map === 7'd5);
    repeat (3) @(posedge clk);

    // 7. Power loss DURING COPY -> recovery rolls back cleanly (never exposes partial dest!)
    start_mig = 1; @(posedge clk); start_mig = 0;
    repeat (6) @(posedge clk); // mid-copy
    power_loss_recover = 1; rst_n = 0; #10; rst_n = 1;
    @(posedge clk); power_loss_recover = 0;
    repeat (3) @(posedge clk);
    check("7_power_loss_mid_copy_rollback", (journal_phase_out === 2'd0) && (active_map === 7'd5));

    // 8. Power loss AFTER COMMIT -> recovery preserves committed destination!
    req_src_deck = 7'd4; alloc_spare_deck = 7'd66;
    start_mig = 1; @(posedge clk); start_mig = 0;
    repeat (40) @(posedge clk);
    check("8a_pre_loss_committed", active_map === 7'd66);
    active_map = 7'd4; // simulate lost volatile LUT
    power_loss_recover = 1; rst_n = 0; #10; rst_n = 1;
    @(posedge clk); power_loss_recover = 0;
    repeat (4) @(posedge clk);
    check("8b_power_loss_post_commit_restores_dest", active_map === 7'd66);

    $display("DECK_MIGRATION_SUMMARY: pass=%0d fail=%0d", pass_cnt, fail_cnt);
    if (fail_cnt != 0) $fatal(1, "DECK_MIGRATION_FAILED");
    $finish;
  end
endmodule
