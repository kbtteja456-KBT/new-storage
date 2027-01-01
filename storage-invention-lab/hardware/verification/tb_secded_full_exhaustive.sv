`timescale 1ns/1ps
module tb_secded_full_exhaustive;
  logic [63:0] enc_in, dec_out;
  logic [71:0] enc_code, dec_in;
  logic        sbe, dbe;

  integer i, j;
  integer clean_pass, clean_fail;
  integer sbe_pass, sbe_fail;
  integer dbe_pass, dbe_fail, dbe_total;

  logic [63:0] test_vecs [0:4];
  logic [71:0] golden_exp [0:4];

  ecc_secded_enc u_enc (.data_in(enc_in), .code_out(enc_code));
  ecc_secded_dec u_dec (.code_in(dec_in), .data_out(dec_out), .err_single(sbe), .err_double(dbe));

  initial begin
    $dumpfile("hardware/verification/waveforms/secded_full_2556.vcd");
    $dumpvars(0, tb_secded_full_exhaustive);

    clean_pass = 0; clean_fail = 0;
    sbe_pass   = 0; sbe_fail   = 0;
    dbe_pass   = 0; dbe_fail   = 0; dbe_total = 0;

    test_vecs[0] = 64'h0000_0000_0000_0000; golden_exp[0] = 72'h00_0000_0000_0000_0000;
    test_vecs[1] = 64'hFFFF_FFFF_FFFF_FFFF; golden_exp[1] = 72'h0C_FFFF_FFFF_FFFF_FFFF;
    test_vecs[2] = 64'hDEAD_BEEF_CAFE_BABE; golden_exp[2] = 72'h33_DEAD_BEEF_CAFE_BABE;
    test_vecs[3] = 64'h1234_5678_9ABC_DEF0; golden_exp[3] = 72'h35_1234_5678_9ABC_DEF0;
    test_vecs[4] = 64'hA5A5_5A5A_0123_4567; golden_exp[4] = 72'h50_A5A5_5A5A_0123_4567;

    // 1. Golden vectors
    for (i = 0; i < 5; i = i + 1) begin
      enc_in = test_vecs[i]; #1;
      dec_in = enc_code;     #1;
      if (enc_code === golden_exp[i] && dec_out === test_vecs[i] && !sbe && !dbe)
        clean_pass = clean_pass + 1;
      else begin
        clean_fail = clean_fail + 1;
        $display("FAIL_GOLDEN[%0d]", i);
      end
    end

    // 2. Walking-one (64) and walking-zero (64) clean checks
    for (i = 0; i < 64; i = i + 1) begin
      enc_in = (64'd1 << i); #1; dec_in = enc_code; #1;
      if (dec_out === enc_in && !sbe && !dbe) clean_pass = clean_pass + 1;
      else clean_fail = clean_fail + 1;

      enc_in = ~(64'd1 << i); #1; dec_in = enc_code; #1;
      if (dec_out === enc_in && !sbe && !dbe) clean_pass = clean_pass + 1;
      else clean_fail = clean_fail + 1;
    end

    // 3. ALL 72 single-bit errors (64 data + 7 check + 1 overall parity)
    enc_in = 64'hDEAD_BEEF_CAFE_BABE; #1;
    for (i = 0; i < 72; i = i + 1) begin
      dec_in = enc_code ^ (72'd1 << i); #1;
      if (sbe === 1'b1 && dbe === 1'b0 && dec_out === enc_in) sbe_pass = sbe_pass + 1;
      else begin
        sbe_fail = sbe_fail + 1;
        $display("FAIL_SBE[%0d]", i);
      end
    end

    // 4. ALL C(72,2) = 2,556 double-bit error pairs
    enc_in = 64'h1234_5678_9ABC_DEF0; #1;
    for (i = 0; i < 72; i = i + 1) begin
      for (j = i + 1; j < 72; j = j + 1) begin
        dec_in = enc_code ^ (72'd1 << i) ^ (72'd1 << j); #1;
        dbe_total = dbe_total + 1;
        if (dbe === 1'b1 && sbe === 1'b0) dbe_pass = dbe_pass + 1;
        else begin
          dbe_fail = dbe_fail + 1;
          $display("FAIL_DBE[%0d,%0d]", i, j);
        end
      end
    end

    $display("SECDED_FULL_SUMMARY: clean=%0d/%0d sbe=%0d/72 dbe=%0d/%0d fail=%0d",
             clean_pass, clean_pass + clean_fail, sbe_pass, dbe_pass, dbe_total,
             clean_fail + sbe_fail + dbe_fail);
    if ((clean_fail + sbe_fail + dbe_fail) != 0) $fatal(1, "SECDED_FULL_FAILED");
    $finish;
  end
endmodule
