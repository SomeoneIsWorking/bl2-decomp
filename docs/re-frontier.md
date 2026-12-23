# RE Frontier — the ordered RE dependency chain toward a faithful port

Tracked by `tools/re_frontier.py` (consult it FIRST; update it in the SAME commit
that changes a step). This is the fine-grained companion to the port's `docs/codemap.md`:
the codemap says *what subsystem exists*, this says *which ordered RE step is
real reverse-engineering vs a hack that jumped ahead*.

**Hard rule (no hacks / no fallbacks):** a `⛔ hack` status is DEBT, never an
acceptable resting state. It marks a shortcut standing in for absent RE and MUST
be removed as its real mechanism lands. `re_frontier.py hacks` is the debt list;
`re_frontier.py next` tells you the next RE-ready step.

**`re-verified` MEANS FAITHFUL to the real target — not "the mechanism runs."** A
step is `re-verified` only when its OUTPUT matches the real game/binary (look /
sound / behavior) on real data. An internal trace ("bytecode reached the call
site", "N rows attached") is a mechanism check, NOT faithfulness — if it runs but
the result doesn't match the real target, it is `re-partial` with the
faithfulness gap named. The user observes the running system; that observation
overrides any internal trace.

**Fail fast & loud:** a failure must surface loudly, never silently fall back —
unless the fallback IS intended behavior of the real target being reproduced.

Statuses: ✅ re-verified · 🟡 re-partial (honest gap) · 🔬 in-progress ·
⛔ hack (debt, must remove) · ⬜ todo · ➖ skip-by-design · ✍ authored · ⏸ blocked (computed).

<!-- Entries are `## <area>` sections holding `### <id> — <title>` headings, each
     followed by `- <field>: <value>` lines. Prose ANYWHERE in this file — before,
     between or inside entries — is yours: tools/re_frontier.py edits only the
     field lines it is told to change and copies everything else through byte for
     byte, refusing the write if anything else would be lost. -->

## boot


### boot.image-identity — Exe identity: build, hash, sections, imports
- status: re-verified
- deps: 
- evidence: SHA-256 and sections of the file on disk (config/images.toml, tools/verify.py); same hash in the Ghidra DB (Bl2Query info); import table docs/notes/imports.md
- where: config/images.toml; port src/title/retail_build.cpp
- gap: 
- notes: 

### boot.steam-gate — Pre-init Steam gate: SteamAPI_Init, GetAppID==49520, BIsSubscribedApp
- status: re-partial
- deps: boot.image-identity
- evidence: FUN_004aa1a0 @0x004ab2d9..0x004ab90a (docs/notes/steam.md); steam_api.dll's interface
  strings (SteamUtils005, STEAMAPPS_INTERFACE_VERSION005); in the boot SteamAPI_Init (0x004ab2df),
  GetAppID (0x004ab8eb) and BIsSubscribedApp (0x004ab906) pass
- where: port src/steam/
- gap: the slot names past those used (GetAppID, BIsSubscribedApp, GetCurrentGameLanguage) come
  from SDK history, unconfirmed by call sites
- notes: 

## physics


### boot.physx-init — PhysX 2.8.4 init: loader, extension, SDK desc and parameters
- status: re-partial
- deps: boot.image-identity
- evidence: FUN_00b1da80: NxCreatePhysicsSDK(0x02080400,…), NxGetCookingLib(0x02080400) (docs/notes/physx.md)
- where: 
- gap: slot names inferred from call shape; confirm with 2.8.4 headers or run-time census
- notes: 

### physics.nx-census — Run-time census of every Nx interface slot the exe calls
- status: re-partial
- deps: boot.physx-init
- evidence: BL2_NX_CENSUS run 2026-12-22: 73 of 10,358 slots called from boot to Windshear Waste; more with effects on High (docs/notes/physx.md)
- where: port src/physics/nx_census.cpp
- gap: no census run with vehicles
- notes: 

### physics.cooked-format — PhysX 2.8.4 cooked mesh stream format read by createConvexMesh/createTriangleMesh
- status: todo
- deps: physics.nx-census
- evidence: 
- where: 
- gap: 
- notes: 

## dlc


### dlc.startup-steps — Startup steps after press-start: DlcEnumeration, PatcherDownload, SparkAuthentication
- status: re-partial
- deps: boot.steam-gate
- evidence: native exec tables 0x019bda28, 0x019ce1f8; FUN_00ec15d0; FUN_00e19dc0 HttpTimeout "10" (docs/notes/dlc-boot.md)
- where: 
- gap: UnrealScript side (WillowGame.upk) not read here
- notes: 

### dlc.step-timing — Wall time of each startup step from press-start, online and offline
- status: todo
- deps: dlc.startup-steps
- evidence: 
- where: 
- gap: 
- notes: 
