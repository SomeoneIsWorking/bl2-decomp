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
over an enemy, 3 green over a friend. `CurrentTargetable` is whom it means. Red reaches past the enemy: measured 2026-12-26 on enemies
60 to 80 units wide, about 40 units beside the middle at 2480 units away, 80 at 790 and 110 at 420.

## Where a shot goes

Read 2026-12-26 from `WillowGame.upk` and a running game. A weapon asks `WillowWeapon.GetAdjustedAim(StartFireLoc)` before each shot; it is script and
returns `Instigator.GetAdjustedAimFor(self, StartFireLoc)`, which for a player is the view with the weapon's inaccuracy added. The spread of
a shot's bullets comes after it. A vehicle's weapon has a GetAdjustedAim of its own. The engine makes the call, not script, so the frame is the
function's own and the parameter lies in its locals.

`Weapon.LastFireTime` changes with every shot; the ammunition need not, since a skill can make a shot free.

## Which key does what

`InputDeviceDefinition` objects list each device's buttons and their actions; `InputDevice_Keyboard` has 25 and leaves Alt free. The player's
changes are pairs of names, the key an action has by default and the one it has now: `WillowPlayerInput.KeyRebindings`, and in the profile
(setting 149) the text "default,now,default,now". `WillowPlayerController.ApplyKeyRebinding(text)` with `SetupInputDevices()` puts them into effect,
`SetKeyRebinding` saves them too. An action on a mouse button can so be given a key.

## What is in reach

`WillowPlayerController.CurrentUsableObject` is the switch, chest or person the use button would act on, `CurrentSeenPickupable` and
`CurrentTouchedPickupable` what it would pick up, `ReviveTarget` a friend who is down; all are none otherwise. A gamepad has one button
for use and reload; the keyboard's R only reloads. `WillowPlayerPawn.MyActionSkill` is set only while the skill runs; the level is
`PlayerReplicationInfo.ExpLevel`.

## What is picked up without the button

An item whose definition has `bAutomaticallyPickup` is taken when the player touches it, within `Globals.PlayerInteractionDistance` (350): ammo,
health and money (`Pickups.AmmoDrop_*`, `A_Item.BuffDrink_Healing*`, `A_Item.Currency*`), and not Eridium, shield boosters, gear or mission items.
A box makes its contents when it is opened: `WillowPickup` actors whose `Base` is the box and whose collision is off, so nobody touches them
and they wait for the button. `WillowGlobals.PickupList` has every pickup of a region. `ServerPickupSpecific(pickup)` takes one. Holding the
button also takes what can be taken in bulk within `Globals.PickupRadius` (400) of it. `Inventory.CanBeUsedBy(pawn)` says whether there is room for
it, by the definition's `OnUseConstraints`: for ammo its `Ammo_*_IsFilled` is 0 or there are two players or more, each of whom gets a share, so in
co-op ammo is taken with everyone full. A box's collision is closed on every side when its lid is open: `FastTrace` to what lies in it fails, and `Trace` answers the box.
