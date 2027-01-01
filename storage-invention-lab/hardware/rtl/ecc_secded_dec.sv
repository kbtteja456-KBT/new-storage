`timescale 1ns/1ps
// =============================================================================
// ecc_secded_dec.sv — Exact Bijective SECDED Hamming(72,64) Decoder & Corrector
// Full 64-bit column-syndrome correction gates matching Python RTL-twin _H_COLS.
// =============================================================================
module ecc_secded_dec (
  input  logic [71:0] code_in,
  output logic [63:0] data_out,
  output logic        err_single,
  output logic        err_double
);
  logic [63:0] d_in, corr_mask;
  logic [6:0]  p_in, p_calc, syn;
  logic        overall_err;

  always_comb begin
    d_in = code_in[63:0];
    p_in = code_in[70:64];

    p_calc[0] = ^(d_in & 64'h4B2DDEF844B12CB7);
    p_calc[1] = ^(d_in & 64'h9556EF788952555B);
    p_calc[2] = ^(d_in & 64'h269B77B912649A6D);
    p_calc[3] = ^(d_in & 64'h38E3BBDA2388E38E);
    p_calc[4] = ^(d_in & 64'hC0FC3DEC3C0F03F0);
    p_calc[5] = ^(d_in & 64'h00FFC1F7C00FFC00);
    p_calc[6] = ^(d_in & 64'h00FFFE07FFF00000);
    syn         = p_in ^ p_calc;
    overall_err = ^code_in; // 1 = odd number of flips (SBE), 0 = even (clean or DBE)

    err_single = (overall_err == 1'b1);
    err_double = (overall_err == 1'b0) && (syn != 7'd0);

    corr_mask = 64'd0;
    if (err_single && (syn != 7'd0)) begin
      if (syn == 7'h07) corr_mask[0] = 1'b1;
      if (syn == 7'h0B) corr_mask[1] = 1'b1;
      if (syn == 7'h0D) corr_mask[2] = 1'b1;
      if (syn == 7'h0E) corr_mask[3] = 1'b1;
      if (syn == 7'h13) corr_mask[4] = 1'b1;
      if (syn == 7'h15) corr_mask[5] = 1'b1;
      if (syn == 7'h16) corr_mask[6] = 1'b1;
      if (syn == 7'h19) corr_mask[7] = 1'b1;
      if (syn == 7'h1A) corr_mask[8] = 1'b1;
      if (syn == 7'h1C) corr_mask[9] = 1'b1;
      if (syn == 7'h23) corr_mask[10] = 1'b1;
      if (syn == 7'h25) corr_mask[11] = 1'b1;
      if (syn == 7'h26) corr_mask[12] = 1'b1;
      if (syn == 7'h29) corr_mask[13] = 1'b1;
      if (syn == 7'h2A) corr_mask[14] = 1'b1;
      if (syn == 7'h2C) corr_mask[15] = 1'b1;
      if (syn == 7'h31) corr_mask[16] = 1'b1;
      if (syn == 7'h32) corr_mask[17] = 1'b1;
      if (syn == 7'h34) corr_mask[18] = 1'b1;
      if (syn == 7'h38) corr_mask[19] = 1'b1;
      if (syn == 7'h43) corr_mask[20] = 1'b1;
      if (syn == 7'h45) corr_mask[21] = 1'b1;
      if (syn == 7'h46) corr_mask[22] = 1'b1;
      if (syn == 7'h49) corr_mask[23] = 1'b1;
      if (syn == 7'h4A) corr_mask[24] = 1'b1;
      if (syn == 7'h4C) corr_mask[25] = 1'b1;
      if (syn == 7'h51) corr_mask[26] = 1'b1;
      if (syn == 7'h52) corr_mask[27] = 1'b1;
      if (syn == 7'h54) corr_mask[28] = 1'b1;
      if (syn == 7'h58) corr_mask[29] = 1'b1;
      if (syn == 7'h61) corr_mask[30] = 1'b1;
      if (syn == 7'h62) corr_mask[31] = 1'b1;
      if (syn == 7'h64) corr_mask[32] = 1'b1;
      if (syn == 7'h68) corr_mask[33] = 1'b1;
      if (syn == 7'h70) corr_mask[34] = 1'b1;
      if (syn == 7'h1F) corr_mask[35] = 1'b1;
      if (syn == 7'h2F) corr_mask[36] = 1'b1;
      if (syn == 7'h37) corr_mask[37] = 1'b1;
      if (syn == 7'h3B) corr_mask[38] = 1'b1;
      if (syn == 7'h3D) corr_mask[39] = 1'b1;
      if (syn == 7'h3E) corr_mask[40] = 1'b1;
      if (syn == 7'h4F) corr_mask[41] = 1'b1;
      if (syn == 7'h57) corr_mask[42] = 1'b1;
      if (syn == 7'h5B) corr_mask[43] = 1'b1;
      if (syn == 7'h5D) corr_mask[44] = 1'b1;
      if (syn == 7'h5E) corr_mask[45] = 1'b1;
      if (syn == 7'h67) corr_mask[46] = 1'b1;
      if (syn == 7'h6B) corr_mask[47] = 1'b1;
      if (syn == 7'h6D) corr_mask[48] = 1'b1;
      if (syn == 7'h6E) corr_mask[49] = 1'b1;
      if (syn == 7'h73) corr_mask[50] = 1'b1;
      if (syn == 7'h75) corr_mask[51] = 1'b1;
      if (syn == 7'h76) corr_mask[52] = 1'b1;
      if (syn == 7'h79) corr_mask[53] = 1'b1;
      if (syn == 7'h7A) corr_mask[54] = 1'b1;
      if (syn == 7'h7C) corr_mask[55] = 1'b1;
      if (syn == 7'h03) corr_mask[56] = 1'b1;
      if (syn == 7'h05) corr_mask[57] = 1'b1;
      if (syn == 7'h06) corr_mask[58] = 1'b1;
      if (syn == 7'h09) corr_mask[59] = 1'b1;
      if (syn == 7'h0A) corr_mask[60] = 1'b1;
      if (syn == 7'h0C) corr_mask[61] = 1'b1;
      if (syn == 7'h11) corr_mask[62] = 1'b1;
      if (syn == 7'h12) corr_mask[63] = 1'b1;
    end

    // Flip only on single-bit error; never mis-correct a detected double-bit error.
    data_out = d_in ^ corr_mask;
  end
endmodule : ecc_secded_dec
