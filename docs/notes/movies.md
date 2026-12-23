# Movies

How the game plays, waits for and skips its Bink movies. From `Borderlands2.exe` (Ghidra), the
script in `WillowGame.upk`, `DefaultEngine.ini` and traced runs under the port (its issue 0008).

## The full-screen movie object

One object (`g_FullScreenMovie`, `0x01acafb0`, vtable `0x0167eb00`, made by `FUN_005afa30`) plays every
full-screen movie. The render thread decodes it, one call of `0x00595660` a frame.

| Slot | Function | What it does |
|---|---|---|
| `+0x10` | `FUN_005b0b30` | plays a movie; thiscall, the first argument is the mode |
| `+0x20` | | whether the named movie is playing |

Mode bit `0x400` means never skippable. The play call sets the skippable flag, `[movie+0x64]`, only when
that bit is clear and the movie's name is in `SkippableMovies`.

## Skipping

- `[FullScreenMovie]` in `WillowGame/Config/DefaultEngine.ini` lists `SkippableMovies` and
  `ConfirmSkipMovies`; the second kind asks for a second press (`BinkSkipDelay=0.5`,
  `BinkSkipTimeout=5.0`). `MegaIntro` is in both. The other story movies in `WillowGame/Movies`
  (`Ep03_VanOwenA..C`, `Ep10_AngelEvent`, `Ep10_JackProjector`, `Ep13_Recap`, `Ep16_Mordecai`, `TC_*`,
  `SQ_*`) are in neither.
- The movie's viewport client takes the keys (`FUN_005ab2b0`, vtable `0x0167ea88` slot 5). It skips on the
  release of Escape, LeftMouseButton or XboxTypeS_Back, A or Start, and only while the skippable flag
  is set.
- While the level behind the movie still loads, Escape shows "Loading..." and the movie goes on. After
  that it shows "Press Escape to skip", and a second Escape ends the movie.

## New Game's intro

`MegaIntro.bik` is 9480 frames of 1280x720 at 29.97 a second: 316 s. `MegaIntro.txt` holds its subtitles.

1. `WillowGameInfo.StartNewGame` calls `ClientPlayIntroMovie` on each player controller and then opens the
   level, so the level loads while the movie plays.
2. `WillowPlayerController.ClientPlayIntroMovie` calls `SetLoadingMovieSkipEnabled(false)`, reads profile
   setting 106 ([profile](profile.md)), sets it to 1 and starts the movie as a loading movie. It passes
   `bForceNoSkip` to `ClientPlayBinkMovie`, true when the setting was 0.
3. `execClientPlayBinkMovie` (`FUN_01299d00`) calls the controller's vtable `+0x6d8` (`0x0116deb0`, vtable
   `0x018749b0`), which turns `bForceNoSkip` into mode bit `0x400`. So the intro cannot be skipped on a
   profile's first New Game and can on later ones. Traced: mode `0x400` with setting 106 at 0, mode
   `0` with it at 1.
4. `CharacterSelectionReduxGFxMovie.Start` calls `CheckIntroMovieComplete`, which repeats every 0.1 s while
   `IsBinkMoviePlaying` (`FUN_01298dd0`, then `FUN_01167560`) is true. The game therefore waits for the
   movie's last frame, not for the level.

## Waiting for the GPU

A loop at `0x00ef7cf1..0x00ef7d37` calls `IDirect3DQuery9::GetData` with `D3DGETDATA_FLUSH` on an event
query until the GPU is done, or for 0.5 s (`0x0166bf08`). It spins.

## Codec

`bink2w32.dll` asks CPUID for SSE2 (`FUN_1002ed30`). Without it Bink 2 does not decode video
(`FUN_10006310`, `FUN_1002c360`). The logo movies are Bink 1; `Attract_4K.bik` and the story movies are
Bink 2.
