`timescale 1ns/1ps
// =============================================================================
// deck_migration_ctrl.sv — Copy-Verify-Commit Safe Deck Migration Controller
// Implements a two-phase persistent migration journal with power-loss recovery.
// NOTE: Digital RTL model ONLY — does NOT claim physical power-loss safety.
// =============================================================================
module deck_migration_ctrl import m3d_pkg::*; #(
  parameter int WORDS_PER_DECK = 16  // Configurable bounded deck size for fast RTL sim
) (
  input  logic              clk,
  input  logic              rst_n,
  input  logic              start_mig,
  input  logic [DECK_W-1:0] req_src_deck,
  input  logic              power_loss_recover, // Asserted on boot to check journal

  // Spare allocation interface
  input  logic              spare_available,
  input  logic [DECK_W-1:0] alloc_spare_deck,
  input  logic              already_remapped,

  // Source / destination array interface (driven through SECDED codec)
  output logic              mem_rd_en,
  output logic              mem_wr_en,
  output logic [DECK_W-1:0] mem_deck,
  output logic [15:0]       mem_word_idx,
  output logic [63:0]       mem_wdata,
  input  logic [63:0]       mem_rdata,
  input  logic              mem_sbe,
  input  logic              mem_dbe,
  input  logic              mem_wr_err,

  // Commit output (updates remap LUT atomically ONLY in ST_MIG_COMMIT)
  output logic              commit_valid,
  output logic [DECK_W-1:0] commit_src_deck,
  output logic [DECK_W-1:0] commit_dst_deck,

  // Status & isolation
  output logic              host_block,
  output logic              mig_done,
  output logic              mig_error,
  output logic              recovered_rollback,
  output logic              recovered_committed,
  output logic [2:0]        state_out,
  output logic [1:0]        journal_phase_out,
  output logic [15:0]       journal_progress_out,
  output logic [15:0]       journal_seq_out,
  output logic              journal_crc_ok_out
);
  typedef enum logic [2:0] {
    ST_MIG_IDLE     = 3'd0,
    ST_MIG_INIT     = 3'd1,
    ST_MIG_COPY     = 3'd2,
    ST_MIG_VERIFY   = 3'd3,
    ST_MIG_COMMIT   = 3'd4,
    ST_MIG_RECOVERY = 3'd5,
    ST_MIG_DONE     = 3'd6,
    ST_MIG_ERROR    = 3'd7
  } mig_state_e;

  typedef enum logic [1:0] {
    J_NONE        = 2'd0,
    J_IN_PROGRESS = 2'd1,
    J_COMMITTED   = 2'd2
  } journal_phase_e;

  mig_state_e     state;
  // Two-phase persistent journal (modeled as separate NV-retained registers across soft rst_n)
  journal_phase_e j_phase;
  logic [DECK_W-1:0] j_src, j_dst;
  logic [15:0]       j_progress, j_seq;
  logic [7:0]        j_checksum;

  // Scratchpad holding decoded source payloads for verify comparison
  logic [63:0] copy_buf [0:WORDS_PER_DECK-1];

  function automatic logic [7:0] calc_j_chk(
    input logic [1:0] ph, input logic [DECK_W-1:0] s, input logic [DECK_W-1:0] d,
    input logic [15:0] prog, input logic [15:0] seq
  );
    return {6'd0, ph} ^ {1'b0, s} ^ {1'b0, d} ^ prog[7:0] ^ prog[15:8] ^ seq[7:0] ^ seq[15:8] ^ 8'hA5;
  endfunction

  assign state_out            = state;
  assign journal_phase_out    = j_phase;
  assign journal_progress_out = j_progress;
  assign journal_seq_out      = j_seq;
  assign journal_crc_ok_out   = (j_checksum == calc_j_chk(j_phase, j_src, j_dst, j_progress, j_seq));

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      // Soft reset preserves journal registers to model NV metadata surviving power loss;
      // boot asserts power_loss_recover to enter ST_MIG_RECOVERY.
      if (power_loss_recover)
        state <= ST_MIG_RECOVERY;
      else
        state <= ST_MIG_IDLE;
      mem_rd_en           <= 1'b0;
      mem_wr_en           <= 1'b0;
      commit_valid        <= 1'b0;
      mig_done            <= 1'b0;
      mig_error           <= 1'b0;
      recovered_rollback  <= 1'b0;
      recovered_committed <= 1'b0;
    end else begin
      mem_rd_en           <= 1'b0;
      mem_wr_en           <= 1'b0;
      commit_valid        <= 1'b0;
      mig_done            <= 1'b0;
      mig_error           <= 1'b0;
      recovered_rollback  <= 1'b0;
      recovered_committed <= 1'b0;

      case (state)
        ST_MIG_IDLE: begin
          if (power_loss_recover) begin
            state <= ST_MIG_RECOVERY;
          end else if (start_mig) begin
            // Prevent duplicate spare allocation or migration when exhausted
            if (already_remapped || !spare_available) begin
              mig_error <= 1'b1;
              state     <= ST_MIG_ERROR;
            end else begin
              j_src      <= req_src_deck;
              j_dst      <= alloc_spare_deck;
              j_progress <= 16'd0;
              j_seq      <= j_seq + 16'd1;
              j_phase    <= J_IN_PROGRESS;
              j_checksum <= calc_j_chk(J_IN_PROGRESS, req_src_deck, alloc_spare_deck, 16'd0, j_seq + 16'd1);
              state      <= ST_MIG_INIT;
            end
          end
        end

        ST_MIG_INIT: begin
          // Allocate confirmed in journal; active mapping NOT yet changed
          j_progress <= 16'd0;
          j_checksum <= calc_j_chk(J_IN_PROGRESS, j_src, j_dst, 16'd0, j_seq);
          state      <= ST_MIG_COPY;
        end

        ST_MIG_COPY: begin
          if (j_progress < WORDS_PER_DECK[15:0]) begin
            // Read source word (SECDED decoded externally; SBE scrubbed automatically!)
            mem_rd_en    <= 1'b1;
            mem_deck     <= j_src;
            mem_word_idx <= j_progress;
            if (mem_dbe) begin
              // Unreadable source deck: DO NOT commit blank spare!
              j_phase    <= J_NONE;
              j_checksum <= calc_j_chk(J_NONE, j_src, j_dst, j_progress, j_seq);
              mig_error  <= 1'b1;
              state      <= ST_MIG_ERROR;
            end else if (mem_wr_err) begin
              // Destination write failure: abort safely
              j_phase    <= J_NONE;
              j_checksum <= calc_j_chk(J_NONE, j_src, j_dst, j_progress, j_seq);
              mig_error  <= 1'b1;
              state      <= ST_MIG_ERROR;
            end else begin
              copy_buf[j_progress[3:0]] <= mem_rdata;
              mem_wr_en                 <= 1'b1;
              mem_deck                  <= j_dst;
              mem_wdata                 <= mem_rdata; // Re-encoded externally via SECDED enc
              j_progress                <= j_progress + 16'd1;
              j_checksum                <= calc_j_chk(J_IN_PROGRESS, j_src, j_dst, j_progress + 16'd1, j_seq);
            end
          end else begin
            j_progress <= 16'd0;
            j_checksum <= calc_j_chk(J_IN_PROGRESS, j_src, j_dst, 16'd0, j_seq);
            state      <= ST_MIG_VERIFY;
          end
        end

        ST_MIG_VERIFY: begin
          if (j_progress < WORDS_PER_DECK[15:0]) begin
            mem_rd_en    <= 1'b1;
            mem_deck     <= j_dst;
            mem_word_idx <= j_progress;
            if (mem_dbe || (mem_rdata !== copy_buf[j_progress[3:0]])) begin
              // Verification mismatch or read error: abort safely, preserve source!
              j_phase    <= J_NONE;
              j_checksum <= calc_j_chk(J_NONE, j_src, j_dst, j_progress, j_seq);
              mig_error  <= 1'b1;
              state      <= ST_MIG_ERROR;
            end else begin
              j_progress <= j_progress + 16'd1;
              j_checksum <= calc_j_chk(J_IN_PROGRESS, j_src, j_dst, j_progress + 16'd1, j_seq);
            end
          end else begin
            state <= ST_MIG_COMMIT;
          end
        end

        ST_MIG_COMMIT: begin
          // Atomic mapping commit + journal phase update
          commit_valid    <= 1'b1;
          commit_src_deck <= j_src;
          commit_dst_deck <= j_dst;
          j_phase         <= J_COMMITTED;
          j_checksum      <= calc_j_chk(J_COMMITTED, j_src, j_dst, WORDS_PER_DECK[15:0], j_seq);
          mig_done        <= 1'b1;
          state           <= ST_MIG_DONE;
        end

        ST_MIG_RECOVERY: begin
          if (j_phase == J_COMMITTED && journal_crc_ok_out) begin
            // Migration had already atomically committed: keep committed destination!
            recovered_committed <= 1'b1;
            commit_valid        <= 1'b1;
            commit_src_deck     <= j_src;
            commit_dst_deck     <= j_dst;
            state               <= ST_MIG_DONE;
          end else begin
            // Interrupted before commit (or corrupt journal): rollback cleanly to source!
            j_phase            <= J_NONE;
            j_progress         <= 16'd0;
            j_checksum         <= calc_j_chk(J_NONE, j_src, j_dst, 16'd0, j_seq);
            recovered_rollback <= 1'b1;
            state              <= ST_MIG_IDLE;
          end
        end

        ST_MIG_DONE:  state <= ST_MIG_IDLE;
        ST_MIG_ERROR: state <= ST_MIG_IDLE;
        default:      state <= ST_MIG_IDLE;
      endcase
    end
  end

  // Host requests are blocked while any migration/recovery state is active
  assign host_block = (state != ST_MIG_IDLE) && (state != ST_MIG_DONE) && (state != ST_MIG_ERROR);
endmodule : deck_migration_ctrl
