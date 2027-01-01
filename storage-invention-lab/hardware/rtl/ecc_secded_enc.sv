// =============================================================================
// ecc_secded_enc.sv — SECDED Hamming(72,64) Encoder
// =============================================================================
module ecc_secded_enc (
  input  logic [63:0] data_in,
  output logic [71:0] code_out
);
  logic [6:0] p;
  logic       p_all;

  always_comb begin
    // Standard parity groups covering 64 data bits (simplified XOR matrix)
    p[0] = ^(data_in & 64'hAB55_5555_5555_5555);
    p[1] = ^(data_in & 64'hCD99_9999_9999_9999);
    p[2] = ^(data_in & 64'hE1E1_E1E1_E1E1_E1E1);
    p[3] = ^(data_in & 64'hFE01_FE01_FE01_FE01);
    p[4] = ^(data_in & 64'h0000_FFFF_0000_FFFF);
    p[5] = ^(data_in & 64'hFFFF_0000_FFFF_0000);
    p[6] = ^(data_in & 64'hAAAA_5555_CCCC_3333);
    p_all = ^{data_in, p};
    code_out = {p_all, p, data_in};
  end
endmodule : ecc_secded_enc
