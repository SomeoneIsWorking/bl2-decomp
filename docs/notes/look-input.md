# Look input

Read 2026-12-23 from the exe, `Engine.upk` and `WillowGame.upk`, with the values of a running game.

Each frame `PlayerInput.PlayerInput` runs, in order:

1. `WillowPlayerInput.PreProcessInput`: `ProcessDeviceLookAxes(DeltaTime, GetFOVAngle(), DefaultFOV, IsZoomed())`, native
   (`WillowPlayerInput_ProcessDeviceLookAxes`).
2. The scale `sqrt(ln(FOV) / ln(DefaultFOV))` (`bEnableFOVScaling`), which `PlayerInput_PostAdjustInput` puts on
   `aTurn` and `aLookUp` before it adds the mouse to them. At a scope's 20 degrees of 70 it is 0.84.

## `ProcessDeviceLookAxes`

For each stick of the device's `InputDeviceDefinition` (the controller's is `RightX`, `RightY`), with s its
`LookAxisDefinition`:

| | rate on the axis |
|---|---|
| not zoomed | (s.Speed + acceleration) x sensitivity |
| zoomed | s.ZoomSpeed x FOV / DefaultFOV x sensitivity |

- Zoomed, the mouse (`aMouseX`, `aMouseY`) is scaled by FOV / DefaultFOV too.
- The acceleration is there with View Acceleration on, only while the stick is near the edge, where
  (x / its `AccelThreshold`)^4 + (y / its own)^4 reaches 1. It grows by `AccelRate` a second
  up to `AccelSpeed`, after `AccelWarmup`, and starts again when the axis changes sign.
- Not zoomed, the vertical axis takes the horizontal one's `Speed`.
- `LookAxis_Turn`: Speed 0.5, ZoomSpeed 0.4, AccelThreshold 0.8, AccelRate 1.2, AccelSpeed 1.5, AccelWarmup 0.
  `LookAxis_LookUp`: 0.25, 0.2, 0.8, 1.0, 0.8, 0.

So a stick held at the edge turns at 2.0 from the hip and at 0.4 x FOV / DefaultFOV zoomed: against what is on
the screen, a fifth of the speed, at any sensitivity.

## Mouse or gamepad

`g_GamepadInUse` is set by the poll of the gamepads once one of them does something, and cleared when none is connected.
`WillowPlayerInput_UpdateUsingGamepad` copies it to `PlayerInput.bUsingGamepad`, though not every
frame: before the player's first press in a level it was not seen to run. The menus and the prompts follow that flag:
with it set, menus drop the mouse and the prompts name a controller's buttons.

In a menu the mouse's motion comes from DirectInput, and only says that the pointer moved: the place is the Windows cursor's in the
window (`Viewport_GetMousePos` `0x00F1ADF0`, `GetMouseX` `0x00F1ACF0`, `GetMouseY` `0x00F1AD70`), which must move by itself. Those three scale from the desktop's size to the
picture's in windowed full screen alone; in full screen the game counts on the display having taken the picture's size.

## The crosshair's colour

`WillowHUDGFxMovie.DesiredCrosshairColor` (`myHUD.HUDMovie` of the PlayerController) is an `ECrosshairColor`: 0 none, 1 white, 2 red
over an enemy, 3 green over a friend.

## What is in reach

`WillowPlayerController.CurrentUsableObject` is the switch, chest or person the use button would act on, `CurrentSeenPickupable` and
`CurrentTouchedPickupable` what it would pick up, `ReviveTarget` a friend who is down; all are none otherwise. A gamepad has one button
for use and reload; the keyboard's R only reloads. `WillowPlayerPawn.MyActionSkill` is set only while the skill runs; the level is
`PlayerReplicationInfo.ExpLevel`.
