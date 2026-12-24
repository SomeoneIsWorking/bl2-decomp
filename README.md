# Borderlands 2 decomp

Reverse engineering of **Borderlands 2** for Windows (Steam, changelist 2863302): `Borderlands2.exe` and
the PhysX, Bink and Steam libraries it ships. It holds the pinned image set, a symbol map from our own
reverse engineering, and the RE notes. No source is matched yet.

The native port [bl2](https://github.com/SomeoneIsWorking/bl2) consumes this repository as a submodule.

## Bring your own install

No game bytes are ever committed here. Point the verifier at your own installed copy:

```
uv run --frozen python tools/verify.py "<install dir>"
```

`config/images.toml` pins each image by size and SHA-256 and records its section table. The verifier
refuses an image that differs.

## Progress

<!-- progress:begin -->
| image | functions | matched | named in the symbol map | described by a note |
|---|---|---|---|---|
| `Borderlands2.exe` | 108969 | 0 | 205 (0.19 %), 0.74 % of code | 192 (0.18 %), 0.96 % of code |
| `PhysXCore.dll` | 5506 | 0 | 1 (0.02 %), 0.17 % of code | 1 (0.02 %), 0.17 % of code |
| `PhysXCooking.dll` | 869 | 0 | 0 (0.00 %), 0.00 % of code | 0 (0.00 %), 0.00 % of code |
| `PhysXExtensions.dll` | 518 | 0 | 0 (0.00 %), 0.00 % of code | 0 (0.00 %), 0.00 % of code |
| `PhysXLoader.dll` | 247 | 0 | 0 (0.00 %), 0.00 % of code | 0 (0.00 %), 0.00 % of code |
| `bink2w32.dll` | 431 | 0 | 3 (0.70 %), 0.28 % of code | 3 (0.70 %), 0.28 % of code |
| `steam_api.dll` | 461 | 0 | 0 (0.00 %), 0.00 % of code | 0 (0.00 %), 0.00 % of code |
| all | 117001 | 0 | 209 (0.18 %), 0.65 % of code | 196 (0.17 %), 0.84 % of code |
<!-- progress:end -->

## Layout

| path | what |
|---|---|
| `config/images.toml` | the images: file, size, SHA-256, image base, sections, symbol file |
| `config/symbols/<image>.txt` | the symbol map, splat `symbol_addrs` format (`name = 0xADDR; // type:func`) |
| `config/layouts/<image>.txt` | structure field offsets and interface vtable slots |
| `docs/notes/` | how the game works: engine anchors, imports, movies, files, audio, Steam, DLC at boot, profile, the options menu, in-engine scenes, drawing, PhysX |
| `docs/re-frontier.md` | the ordered RE evidence chain (`re_frontier.py` from re-harness) |
| `docs/prior-art.md` | other work on this build, licences and what we take |
| `docs/our-names.md` | addresses the port names differently |
| `tools/verify.py` | the image check above |
| `tools/progress.py` | counts the Progress section |
| `tools/re/` | a read-only Ghidra query script and a reader of PhysXCore's vtables |

Notes cite the port's issues and options where they hold the evidence.

## Licence

MIT (`LICENSE`), covering this repository's own files only. Borderlands 2 is © Gearbox Software and
2K Games; nothing of it is distributed here.

Built with AI assistance (Claude and other LLMs).
