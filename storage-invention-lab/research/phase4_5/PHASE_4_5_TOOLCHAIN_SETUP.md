# Phase 4.5 — Native EDA Toolchain Setup

**Environment:** WSL2 (`Ubuntu 26.04.1 LTS`, `x86_64`)
**Install Method:** User-space extraction of **YosysHQ OSS CAD Suite `2027-01-01`** into `~/eda/oss-cad-suite` (no `sudo`, no system-wide changes).
**Reference Commit:** `a037bf0` (`kbtteja456-KBT/new-storage`)

## Recorded Tool Versions

Source log: [tool_versions.log](../../hardware/verification/logs/tool_versions.log)

| Tool | Installed Version | Location |
| :--- | :--- | :--- |
| **Verilator** | `Verilator 5.055 devel rev v5.054-732-gfbe7eba70 (mod)` | `~/eda/oss-cad-suite/bin/verilator` |
| **Icarus Verilog (`iverilog`/`vvp`)** | `Icarus Verilog version 14.0 (devel) (s20260301-1878-g3d9bdcc7e-dirty)` | `~/eda/oss-cad-suite/bin/iverilog` |
| **Yosys** | `Yosys 0.72+165 (git sha1 890d93049, Release, Clang 21.1.8)` | `~/eda/oss-cad-suite/bin/yosys` |
| **GTKWave** | `GTKWave Analyzer v4.0.0-prealpha (e40ba79)` | `~/eda/oss-cad-suite/bin/gtkwave` |
| **slang** | Bundled IEEE 1800-2023 frontend | `~/eda/oss-cad-suite/bin/slang` |

## Missing Host Packages (Not Installed Without Elevation)
- `make` / `g++` (`build-essential`): Not installed in WSL2 Ubuntu, which blocked `verilator --cc --exe --build` C++ compilation after code generation succeeded.
- `sv2v` and Yosys `slang.so` plugin: Not included in the `2027-01-01` OSS CAD Suite bundle.
