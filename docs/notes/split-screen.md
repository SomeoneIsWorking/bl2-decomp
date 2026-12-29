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
