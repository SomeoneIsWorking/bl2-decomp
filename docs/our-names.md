# Our names

No upstream decomp exists, so the names in `config/` are ours, apart from the engine functions and globals
unrealsdk also names ([prior art](prior-art.md)). The port generates its constants from the maps and has no other
names for these addresses.

| image | address | in the map | unrealsdk |
|---|---|---|---|
| Borderlands2.exe | `0x019F29A4` | `g_Malloc` | `GMalloc` |
| Borderlands2.exe | `0x01A407F4` | `g_Names` | `GNames` |
| Borderlands2.exe | `0x01A82BD0` | `g_Objects` | `GObjects` |
