`timescale 1ns/1ps
// =============================================================================
// ecc_secded_enc.sv — Exact Bijective SECDED Hamming(72,64) Encoder
// Matches Python RTL-twin _H_COLS bit-for-bit.
// =============================================================================
module ecc_secded_enc (
  input  logic [63:0] data_in,
  output logic [71:0] code_out
);
  logic [6:0] p;
  logic       p_all;
  always_comb begin
    p[0] = ^(data_in & 64'h4B2DDEF844B12CB7);
    p[1] = ^(data_in & 64'h9556EF788952555B);
    p[2] = ^(data_in & 64'h269B77B912649A6D);
    p[3] = ^(data_in & 64'h38E3BBDA2388E38E);
    p[4] = ^(data_in & 64'hC0FC3DEC3C0F03F0);
    p[5] = ^(data_in & 64'h00FFC1F7C00FFC00);
    p[6] = ^(data_in & 64'h00FFFE07FFF00000);
    p_all = ^{p, data_in};
    code_out = {p_all, p, data_in};
  end
endmodule : ecc_secded_enc
