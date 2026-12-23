# AGENTS.md

Facts about this repository; the working rules are the global instructions and the skills.

- Python runs through `uv run --frozen` (`pyproject.toml`, `uv.lock`); no dependencies.
- Check: `uv run --frozen python tools/verify.py "<install dir>"` (the pinned images). Run it in
  every change to `config/images.toml`.
- The symbol and layout maps are checked by [symbol-constants](https://github.com/SomeoneIsWorking/symbol-constants),
  which also makes the port's constants:
  `python <symbol-constants>/symbol_constants.py --images config/images.toml --namespace x --output <tmp dir>`.
- A new name goes into `config/symbols/<image>.txt` at its address, in address order, typed
  `func` (an entry), `label` (inside code) or untyped (data), named for the guest concept
  (`FullScreenMovie_Play`, `g_PhysicsSdk`), not the port file that uses it; the port bumps this
  submodule in the change that uses it.
- A structure offset goes into `config/layouts/<image>.txt` (`struct X;`, then `X.field = 0xOFF;`); an
  interface's vtable is `struct X_vt;` with a field per slot.
- Names come from the game's own files (strings, RTTI, script) or a public SDK interface it calls, or are our
  own description; the evidence stands beside the name (`docs/our-names.md`). No engine source is consulted.
- `tools/re/ghidra_scripts/Bl2Query.java` answers questions over a local Ghidra project of the exe
  (imports, strings, callers, decompiles, byte patterns), read only:
  `analyzeHeadless <project dir> <project> -process Borderlands2.exe -noanalysis -readOnly -scriptPath tools/re/ghidra_scripts -postScript Bl2Query.java <out> batch <queries>`.
- `tools/re/nx_slots.py` lists PhysXCore's vtables with the slot names the DLL itself reports.
- The frontier: `uv run --frozen python <re-harness>/tools/re_frontier.py <cmd>` from this root.
- Progress in the README is counted by `tools/progress.py`; run it with `--write` in a change that adds
  names or notes.
- Game files never enter git.
