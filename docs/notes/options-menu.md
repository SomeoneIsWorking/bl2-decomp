# Options menu

Read 2026-12-23 from the exe and `WillowGame.upk`, with the values of a running game.

A page is a `WillowScrollingListDataProvider...Options` object. `Populate(TheList)` adds its rows in order;
`HandleSliderChange`, `HandleSpinnerChange` and `HandleClick` get the row's number (`EventID`) back.

| row's number | what it changes |
|---|---|
| a profile setting's (`WPS_...`) | the profile, `profile.bin` (`AddProfileSettingListItem`) |
| 1000 and up | `WillowSystemSettings.SystemOptions[EventID - 1000]` (`AddSystemSettingListItem`) |
| 5000, 5001 on the video page | the Resolution and Window Mode pages, each a spinner and APPLY CHANGES |

- `AddProfileSettingListItem` asks the profile for the value first: a slider's by `GetProfileSettingValueInt`, a
  spinner's by `GetProfileSettingValueId`. A slider's change goes to `SetProfileSettingValueInt(EventID, value)`.
- A list tells its page of a change from `OnSliderValueChange` or `OnSpinnerValueChange(EntryIndex, NewChoiceIndex,
  NewChoiceValue)`, `IndexToEventId[EntryIndex]` being the row's number; both go through `UObject_RunFunction`. The page drops a
  spinner's change when the profile knows no such setting.
- A caption that starts with `$` names a line of the localization files; any other text shows as it is.
- The controller page, on Windows: 2, 154, 155, 156 (invert), 102 and 103 (`ControllerSensitivityX` and `Y`, 1 to 10),
  113 (aim assist), 128 (per-shot rumble), then the button presets.

## Resolution and window mode

`LoadSystemSettings` (native, `WillowSystemSettings_LoadSystemSettings`) fills `SystemOptions` each time an options page
opens. Without `bSkipResolutionUpdate` it first makes option 0, `Resolution`:

1. the Direct3D adapter's modes, smallest first, less those under 640x480 worth of pixels, as `WxH`;
2. the choice, set **only when the current size is one of them**. Otherwise the choice keeps the value it had, and
   past the end of the list the spinner shows "undefined". A window, a scaled desktop and a size from the command line
   all give a size no mode has.

Option 7, `Fullscreen`: 0 full screen, 1 windowed, 2 windowed full screen, from `g_Fullscreen` and
`g_WindowedFullscreen`.

`UpdateResolution` applies what is queued:

- a resolution: the console's `SetRes WxHm` (m: `f` full screen, `w` window, `z` windowed full screen), a dialog that
  goes back after 15 s, and on Yes `SCALE SET ResX`, `ResY` and `Fullscreen`, in that order, each set and saved by `SystemSettings_ConsoleCommand`;
- a window mode: `SetRes` and `SCALE SET Fullscreen` and `WindowedFullscreen` at once, without a dialog.

`SetRes` ends in `GameWindow_Resize(width, height, full screen, windowed full screen, x, y)`:

- full screen: the size becomes the adapter mode nearest to it (`RenderDevice_SnapToDisplayMode`);
- windowed: a window larger than the screen (`g_VirtualScreen`, or `g_WorkArea`) is shrunk, and the picture's sides rounded down to
  8 pixels while the window keeps its size. The screen's size is read once, at start;
- windowed full screen: a borderless window of the screen's size, `ResX=` and `ResY=` on the command line first.

At start `ResX=`, `ResY=`, `WINDOWED`, `FULLSCREEN` and `WINDOWEDFULLSCREEN` on the command line replace the saved values.

Before the size changes (`Viewport_Update`), and once more as the drawing thread stops for it (`RenderingThread_Stop`), the game waits
until every texture on order has come (`Streaming_WaitForAll`): after a level load that is about a gigabyte. The streamed textures are in
Direct3D's managed pool, which a device reset leaves alone.

## The controller page's customise mode

`WillowScrollingListDataProviderGamepadOptions.Populate` puts the cursor on row 7 while buttons are being swapped. Counted
from 0 that is Per-Shot Vibration, not the preset row it was opened from (row 8).

## The frame rate

`SystemOptions[8]` is `VSync` (`-vsync` on the command line sets it for the run); `SystemOptions[13]`, `FramerateLocking`, holds a place in its list: smoothed, 30, 50, 60, 72, 120, none. A change is the console's
`SCALE SET FramerateLocking N`. `GameEngine_GetMaxTickRate` turns it into a limit each frame, 0 for none; a number after
`fps=` on the command line, read once into `g_FpsArgument`, goes before it.

## The first video settings

At the start `appDetectCompatibilityLevel(int levels[3])` (cdecl, returns `levels`) rates the computer 0 to 5: composite, processor,
graphics. The levels of `[AppCompat]` in `WillowEngine.ini` (`CompatLevelComposite`, `CPU`, `GPU`) are the saved ones. They are only
logged: the new rating is applied, saved and logged as "Writing new compatibility level to ini" just when `g_NoSavedSystemSettings` is
set, which it is at a first start. `-CompatScale=N` applies level N without saving it.

Applying clamps each level to 1..5 and takes the video settings of `[AppCompatBucketN]` in `DefaultCompat.ini`. A graphics card is
looked up by vendor and device in `[AppCompatGPU-0x....]`; one that is not listed is rated by its memory and shader version, and a
memory of 0 gives 0. So a card newer than the list can get bucket 1: no ambient occlusion, bloom, lens flares, dynamic decals, depth
of field, FXAA or anisotropic filtering, and half the foliage distance.
