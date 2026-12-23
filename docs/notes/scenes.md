# In-engine scenes

Read 2026-12-23 from `WillowGame.upk`, the level packages and a running game.

A character's introduction, and every cutscene the engine draws itself, is a Matinee (`SeqAct_Interp`) with a camera track
(`InterpTrackDirector`), its length in its `InterpData`. While it plays:

- `PlayerController.ControllingDirTrackInst` is the camera track that holds the player's view: the track sits in its group,
  the group in the `SeqAct_Interp`;
- the player controller is in cinematic mode (`bCinematicMode`), its controls off;
- `SeqAct_Interp_Step(seconds)` runs once a frame for each scene that plays, moves `Position` on, fires the events it
  passes, and at the end the scene's Completed output, from which the level goes on.

The voices, the title card and what the characters do run beside the scene, started by its events or by the level.

## The game's own skip

`WillowPlayerController.SkipMatinee` jumps the scene that holds the view to its end, but only one marked `bIsSkippable`, and
no key in the shipped configuration calls it. In the packages searched (the main game's `_Dynamic`, `_Combat`, `_P`, `_Mission*`,
`_Boss*` and `_Intro*`, and all of the DLC's), the marked ones in the main game are the five-second challenge scenes of
Southern Shelf and Cove; no introduction is.
`DefaultEngine.ini`'s `bCinematicAutoSkip` and `CinematicAutoSkipDelay`, and the console's `CinematicAutoSkip`, are not
examined.

## Where they are

By the level designers' own comments ("Title Card - ..."):

| level | scenes, seconds |
|---|---|
| Windshear Waste (`Glacial`) | Claptrap with Knuckle Dragger 12, Knuckle Dragger 10 |
| Southern Shelf | Flynt 16, Hammerlock 12, Boom and Bewm 10 |
| `Dam` | Roland 29 |
| `IceCanyon` | Lilith 13 |
| `TundraExpress` | Mordecai 27, Tiny Tina 12 |
| `Interlude` | Ellie |
| `Grass_Cliffs`, `PandoraPark`, `Boss_Cliffs` | Brick 12, Bloodwing 16, BNK-3R 13 |
| `VOGChamber` | Angel 19, Roland's death 55 |

The DLCs' cards and cutscenes are made the same way.

## Starting one by hand

A level starts its scenes from Kismet, often by a remote event that the console's `remoteevent NAME` also fires: in Windshear
Waste `remoteevent debugknuckledragger2` plays Knuckle Dragger's introduction from anywhere in the level.
