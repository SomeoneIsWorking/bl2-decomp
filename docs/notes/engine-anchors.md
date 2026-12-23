# Engine anchors

UE3 globals and functions in this build that the port hooks or reads. Each is a single signature
hit from [unrealsdk](../prior-art.md#unrealsdk-signature-check) or a decompile cited here.

| Name | Address | Evidence |
|---|---|---|
| `GObjects` (`TArray<UObject*>`) | `0x01a82bd0` | `GOBJECTS_SIG` at `0x00448a44` |
| `GNames` (`TArray<FNameEntry*>`) | `0x01a407f4` | `GNAMES_SIG` at `0x00491085`; also indexed directly in `FUN_004aa1a0` |
| `GMalloc` (`FMalloc*`) | `0x019f29a4` | `GMALLOC_PATTERN` at `0x00405179`; vtbl `+0x04` malloc, `+0x08` realloc, `+0x0c` free |
| `UObject::ProcessEvent` | `0x00592bd0` | `PROCESS_EVENT_SIG` |
| `StaticConstructObject` | `0x004ca5f0` | `CONSTRUCT_OBJECT_PATTERN` |
| `StaticFindObject` | `0x004b7500` | `STATIC_FIND_OBJECT_PATTERN` |
| `LoadPackage` | `0x004cd190` | `LOAD_PACKAGE_PATTERN` |
| `UObject::GetPathName` | `0x004ada80` | `GET_PATH_NAME_PATTERN` |
| engine pre-init | `0x004aa1a0` | logs `BUILD CHANGELIST`, calls `SteamAPI_Init` ([Steam](steam.md)) |
| process exit | `FUN_004ce670(1)` | called on every fatal boot refusal |
| the log device (pointer variable) | `0x019b8008` | `FUN_00486610(log, fmt, ...)` at every boot log line |
| full-screen movie object | `0x01acafb0` | [Movies](movies.md) |
| render thread start | `0x004d3620` | thread start address at run time |
| wait for a kernel object | `0x004ce441` | the game thread's waits on the render thread return here |
| sleep, seconds as a float | `0x004ce8c1` | the frame limiter's Sleep calls return here |
| PhysX init / shutdown | `0x00b1da80` / `0x00b41220` | [PhysX](physx.md) |

UObject and UFunction fields: `Outer` `+0x28`, `Name` `+0x2c`
(GNames index, then number), `Class` `+0x34` (from `UObject::GetPathName`); `UField::Next` `+0x3c`,
`UStruct::SuperField` `+0x48`, `Children` `+0x4c`, `UFunction::ParmsSize` `+0x9e` (from
`UObject::ProcessEvent`, which ends `ret 0xc`: function, parameters, result). `FNameEntry` text at
`+0x10`, confirmed by the port's title-screen override matching `extBeginWait` at run time.
