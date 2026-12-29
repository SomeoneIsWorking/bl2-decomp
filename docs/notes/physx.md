# PhysX

What the game asks of PhysX. Static evidence from `Borderlands2.exe`
(Ghidra, `tools/re/ghidra_scripts/Bl2Query.java`) and the Linux build's RTTI; and, below, a run-time
census. Structure offsets are in
[config/layouts/physxcore.txt](../../config/layouts/physxcore.txt), types and flags in [PhysX flags](physx-flags.md).

## SDK version: 2.8.4

`FUN_00b1da80` (PhysX init) passes `0x02080400` (`NX_PHYSICS_SDK_VERSION` for 2.8.4) to both
`NxGetCookingLib` and `NxCreatePhysicsSDK`, and to the extension's post-create call. This matches
the forum report of 2.8.4.8 DLLs.

## Modules

| Module | How the exe reaches it | Exports used |
|---|---|---|
| `PhysXLoader.dll` | `LoadLibraryW` in `FUN_00b1da80`, then six delay-load thunks (IAT `0x019dfc7c..0x019dfc90`) | `NxCreatePhysicsSDK`, `NxGetCookingLib`, `NxReleasePhysicsSDK`, `NxGetPhysicsSDK`, `NxGetUtilLib`, `NxGetPhysicsSDKAllocator` |
| `PhysXExtensions.dll` | ordinary import (`0x016176e8`) | `NxCreateExtension` |
| `PhysXDevice.dll` | `LoadLibrary` + `GetProcAddress` in `FUN_00d6b0e0` | `physxDevInit`, `physxDevGetHwSelection`, `physxDevClose` (GPU detection) |
| `PhysXCore.dll`, `PhysXCooking.dll` | loaded by `PhysXLoader.dll`; the exe never names them | through the returned interfaces |

No `NxCharacter`, `cudart` or APEX module name appears in the exe. UE3's APEX classes are present
(`UApexDestructibleAsset`, `UApexClothingAsset`, `ApexDummy`, shader define `NO_APEX`) but nothing
loads an APEX runtime, so APEX looks compiled out; confirm at run time.

`NxGetPhysicsSDKAllocator` has 141 call sites: every Nx container and descriptor the exe allocates
goes through the SDK allocator. A replacement must keep that export cheap.

## Initialisation (`FUN_00b1da80`)

```text
clamp 0x01a9bc08 to 0..2                     // nonzero enables PhysX GPU; g_PhysXLevel
LoadLibraryW("PhysXLoader.dll")              // failure only logs
cooking = NxGetCookingLib(0x02080400)        // null -> "drivers out of date" box, exit(1)
desc    = { hwPageSize 0x10000, hwPageMax 0x100, hwConvexMax 0x800, cookerThreadMask 0,
            flags 3, gpuHeapSize 0x20, meshCacheSize -1 }
          // GPU off: gpuHeapSize 0; GPU on: flags &= ~1, heap and cache from
          // [Engine.Engine] PhysXGpuHeapSize / PhysXMeshCacheSize
ext     = NxCreateExtension(2)
alloc   = ext->vtbl[+0x0c](userAllocator, 1, 4)
sdk     = NxCreatePhysicsSDK(0x02080400, alloc, outputStream, &desc, &error,
                             "26097F37-C68B-4fc0-AA37-6FE164B5308A")
cooking->vtbl[+0x0c](sdk->vtbl[+0x88]()->vtbl[+0x14](outputStream))   // NxInitCooking
ext->vtbl[+0x10](sdk, 0x02080400)
sdk->setParameter(1, 0.025)                  // NX_SKIN_WIDTH
sdk->setParameter(0x60, 1.0); setParameter(0x44, 0); setParameter(0x62, 0); setParameter(0x63, 1.0)
cooking->NxSetCookingParams(cooking->NxGetCookingParams() with one field changed)
```

Globals: SDK `0x01aae060`, extension `0x01aae064`, cooking `0x01aae068`. Shutdown is `FUN_00b41220`
(`NxCloseCooking`, `NxReleasePhysicsSDK`).

## Call surface the exe uses directly

Slots called through the three globals, from every function that reads them. The SDK's names are
PhysXCore's own ([slot names](#slot-names)); the cooking names follow the 2.8 interface order.

| Interface | Slot | Name | Callers |
|---|---|---|---|
| `NxPhysicsSDK` | +0x08 | `setParameter(NxParameter, NxReal)` | `FUN_00b1da80`, `FUN_00b37940` (debug flags), `FUN_0088f7c0`, `FUN_008969c0` |
| | +0x0c | `getParameter(NxParameter)` | `FUN_00b37940`, `FUN_00c34420`, `FUN_00c51d90` (param `0x4e`) |
| | +0x10 | `createScene(desc)` | `FUN_00b3a0a0` (`Creating Primary PhysX Scene.`) |
| | +0x14 | `releaseScene` | `FUN_00b41270` |
| | +0x18, +0x1c | scene count, scene by index | `FUN_00b37940` |
| | +0x20, +0x24 | create/release triangle mesh | `FUN_00b37300`, `FUN_00b3a5a0` |
| | +0x2c, +0x30 | create/release height field | the call at `0x00b07cac`, `FUN_00b3a5a0` |
| | +0x3c, +0x40 | create (from a stream)/release CCD skeleton | `FUN_0095a010`, `FUN_0095a240`, `FUN_0095a4c0`, `FUN_0095a840`, `FUN_00b3a5a0` |
| | +0x48, +0x4c | create/release convex mesh | `FUN_00b04480` |
| | +0x54, +0x58 | create/release cloth mesh | `FUN_00a81720`, `FUN_00b3a5a0` |
| | +0x64, +0x68 | create/release soft-body mesh | `FUN_00b26be0`, `FUN_00b3a5a0` |
| | +0x7c | | `FUN_00ab9f00` |
| | +0x88 | `getFoundationSDK` | `FUN_00b1da80`, `FUN_00b37940` |
| `NxCookingInterface` | +0x00, +0x04 | `NxSetCookingParams`, `NxGetCookingParams` | `FUN_00b1da80`, `FUN_00b04140`, `FUN_00b31050` |
| | +0x0c, +0x10 | `NxInitCooking`, `NxCloseCooking` | `FUN_00b1da80`, `FUN_00b41220` |
| | +0x14 | `NxCookTriangleMesh(desc, stream)` | `FUN_00b04140`, `FUN_00b31050` |
| | +0x18 | `NxCookConvexMesh` | `FUN_00b04480` |
| | +0x1c | `NxCookClothMesh` | `FUN_00a81720` |
| | +0x20 | `NxCookSoftBodyMesh` | `FUN_00b26be0` |
| `NxExtension` (type 2) | +0x0c, +0x10 | allocator wrapper, post-create | `FUN_00b1da80` |
| | +0x14, +0x18, +0x1c | cook, create, release convex mesh | `FUN_00b10420`, `FUN_00b11220`, `FUN_00b320a0`, `FUN_00b3a5a0` |

The Linux build's PhysXExtensions sources include `ExtensionQuickLoad.cpp` and the RTTI name
`NxExtensionQuickLoad`, so type 2 is likely the quick-load extension.

## Scene and object surface: the Nxd layer

The exe statically links NVIDIA's 2.8 double-buffering layer (`..\..\src\NxdScene.cpp`,
`NxdActor.cpp`, `NxdJointShared.cpp`, code at `0x014c8000..0x014e0000`; it is also where most
`NxGetPhysicsSDKAllocator` calls are). UE3 creates either a plain or a double-buffered primary scene
(`Creating Double Buffered Primary PhysX Scene.`, `FUN_00b3a0a0`). The Nxd wrappers implement the Nx
interfaces themselves and forward to PhysXCore. The exe's MSVC RTTI therefore names every
interface the game drives:

- Scene and callbacks: `NxScene`, `NxUserNotify`, `NxUserContactReport`, `NxUserTriggerReport`,
  `NxUserContactModify`, `NxUserActorPairFiltering`.
- Rigid bodies: `NxActor`, `NxMaterial`; shapes `NxBoxShape`, `NxSphereShape`, `NxCapsuleShape`,
  `NxPlaneShape`, `NxConvexShape`, `NxTriangleMeshShape`, `NxHeightFieldShape`, `NxWheelShape`
  (with `NxTireFunctionDesc`).
- Joints: `NxD6Joint`, `NxFixedJoint`, `NxSphericalJoint`, `NxRevoluteJoint`, `NxDistanceJoint`,
  `NxPulleyJoint`; effector `NxSpringAndDamperEffector`.
- Deformables and particles: `NxCloth`, `NxSoftBody`, `NxFluid`, `NxFluidEmitter`.

The Linux build adds force fields (`NxForceField*`, kernels including tornado), `NxSweepCache`,
`NxSceneQuery` and the remaining joint types; whether the Windows exe calls those is a run-time
question.

Game features on top of this: rigid bodies (`ForceComplexRigidBodyCollisionPhysX`),
vehicles (wheel shapes), PhysX particle systems (`UPhysXParticleSystem`, `FPhysXParticleSet*`,
`FParticleMeshPhysXEmitterInstance` over `NxFluid`), cloth props (`Prop_Tarps_Px`, `Prop_Flags_Px`
meshes), and the `PhysXLevel` setting (0/1/2, `WillowEngine.ini`; read by `FUN_006949b0`,
`FUN_006954a0`, `FUN_006a4c00`).

## Run-time census

The port's `BL2_NX_CENSUS=1` points every slot of every vtable PhysXCore, PhysXCooking and
PhysXExtensions construct (10,358 slots) at a counting thunk and logs the ones Borderlands2.exe
itself calls. Counting starts at the first scene creation, so `FUN_00b1da80`'s SDK and cooking calls
come before it.

2026-12-22, on the host CPU: boot, main menu, Continue into Windshear Waste's opening with Claptrap,
twice, Save and Quit each time. The exe called 73 slots. No fight, ragdoll, vehicle, cloth or fluid
was in the run, so the set grows with those scenes. The names come from the DLL (below); the log
line also gives the return addresses and the first call's arguments.

| PhysXCore vtable | Interface | Slots the exe called: calls |
|---|---|---|
| `0x29f9d0` | `NxPhysicsSDK` | setParameter +0x8: 20, createScene +0x10: 7, releaseScene +0x14: 7, createTriangleMesh +0x20: 39, releaseTriangleMesh +0x24: 38, createHeightField +0x2c: 188, releaseHeightField +0x30: 136 |
| `0x2a2ee8` | `NxScene` | setGravity +0x14: 3,827, createActor +0x1c: 960, releaseActor +0x20: 955, createJoint +0x24: 12, releaseJoint +0x28: 12, createMaterial +0x90: 32, createCompartment +0x98: 14, setActorPairFlags +0xa4: 12, getActorPairFlags +0xa8: 12, setActorGroupPairFlags +0xcc: 63, setFilterOps +0xdc: 7, setFilterBool +0xe0: 7, setFilterConstant0/1 +0xe4/+0xe8: 7, getMaterialFromIndex +0x140: 32, setTiming +0x148: 3,827, isWritable +0x230: 7, simulate +0x234: 3,827, fetchResults +0x23c: 3,827 |
| `0x29b0b0` | `NxActor` | getScene +0x4: 1,932, getGlobalPose +0x24: 15,840, getGlobalPosition +0x28: 7,840, getGlobalOrientationQuat +0x30: 7,840, moveGlobalPose +0x34: 8,000, setGroup +0x54: 32, isDynamic +0x74: 24,684, setMass +0xb4: 98, getMass +0xb8: 98, setMassSpaceInertiaTensor +0xbc: 98, getMassSpaceInertiaTensor +0xc0: 98, updateMassFromShapes +0xcc: 98, getLinearVelocity +0xe8: 15,680, getAngularVelocity +0xec: 15,680, isSleeping +0x140: 7,840, putToSleep +0x160: 98, raiseBodyFlag +0x164: 98, readBodyFlag +0x16c: 32,008 |
| `0x29ee30` | `NxMaterial` | getMaterialIndex +0x4, setDynamicFriction +0x14, setStaticFriction +0x1c, setRestitution +0x24, setDynamicFrictionV +0x2c, setStaticFrictionV +0x34, setDirOfAnisotropy +0x3c, setFlags +0x44, getFlags +0x48, setFrictionCombineMode +0x4c, setRestitutionCombineMode +0x54: 32 each |
| `0x29ccb8` | `NxD6Joint` | getBreakable +0x20: 12, getScene +0x60: 12 |
| `0x29bde4` | `NxConvexMesh` | getCount +0x8: 1,178, getFormat +0xc: 589, getBase +0x10: 1,178, getStride +0x14: 1,178, getReferenceCount +0x1c: 3,894 |
| `0x2a3f08` | `NxTriangleMesh` | getReferenceCount +0x40: 114 |
| `0x2a4ed4` | `NxCompartment` | getDeviceCode +0x4: 41, setTiming +0x18: 7,654 |
| PhysXExtensions `0x1a778` | `NxExtensionQuickLoad` | cookConvexMesh +0x14: 16, createConvexMesh +0x18: 1,305, releaseConvexMesh +0x1c: 1,304 |

Six more rows of the log (`0x290708`, `0x2918a8`, `0x292c40`, `0x296678`, and PhysXCooking `0x511a8`)
are PhysXCore's inner objects, reached by a tail jump from the slots above, so the return address is
still the exe's.

The frozen-axis flags are `0x7e` and the kinematic flag `0x80`: `raiseBodyFlag(0x7e)` is what the exe does
to a dynamic actor queued for release, and the bones' update asks for `0x80` before it chooses
between `moveGlobalPose` and `setGlobalPose` (`FUN_00ac46e0`).

### Slot names

PhysXCore hands its own method name (`NpActor::setMass`) to each write-lock check, and its getters are
one or two instructions, so the DLL names its interfaces:
`python3 tools/re/nx_slots.py PhysXCore.dll --vtable 0x29b0b0` lists any vtable. Without `--vtable` it
lists every table; those of the `Np` classes are the interfaces the exe sees: `NxActor`, the shapes, the joints,
`NxCloth` `0x2a6000`, `NxSoftBody` `0x2a6f58`, `NxFluid` `0x2a82a8`, `NxFluidEmitter` `0x2a8760`.

## The level

The setting (`g_PhysXLevel`, clamped to 0..2) is copied into the engine object once, at the start (`Engine.physXLevel`),
and everything reads the copy, the script's `Engine.GetPhysXLevel` too: hence the video page's "Restart Required" for
this row alone. What asks at the moment something is made: effects with a version for each level, vehicles' and pawns'
force fields, `EmitterPool.PostBeginPlay` (once a level), which makes the components that draw fluids only above 0.

Two things are settled for a whole level by the choice at its start: those components, and `PhysX_CreateScene`, which gives
the scene its compartment for fluids (and its flag at `+0x7C`, asked for before any fluid is made) only above 0. The
sublevels named `_Px`, the cloth props among them, load and unload as the level changes: every streaming update asks.

## Effects on High

`PhysXLevel=2` in `WillowEngine.ini` is the menu's High. Retail PhysX accepts it with no NVIDIA GPU and
simulates on the CPU. On the host CPU in Claptrap's Place, every bullet that hits the ice throws a
burst of ice chips, and one cloth is created.

2026-12-22, census of a run with 7 shots, Save and Quit: beyond the scene and actor calls above, the
exe used these.

| Interface | Slots the exe called: calls |
|---|---|
| `NxScene` | createFluid +0x1fc: 2, releaseFluid +0x200: 2, createCloth +0x210: 1, releaseCloth +0x214: 1, createForceField +0x38: 13, releaseForceField +0x3c: 13, +0x48 and +0x4c (create and release, on `0x29da50`): 4 each |
| `NxFluid` `0x2a82a8` | addParticles +0x14: 15, +0x18 (no arguments, before release; meaning not read): 1, getScene +0xe8: 2 |
| `NxCloth` `0x2a6000` | its parameter setters once each; each frame +0x88 (four times), +0xe0, +0xe8, +0xf0, +0x100, +0x164 and +0x194 |

The names of createForceField, addParticles and getScene follow the 2.8 headers' order and the call's
shape; PhysXCore does not name those slots.

### The fluid's descriptor and buffers

The exe's fluid object (`FUN_00c51d90`) owns the buffers and fills an `NxFluidDesc` (`FUN_00c50020`)
from its `UPhysXParticleSystem` (at fluid +0x4c). Particles belong to PhysX and results come back
only through these buffers, so there is no per-particle call.

| Descriptor | Field | Source, or buffer |
|---|---|---|
| +0x40, +0x44 | maxParticles, numReserveParticles | system +0x44 plus +0x48, and +0x48 |
| +0x48, +0x4c, +0x50 | restParticlesPerMeter, restDensity, kernelRadiusMultiplier | +0x88 (inverse, scaled), +0x8c, +0x90 |
| +0x54, +0x58 | motionLimit and collisionDistance multipliers | +0x74 and +0x54, over +0x88 |
| +0x60, +0x64, +0x6c | stiffness, viscosity, damping | +0x94, +0x98, +0x78 |
| +0x74 | externalAcceleration | +0x7c |
| +0x90, +0x94, +0x98 | restitution, dynamic and static friction on static shapes | +0x58, +0x60, +0x68 |
| +0xa0, +0xa4, +0xa8 | the same on dynamic shapes | +0x5c, +0x64, +0x6c |
| +0xb4, +0xb8 | simulation method (1 SPH, 2 no interaction, 4 mixed), collision method (1 static, 2 dynamic) | +0x4d, +0x70 |
| +0xc0 | collision groups mask | +0x4c, +0x50 |
| +0xd4 | particles write data | count at fluid +0x28; 0x24-byte records at fluid +8: position +0, velocity +0xc, density +0x18, ID +0x1c; collision normals, 12 bytes each, at fluid +0x18 |
| +0x114, +0x124 | deleted and created IDs, 4 bytes each | counts at fluid +0x30 and +0x2c, lists at +0x20 and +0x1c |
| +0x134 | packet data | count at fluid +0x34, 0x24-byte records at +0x24 |
| +0x13c, +0x148 | flags, compartment | |

After addParticles the exe reads the created count and IDs at once (`FUN_00c522a0`), so a replacement
must fill those inside the call. They are also read as already
appended to the particles write data, at the old count. `removeAllParticles` is +0x18. `updateParticles`
(+0x44) takes the force mode, the count, then the arrays of forces, flags and IDs with their strides; the
exe deletes a particle with flag 1 (`0x00c3d5a0`).

The exe does not check what createForceField returns, so with effects on High the force field, its
include shape group (`0x29e04c`) and the linear kernel (`0x29da50`) must exist.

### Force fields

Read 2026-12-22 from the 13 fields of Windshear Waste, the exe and PhysXCore.

| `NxForceFieldDesc` | Field |
|---|---|
| +0x00, +0x30 | pose, actor it follows (null in all 13) |
| +0x34 | coordinates: 0 cartesian, 1 spherical, 2 cylindrical, 3 toroidal |
| +0x50, +0x54 | collision group, groups mask |
| +0x64 | kernel |
| +0x6c, +0x70, +0x74, +0x78 | how it acts on fluids, cloth, soft bodies, rigid bodies: 4 is not at all. The game always gives 2, 3, 3, 3 |
| +0x7c | flags, always `0x1e0` |

A shape for createShape (+0x04 of the group) has its type at +0x04 (the `NxShapeType` numbers), its pose in the
field's frame at +0x08 and its sizes at +0x40. The exe accepts null for the shape.

- **Linear kernel** (`0x10132700` evaluates it): the constant, plus the position matrix times (target minus
  position), plus the velocity matrix times (target minus velocity), plus noise, over 1 + the sum over the axes of
  (linear + quadratic · r) · r, with r the distance to the position target. The game's boxes use the constant only.
- **The game's own kernels** are guest objects whose third slot evaluates them. The radial one (vtable
  `0x017442e4`, `FUN_00b1ebb0`) pushes outwards by +0x0c inside the radius +0x10, less by +0x18 for each metre when
  the byte at +0x1c is set. Three more (`0x00b1ead0`, `0x00b1ecc0`, `0x00b1fce0`) are not read.
- **Units**: with the types and flags above the result is an acceleration on fluids, and is divided by the
  density on cloth and on bodies (`FUN_101362d0`).
- **Cloth in Windshear Waste is out of every field's reach.** All ten cloths seen (banners and pennants) have the mask
  `800 0 4 0`; the character's fields have `2 0 80 0` and the level's eight fields near them `2 0 0 0`. Under the
  scene's filter (OR, OR, SWAP_AND) none of these pairs passes, though each field's cloth type says it acts on cloth.
  Read 2026-12-23 from the descriptors; retail's own response was not compared.
- **Bodies**: a dynamic body, not a kinematic one, is pushed when its centre of mass is inside the field and one of
  its shapes passes the group and mask test; the push wakes it. The radial kernel also has a torque (+0x14).

Each character carries two spheres of 0.4 m that push outwards with 200 m/s2 and are moved every frame: they kick
the ice chips lying about.

### The cloth interface

Read 2026-12-22 from the exe and PhysXCore. The game makes a cloth only once it comes into view
(`FUN_00b11dd0`), and each has a mesh cooked by the retail SDK.

| `NxClothDesc` | Field |
|---|---|
| +0x00, +0x04 | mesh, global pose |
| +0x34, +0x3c, +0x48 | thickness, density, hard stretch limitation |
| +0xa4 | mesh data: where results go |
| +0xfc, +0x128 | groups mask, collision group |
| +0x110 | valid bounds |
| +0x12c, +0x130, +0x138 | flags, user data, compartment |

`NxMeshData`, the buffers the game reads vertices from:

| Array | Pointer | Stride | Capacity | Count (pointer) |
|---|---|---|---|---|
| positions | +0x00 | +0x08 | +0x10 | +0x14 |
| normals | +0x04 | +0x0c | +0x10 | +0x14 |
| indices | +0x18 | +0x1c | +0x20 | +0x24 |
| parent indices | +0x28 | +0x2c | +0x30 | +0x34 |

+0x38 points at the dirty flags. The capacities leave room for the vertices tearing adds.

The cooked mesh (`NxClothMesh`, vtable `0x29fd00`) gives its contents through saveToDesc (+0x04):
vertices +0x00 with stride +0x08 and count +0x10, triangles +0x04 with stride +0x0c and count +0x14,
flags +0x18; indices are 32-bit.

| Exe function | What it does with a cloth |
|---|---|
| `FUN_00b09dd0` | wind, each frame: reads the velocities, adds to them, writes them back |
| `FUN_00b05c50` | moves the attached vertices, each frame |
| `FUN_00b10870` | attaches vertices to a ragdoll's bones |
| `FUN_00b05f60` | teleport: writes the positions |
| `0x00ac2d3e` | a bullet's raycast (+0xa8); the hit vertex is kept at component +0x524 |
| `FUN_00afcf80` | a bullet's impulse: addDirectedForceAtPos (+0x18c), then tearVertex (+0xa4) twice where the bone may tear |

The pennants in Claptrap's Place: 464 vertices with room for 592, 682 triangles, 4 held vertices,
flags `0x9070`, 0.1 m thick, tearing at 4.5 times their length.

### Drawing a cloth

Read 2026-12-25 from the exe. The processor makes a cloth's vertices, in a job (`SkinnedMesh_SkinInJob`, `0x00A764A0`) or while drawing
(`SkinnedMesh_CacheVertices`, `0x00A6E0A0`), two copies of one routine: it skins the mesh, puts the cloth's positions and normals over it,
then works out a tangent for each vertex.

A vertex that tearing added lies past the mesh's own. The routine gives it the position, the normal and the places in the textures, the
last from the vertex it was torn from, but neither **colour nor tangent**: the tangents end with the mesh's own vertices. It keeps whatever
the memory held, and the job's array is new each frame, so torn cloth turns dark for single frames.

## The wheel shape

Read 2026-12-26 from PhysXCore: `NpWheelShape` (vtable `0x2a4af0`) passes each call to the wheel itself (vtable `0x297970`), whose step
is `0x1017eef0` (contacts) and `0x1017dfc0` (the axle). A wheel is no body: a ray from the shape's origin down its own y axis, as long as
its radius and its suspension's travel, looks for the ground. x is its axle, z the way it rolls.

- **Axes at the contact**: the axle laid on the ground's plane gives the side, side x normal the way ahead; the steer angle turns both
  about the normal.
- **Suspension**: a spring and damper from the ray's full length less the target value to where it hits, that only pushes. The cars'
  target is -0.8, which lifts them: by the ride height of a car in the game, 75 units above what the other sign gives. It pushes along the
  ground's normal, or along the wheel's own axis with flag `0x1`. Nearer than the radius a rigid contact is added.
- **Axle**: on the ground its speed is the ground's under it over the radius; motor and brake, each times the inverse wheel mass, add to it and
  take from it, the brake not past zero. In the air only motor and brake act. With flag `0x10` the game gives the speed (setAxleSpeed).
- **Slip**: ahead, the speed over the ground less radius x axle speed, over the latter's size where that is above 1; aside, the angle
  between the way ahead and the way it goes. Flags `0x4` and `0x2` make them plain speeds.
- **Tyre** (`0x10010870`), with v the slip's size: t = v / extremum slip gives (t + t^2 - t^3) x extremum value; then
  t = (v - extremum slip) / (asymptote slip - extremum slip) goes by 3t^2 - 2t^3 to the asymptote value; level from there. Both tyres'
  grips are scaled back onto the ellipse of their extremum values.
- **Friction**: grip x contact force x the cosine between the wheel's y and the normal x the step's length x the stiffness factor / (62.5 x step)^4 is the
  stiffness of a spring that takes the contact's speed aside to 0, and ahead to radius x axle speed. A contact that moved less than the
  skin is held at its place too. With flag `0x40` both are plain friction instead, limited by grip x force x step.
- `NxWheelContactData` is in `config/layouts/physxcore.txt`; getContact returns the shape under the wheel, or null.

## Meshes, sleep, filtering and drives

- **Mesh accessors**: `NxConvexMesh` and `NxTriangleMesh` share getCount `+0x8`, getBase `+0x10` and
  getStride `+0x14`, each taking (submesh, array) with array 0 the triangles and 1 the vertices. The game
  polls getReferenceCount before it releases a mesh, height fields included; the count is the word at mesh
  `+0x4`.
- **Height fields** (188 terrain patches in Windshear Waste) have 4-byte samples: height as i16, then a
  material for each of the cell's triangles, the first one's top bit choosing the diagonal. A hidden patch
  is one whose every sample carries the shape's hole material (2). The samples' materials, with the shape
  descriptor's high bits (`+0x10` past its own fields' start), are the ground's: the shape's own index is 0,
  the scene's default material, which has no friction.
- **Sleep**: every body asks for PhysX's energy test (body flag `0x800`, limit 0.2, both velocity limits
  -1 for the default).
- **Collision filter**: each scene combines the two shapes' 128-bit masks with OR, OR and SWAP_AND and
  collides when any bit is left, so one side listing the other's channel is enough.
- **Joint drives**: when an enemy is hit the game reads a D6 joint's descriptor (saveToDesc, `+0x68`),
  switches the swing, twist and slerp drives on or off in it and loads it back (loadFromDesc, `+0x64`;
  `FUN_00af6640`).
