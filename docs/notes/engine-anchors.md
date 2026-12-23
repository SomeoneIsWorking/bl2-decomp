# Engine anchors

Globals and functions of the engine in this build that the port hooks or reads. The addresses in the first
rows were found with [unrealsdk's signatures](../prior-art.md#unrealsdk-signature-check). The names are not taken
from there: each is in the game's own files, as the row says, or is ours, from what the code does.

| Name in the map | Address | Evidence for the name and the address |
|---|---|---|
| `g_Objects` | `0x01a82bd0` | array of every object: data, count, capacity. The game calls it `GObjObjects`: `FUN_004b7db0` grows this array and logs "GObjObjects !!GROWING!!" |
| `g_Names` | `0x01a407f4` | array of name entries, indexed by an object's name field and in `FUN_004aa1a0`. The game's strings have `FName`, none for the array; the name is ours |
| `g_Allocator` | `0x019f29a4` | ours: the object every allocation goes through; vtable `+0x04` allocate, `+0x08` reallocate, `+0x0c` free |
| `UObject_RunFunction` | `0x00592bd0` | ours: runs a script function on an object (function, parameters, result; `ret 0xc`) |
| `UObject_Construct` | `0x004ca5f0` | ours: makes an object |
| `UObject_StaticFindObject` | `0x004b7500` | the function logs "Illegal call to StaticFindObject()" |
| `UObject_LoadPackage` | `0x004cd190` | its catch block uses the message key `FailedLoadPackage` |
| `UObject_PathName` | `0x004ada80` | the script function `PathName` (`UObjectexecPathName`, table entry `0x019b8870`, thunk `FUN_00465c60`) calls it through `FUN_004af2e0` |
| engine pre-init | `0x004aa1a0` | logs `BUILD CHANGELIST`, calls `SteamAPI_Init` ([Steam](steam.md)) |
| process exit | `FUN_004ce670(1)` | called on every fatal boot refusal |
| the log device (pointer variable) | `0x019b8008` | `FUN_00486610(log, fmt, ...)` at every boot log line |
| full-screen movie object | `0x01acafb0` | [Movies](movies.md) |
| render thread start | `0x004d3620` | thread start address at run time |
| wait for a kernel object | `0x004ce441` | the game thread's waits on the render thread return here |
| sleep, seconds as a float | `0x004ce8c1` | the frame limiter's Sleep calls return here |
| PhysX init / shutdown | `0x00b1da80` / `0x00b41220` | [PhysX](physx.md) |

Object fields, in [config/layouts/borderlands2.txt](../../config/layouts/borderlands2.txt): outer, name and class are
read in `UObject_PathName`; a function's parameter size in `UObject_RunFunction`. The next field, the base structure
and the first child are the links followed to find a function by name. `Outer`, `UObject`, `UField` and `UStruct` are in
the game's strings; `UFunction` is its script class `Function` with the same prefix; the other field names are ours.
A name entry's text is at `+0x10`, confirmed by the port's title-screen override matching `extBeginWait` at run time.
