`timescale 1ns/1ps
module tb_submodules_native;
  logic        clk = 0, rst_n = 0;
  logic [63:0] enc_in, dec_out;
  logic [71:0] enc_code, dec_in;
  logic        sbe, dbe;
  logic [7:0]  temp_c = 8'd55;
  logic        thr_act, thr_sd;
  logic        inc_r = 0, inc_w = 0, inc_s = 0, inc_d = 0, inc_rm = 0, inc_th = 0;
  logic [31:0] t_r, t_w, t_s, t_d, t_rm, t_th;

  always #5 clk = ~clk;

  ecc_secded_enc u_enc (.data_in(enc_in), .code_out(enc_code));
  ecc_secded_dec u_dec (.code_in(dec_in), .data_out(dec_out), .err_single(sbe), .err_double(dbe));
  thermal_throttle u_thr (.clk(clk), .rst_n(rst_n), .temp_c(temp_c), .throttle_active(thr_act), .thermal_shutdown(thr_sd));
  status_diag_if u_diag (.clk(clk), .rst_n(rst_n), .inc_reads(inc_r), .inc_writes(inc_w), .inc_sbe(inc_s), .inc_dbe(inc_d), .inc_remaps(inc_rm), .inc_throttle_events(inc_th),
                         .total_reads(t_r), .total_writes(t_w), .total_sbe(t_s), .total_dbe(t_d), .total_remaps(t_rm), .total_throttle_events(t_th));

  initial begin
    $dumpfile("hardware/verification/waveforms/submodules_native.vcd");
    $dumpvars(0, tb_submodules_native);

    enc_in = 64'hDEAD_BEEF_CAFE_BABE;
    dec_in = 72'd0;
    #10 rst_n = 1;

    // 1. Clean encode->decode
    #10 dec_in = enc_code;
    #10 $display("ECC_CLEAN: sbe=%0d dbe=%0d match=%0d", sbe, dbe, (dec_out == enc_in));

    // 2. Single-bit flip
    #10 dec_in = enc_code ^ (72'd1 << 17);
    #10 $display("ECC_1FLIP: sbe=%0d dbe=%0d data_eq=%0d", sbe, dbe, (dec_out == enc_in));

    // 3. Double-bit flip
    #10 dec_in = enc_code ^ (72'd1 << 3) ^ (72'd1 << 41);
    #10 $display("ECC_2FLIP: sbe=%0d dbe=%0d", sbe, dbe);

    // 4. Thermal throttle hysteresis
    temp_c = 8'd76; #20 $display("THERM_76C: thr=%0d sd=%0d", thr_act, thr_sd);
    temp_c = 8'd88; #20 $display("THERM_88C: thr=%0d sd=%0d", thr_act, thr_sd);
    temp_c = 8'd65; #20 $display("THERM_65C: thr=%0d sd=%0d", thr_act, thr_sd);

    // 5. Status counters
    @(posedge clk); inc_r = 1; inc_w = 1; inc_s = 1;
    @(posedge clk); inc_r = 0; inc_w = 0; inc_s = 0;
    #10 $display("DIAG: r=%0d w=%0d sbe=%0d dbe=%0d", t_r, t_w, t_s, t_d);
    $finish;
  end
endmodule
