# Flash movies

Read 2026-12-24 from the exe and the movies in `WillowGame.upk` and `Startup.upk`.

- A menu, the HUD and a dialog are each a `SwfMovie` object holding a Flash file: signature `CFX`, packed with zlib from byte 8 on.
- `MovieFile_Construct(path, data, size)` (`0x00E7C4F0`), `__thiscall`, makes the file the player reads a movie from, called from one place, which finds
  the object. The file keeps the data's address and copies nothing.
- The stage is 1280x720 and is fitted to the screen's height; what lies beyond its sides still shows on a wider screen.
- Main menu, pause menu, options, character selection, item inspection and the HUD have a second, narrow layout (frames `4x3` and
  `4_3`). `WillowGameViewportClient_IsWidescreen` (`0x012888A0`), through the vtable only, chooses: wide where the width is over 1.5
  times the height, asked again each tick. The wide layout needs 16:10; at 1.52:1 it is cut off at both sides. The narrow answer also
  lays split screen one above the other.
- The dark backdrops are plain rectangles: `UI_Popup_DialogBox.DialogBox` has one of exactly the stage's size at 55% opacity,
  `UI_FrontEnd_TitleMenusClik.TitleMenusClik` one 1520 wide.
- A dialog is `GFxUIManager.ShowDialog()` of a PlayerController, then `SetText`, `AppendButton` for each, `ApplyLayout`. `DialogResult` is the
  tag of the button chosen, or `CancelButtonTag`; the box closes with it.
- `g_MoviePlayer` lists the open ones. Main menu, options, pause menu and dialogs take input; the HUD does not, and nothing is open
  through the logos and loading. The replicated `bGFxMenuOpen` flag misses the options pages.
  The main and the pause menu stay in the list, taking input, under the pages opened from them. `WPCOwner` of a movie is the player whose it is.

## The gameplay page's toggles

`WPS_CrouchToggle` (134) and `ZoomToggle` (135) set `WillowPlayerController.bCrouchToggle` and `bZoomToggle`. The crouch button's
script (`WillowPlayerInput.DuckPressed`) follows the first for keys and gamepads alike.
