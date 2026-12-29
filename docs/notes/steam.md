# Steam API use

`Borderlands2.exe` links `steam_api.dll` through 20 ordinary imports ([imports](imports.md)). Interface
methods are reached through the vtables those accessors return; the slot names below follow the
ISteamApps/ISteamUtils layouts and are confirmed by argument shape at each call site, not by a header
of the exact SDK version.

## Boot gate (`FUN_004aa1a0`, engine pre-init)

The pre-init logs `BUILD CHANGELIST: %d` and `BUILD TAG: MAN-TSFB0-257`, then:

1. `0x004ab2d9` `SteamAPI_Init()`; the result goes to `0x019f2958` and is logged as
   `STEAMWORKS initialized %d`.
2. On failure: the localized `Errors.SteamRequired` message (`FUN_004dcc30`), then `FUN_004ce670(1)`
   (process exit).
3. `SteamUtils()` vtbl `+0x24` (`GetAppID`) must return `0xc170` (49520), and `SteamApps()` vtbl
   `+0x18` (`BIsSubscribedApp(49520)`) must return true; otherwise `FUN_004ce670(1)`.

A port therefore has to answer `SteamAPI_Init`, `GetAppID` and `BIsSubscribedApp` before the engine
gets past pre-init.

## Interface versions

The shipped DLL requests `SteamUtils005`, `STEAMAPPS_INTERFACE_VERSION005`, `SteamUser016`,
`SteamFriends013`, `STEAMREMOTESTORAGE_INTERFACE_VERSION008`, `STEAMUSERSTATS_INTERFACE_VERSION011`,
`SteamMatchMaking009`, `SteamNetworking005`, `STEAMSCREENSHOTS_INTERFACE_VERSION001` and
`SteamClient012`. The ISteamUtils005 and ISteamApps005 slot order matches every offset in this note.

The DLL's `SteamAPI_RegisterCallback` marks the `CCallbackBase`: flag bit 0 at `+4`, the ID at `+8`.
The game's unregister paths test that bit.

## Language (`FUN_004db1c0`)

Caches `SteamApps()` in `0x01ac89f4` and calls vtbl `+0x10` (`GetCurrentGameLanguage`) to pick the
game language unless `LANGUAGEFORCOOKING=` is on the command line.

## Online subsystem (`FUN_00ecadf0`, `UOnlineSubsystemSteamworks` init)

Caches every interface once, each null-checked:

| Global | Accessor |
|---|---|
| `0x01ac89e0` | `SteamUtils` (then `GetAppID` +0x24 into `0x01ac8a0c`, and +0x40) |
| `0x01ac89e4` | `SteamUser` |
| `0x01ac89e8` | `SteamFriends` |
| `0x01ac89ec` | `SteamRemoteStorage` |
| `0x01ac89f0` | `SteamUserStats` |
| `0x01ac89f4` | `SteamApps` (also `BIsLowViolence` +0x04) |
| `0x01ac8a00` | `SteamScreenshots` |
| `0x01ac89fc` | `SteamNetworking` |
| `0x01ac89f8` | `SteamMatchmaking` |

- 16 `SteamAPI_RegisterCallback` calls from one registration function (`0x00ec2827..0x00ec2b27`) and
  the matching 16 unregisters (`0x00eb361c..0x00eb376c`); `SteamAPI_RegisterCallResult` at 4 sites.
- `SteamAPI_RunCallbacks` at `0x00ec8ea8` (the subsystem tick).
- `ISteamUserStats::RequestCurrentStats` at `0x00eb9721`: the caller sets its read state to 1 and
  ignores the result, so a stats read completes only on `UserStatsReceived_t`.
- `ISteamUserStats::RequestUserStats(CSteamID)` (vtbl `+0x40`) at `0x00ed0c48`, after the DLC search's
  `Startup_SF` packages: its `SteamAPICall_t` goes to the online subsystem's pending-call list at
  `[this+0xf8]` (`FUN_00eae310` appends). The subsystem tick (`0x00ec8ea0`, after `SteamAPI_RunCallbacks`)
  walks that list in `FUN_00ec8910`: `ISteamUtils::IsAPICallCompleted` (`+0x2c`), then
  `GetAPICallResult` (`+0x34`) for callback `0x44d` (`UserStatsReceived_t`, 0x18 bytes), then
  `FUN_00eb71c0(result, failed, 0)`, and drops the handle. A handle that never completes is polled
  every tick. A call that completes as failed (`ESteamAPICallFailure` network) takes the
  game's own failure path.
- `SteamGameServer`, `SteamGameServer_Shutdown`, `SteamAPI_Shutdown` only on the two exit paths
  (`0x00480aaf`, `0x004869dc`).
- `SteamAPI_WriteMiniDump` / `SteamAPI_SetMiniDumpComment` in the crash handler (`0x00f3506e`).

## Push-to-talk (`FUN_00ecd4e0`)

T in a level starts it. It empties what `ISteamUser::GetAvailableVoice` (16 kHz) reports through `GetVoice`, calls
`StartVoiceRecording` and `ISteamFriends::SetInGameVoiceSpeaking(id, true)`, and asks `GetAvailableVoice`
again. On 1 (voice not initialised) it stops the recording and clears the speaking state; on anything else
it marks itself recording (`+0x08`).

## Chat and the block list

`TextChatGFxMovie.AddChatMessage` asks `UOnlineSubsystemSteamworks.NetIdIsBlockedForLocalUser` before it shows a line, and
that calls `UserBlockList_Contains` on `g_UserBlockList` with no null check. The list is made when SHiFT signs in
(`0x00da4bc8`), so a chat line before that is a null read at `0x00665283`. The console puts `say ` before every line
(`g_ConsoleSayPrefix`), so a console command is a chat line too.

## DLC enumeration (`FUN_00ec15d0`)

The body of `FSteamworksReadDownloadableContentAsync`. Run on a worker (`FUN_00ec6950` queues it on
the thread pool at `0x01a82dec` when one exists, otherwise runs it inline as `FUN_00ec4370` does):

```text
n = SteamApps->GetDLCCount()                                  vtbl +0x28
for i in 0..n-1:
    if SteamApps->BGetDLCDataByIndex(i, &appid, &avail, name, 128):   vtbl +0x2c
        owned = SteamApps->BIsSubscribedApp(appid)             vtbl +0x18
        if avail or owned: append a 0x80-byte record under the task's lock
InterlockedExchange(task+0x1c, done ? 0 : -1)
```

Every call is a local Steam client IPC; see [DLC at boot](dlc-boot.md) for where it sits in the
startup sequence.

## What the menus put before the player

`FrontendGFxMovie` is the main menu and, as `PauseGFxMovie`, the pause menu.

- `NotifyAtMainMenu` shows `dlgCouldNotConnectSHiFT` ("SHiFT Connection Lost") when the machine has a network
  (`UIInteraction.HasLinkConnection`, native `OnlineSubsystemSteamworks_execHasLinkConnection`), Bifrost is the SHiFT
  library in use and SHiFT is not signed in.
- `WillowPlayerController.CanAcessOakUpsell` (its spelling) asks the same network question first; the Borderlands 3
  banner (`OpenUpsellNotification`) and advert (`ShowUpsell`) both wait on it. "Oak" is Borderlands 3.
- The sliding message box: `GetMessagesOfTheDay` gathers `[MOTD]` lines of `WillowMenu.int` that apply (content to
  install, season pass, SHiFT rewards) and the news feed's; `ShowMOTD` and `HideMOTD` arm each other by timer.

## The crossplay friends overlay

`OnlineSubsystemSteamworks`'s `ShowOverlay...` functions (friends, invitations, player search, identity, recently met,
blocked, welcome) and its crossplay and friend sync toggles open an overlay of the game's own, for the crossplay
service Bifrost signs in to. It draws with D3DX from the pictures and fonts in `Binaries/Win32/MMOverlay`.

- `CrossplayOverlay_SetDevice(device, width, height)`, __cdecl, takes over the caller's reference to the device. It
  reads some 170 pictures from their files and makes 8 fonts, at the start and again after every device reset, whether
  or not the overlay was ever opened. `CrossplayOverlay_ReleaseDevice` lets all of them go before the reset and expects
  them to be there.
- `0x01ACA1C4` is 1 once the pictures are loaded. Opening, drawing and input return at once while it is 0.
  `0x01ACA1C8` is 1 while the overlay is open.
- `CrossplayOverlay_Close` alone asks for neither and stops the game when the overlay was never set up; the script
  `CloseOverlay` calls it.
- The menus' Social entry needs every agreement signed, and the welcome page needs Spark initialized.
