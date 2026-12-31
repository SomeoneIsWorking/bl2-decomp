# Split screen

Read 2026-12-25 from the exe, `Engine.upk`, `WillowGame.upk` and `OnlineSubsystemSteamworks.upk`, and tried in a running
game. The PC version holds the consoles' mode complete, for two players.

## The switch

`g_PcSplitscreenEnabled` (0x01AD0BF0) is all that keeps it off: `WillowGameViewportClient.IsPCSplitscreenEnabled` and
`SetPCSplitscreenEnabled` are its only users, and `PlatformSupportsSplitscreen` the one script that asks. With 1 in it the
main menu's second line of players reads "Press ... to join!".

## Joining and leaving

- A controller is a player's number: XInput user N is controller N, and the keyboard and mouse are controller 0, as XInput
  user 0 is. A key of a controller without a player reaches the menu that is open: `FrontendGFxMovie.DefaultHandleInputKey`
  runs `HandleSplitscreenJoinAttempt` as A or Start comes up; the pause menu keeps Start for itself. In play Start shows "wants to play! Press ... for splitscreen players!",
  and the first player's pause menu takes the join.
- All input goes through two methods of the viewport client, `WillowGameViewportClient_InputKey` (viewport, controller, key's name, event,
  amount, whether a gamepad's) and `WillowGameViewportClient_InputAxis` (viewport, controller, axis' name, amount, seconds, whether a
  gamepad's). The keyboard and the mouse come with controller 0; with 1 in its place they play for the second player.
- `HandleSplitscreenJoinAttempt` asks the online service whether the player is signed in and opens its sign-in page when
  not. The Steam service has no such page, so `bSplitJoinInProgress` stays set and nothing more happens.
- The poll (`Viewport_PollGamepads`) asks XInput only for users whose record in `g_Gamepads` says connected, and the game
  sets that of one absent user every few seconds to look again: the first press on a new gamepad can go unheard.
- `PlayerInput.bUsingGamepad` is each player's own, copied from the one `g_GamepadInUse`; menus and prompts follow it.
- Leaving writes the player's profile and waits for the service to say so (`SplitscreenHelper`).

## The Steam service serves one player

`OnlineSubsystemSteamworks` knows controller `signedInPlayer` alone:

| function | for another controller |
|---|---|
| `GetLoginStatus` | signed out |
| `ReadProfileSettings`, `WriteProfileSettings` | refused; both are done when they return, on `cachedProfile` and one file |
| `AddWriteProfileSettingsCompleteDelegate`, `ClearWriteProfileSettingsCompleteDelegate` (script) | nothing: they start with `if (LocalUserNum == 0)`, so whoever waits for controller 1's written profile waits for ever |

The saves need no such care: both players choose from the same folder.

## The picture

`WillowGameViewportClient.UpdateSplitscreenConfiguration` lays the two views one above the other, or side by side when the
first player's `bPreferVerticalSplit` is set and the screen is wide. `SetSplitDirectionFromProfile` sets that from the
profile's setting 147 (`WPS_SplitDirection`: 0 horizontal, 1 vertical). The video page's `Populate` adds its row,
SPLITSCREEN ORIENTATION, on consoles only; the texts, the setting and `UpdateRealtimeSetting`'s answer to a change are all
in the PC version.

The status menu opens in its player's own half; the pause menu, the main menu and dialogs span the screen, with P1 and P2
in their prompts.

The display in play has a layout of its own for each split. Each tick `WillowHUDGFxMovie_UpdateCachedViewportInfo` asks the viewport
client for the split and says whether it changed since; the main frame is then set anew by `HudMovie.split`, after
`WillowHUDGFxMovie_UpdateSplitRegion` has worked out the part of the screen for it. The layout for two side by side fits a
picture of 960x1080 that way, which the wide and the narrow layout are cut off in.

## What belongs to the one current world

Read and tried 2026-12-30, with two worlds held at once.

- All movies tick together, after the worlds (`GFxEngine_Tick`), and are drawn once per frame: `GFxEngine_DrawMovies` returns at once while
  the viewport client says that more is to be drawn. A movie's scripts ask the current world who is around, in `GFxMoviePlayer_Tick` and
  as it starts, advances and is set up.
- `WillowGameEngine_eventPauseForLevelLoad` pauses the current world twice for a journey: before it, and as the map is about to be committed.
- A path mesh enters the current world's list when it is made (`NavMeshWorld_Add`) and leaves the current world's when it is destroyed
  (`NavMesh_BeginDestroy`), not the list of the world it is in.
- Level streaming (`World_UpdateLevelStreaming`) looks at the players of the engine's whole list, not at those in its world.
- What refers to a level that goes is cleared by the collector only for objects marked as being destroyed; streaming marks them so,
  a change of map does not need to, as nothing else stays.
- It also takes the levels out of a world without a player's controller, and a world being taken down then puts them back.
- A movie keeps its player as a place in the engine's list (`GFxMoviePlayer.owner`), so it is another's when the list is shortened.
- Each world has a `WillowWorldSoundManager` with a sound component for its music; the states that steer the music
  (`AkAudioDevice_SetState`) are the whole sound engine's.
- A map load flushes the audio device, which gives the sound components of the scene it is told, or of all, back to a shared pool.
- `UObject_RunFunction` reads and writes `UFunction.parametersSize` bytes at the caller's parameters, results and optional ones included.
- It returns without running a function that has a `UFunction.nativeIndex` (`Actor.Trace`, `Actor.FastTrace`), leaving the results as they were.
- What runs by the behavior graphs is kept by each world's `BehaviorKernel` (at 0xC0 of the `WillowGlobals` at 0x144 of the world), which
  numbers it from 0. The graphs are shared content, and their `BehaviorSequenceEnableByMission` and like objects keep a list of (number,
  sequence) at 0x3C, with the generation it is from at 0x40: a list of an older generation is emptied when next added to, and every
  new kernel starts a generation (`BehaviorKernel_Start`). With two worlds the older one's entries are gone as the second is made, and
  the numbers of either mean something else in the other. `MissionTracker.InitializeWorldMissionState` goes through the lists.

## What a host sends its guests

Read and tried 2026-12-31, two copies on one PC.

- `WillowGameInfo.InitiateTravel` asks `CheckMapChangeConditions` first: nobody travels while any other player has a menu open, is down, saves, duels or
  is in the lobby. The one who asks is left out of the first of these.
- A guest is sent the actors of a level only while the name of its world's package, as it told at 0x4FE4 of the connection, is that of the host's.
  Renaming the host's package cuts the guest off from everything new.
- Every package loaded is told to every net driver there is (`NetDriver_PackageLoaded`), and by those to their guests, who load it too. Content
  is stored in the levels that use it: a package told with a level as its file (`Package.inside`) has the guest load that whole level.
