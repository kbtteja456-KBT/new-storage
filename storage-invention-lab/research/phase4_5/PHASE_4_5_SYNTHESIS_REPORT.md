# Phase 4.5 — Yosys Generic Synthesis Report

**Tool:** `Yosys 0.72+165` (generic RTLIL cell statistics — **NOT** target foundry standard cells and **NOT** fabricated silicon area!)

## 1. Top-Level `m3d_memory_controller` Synthesis Attempt
Log: [yosys_synth.log](../../hardware/verification/logs/yosys_synth.log)
- `read_verilog -sv` successfully parsed `m3d_pkg.sv`, `ecc_secded_enc.sv`, and `ecc_secded_dec.sv`.
- **Failed on `bank_selector.sv:4`:** `ERROR: syntax error, unexpected TOK_IMPORT, expecting '#' or '(' or ';'` (Yosys's native Verilog frontend does not support ANSI header `module name import pkg::*; (...)` syntax).
- `yosys -m slang`: Failed because `slang.so` plugin is not bundled in OSS CAD Suite `2027-01-01` ([yosys_slang_synth.log](../../hardware/verification/logs/yosys_slang_synth.log)).

## 2. Successfully Synthesized Standalone Submodules
Command: `read_verilog -sv ...; hierarchy -check; proc; opt; fsm; opt; stat`
Log: [yosys_submodules_synth.log](../../hardware/verification/logs/yosys_submodules_synth.log)

| Module | Wires (bits) | Ports (bits) | Generic Cells | Cell Breakdown |
| :--- | :---: | :---: | :---: | :--- |
| **`status_diag_if`** | 20 (392) | 14 (200) | **12** | `6 $add`, `6 $adffe` (six 32-bit counters) |
| **`thermal_throttle`** | 14 (21) | 5 (12) | **11** | `2 $adffe`, `2 $ge`, `1 $le`, `5 $mux`, `1 $reduce_bool` |
| **`ecc_secded_dec`** | 13 (228) | 4 (138) | **13** | `1 $logic_and`, `1 $not`, `1 $reduce_bool`, `8 $reduce_xor`, `2 $xor` |
| **`ecc_secded_enc`** | 4 (144) | 2 (136) | **8** | `8 $reduce_xor` |

- **Sequential inference:** Cleanly inferred `$adffe` flip-flops with async active-low reset and enable (`status_diag_if`, `thermal_throttle`); zero latches.
- **Peak memory:** `19.43 MB`, runtime `0.14 s`.
