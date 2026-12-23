# Our names

No upstream decomp exists, so the names in `config/symbols/` are ours, apart from the engine functions
and globals unrealsdk also names ([prior art](prior-art.md)). Where the port uses another name for an
address, the map's name stands and the port's is listed here; the port adopts the map's when its
constants are generated.

| image | address | in the map | used by the port | port file |
|---|---|---|---|---|
| Borderlands2.exe | `0x00592BD0` | `UObject_ProcessEvent` | `kProcessEvent` | `src/title/startup_overrides.cpp` |
| Borderlands2.exe | `0x005B0B30` | `FullScreenMovie_Play` | `kGameThreadPlayMovie` | `src/title/movie_overrides.cpp` |
| Borderlands2.exe | `0x00B3A0A0` | `PhysX_CreateScene` | `kCreateScene` | `src/physics/nx_census.cpp`, `src/physics/nx_module.cpp` |
| Borderlands2.exe | `0x017442E4` | `RadialForceFieldKernel_vtable` | a constant in the kernel's layout | `src/physics/nx_abi.hpp` |
| Borderlands2.exe | `0x019BA7D0` | `g_DlcAsynchronousInstallation` | `kUsesAsynchronousInstallation` | `src/title/dlc_installation.cpp` |
| Borderlands2.exe | `0x01A407F4` | `g_Names` | `kNames`; unrealsdk: `GNames` | `src/title/engine_objects.cpp`, `tools/place_player.py` |
| Borderlands2.exe | `0x01A82BD0` | `g_Objects` | `kObjects`; unrealsdk: `GObjects` | `src/title/engine_objects.cpp`, `tools/place_player.py` |
| Borderlands2.exe | `0x01AAE060` | `g_PhysicsSdk` | `kSdkPointer` | `src/physics/nx_module.cpp` |
