# Home directory, file output and the splash

## Home directory

`FUN_00413ce0` builds the directory the game writes to. `-NOHOMEDIR` turns it off. Otherwise it reads
`MyDocumentsSubDirName=Borderlands 2` from `DefaultEngine.ini` and appends it, after `\My Games\`, to
`SHGetFolderPathW(CSIDL_PERSONAL)`. `DirsToCreateAtStartup=` is not in the install's file, so that loop
creates nothing.

Below it the game writes `WillowGame\Config\Willow*.ini` (nine files), `WillowGame\Logs\Launch.log`,
`WillowGame\SaveData\<Steam ID>\profile.bin` and `Binaries\Win32`.

## Opening a file for writing

- The file manager is `DAT_019dffa4`, vtable `0x017d9f00`. Slot `+0xc` (`FUN_0040e210`) opens a file for
  writing through `FUN_0040a4b0`; slot `+0x2c` (`FUN_00409aa0`) makes a directory, with its parents when
  asked.
- The open first makes the whole folder path, from the drive down (`FUN_00401cc0`):
  `GetFileAttributesW` on each component, then `CreateDirectoryW` where it is not a directory. The walk
  fails unless that succeeds or answers `ERROR_ALREADY_EXISTS`, and then no `CreateFileW` is made. A
  directory above the user's profile (the drive's `Users`) must therefore exist.
- The log device (`FUN_004b2380`) opens `Launch.log` through the same slot. `DAT_019e800c`, set by the
  critical-error paths `FUN_004abcd0` and `FUN_004ae5a0`, stops it unless `DAT_01a82d00` is set.

## Splash

`FUN_0068b950` skips the splash only on `-NOSPLASH`. Otherwise it starts `FUN_0068b330` on a thread of its
own, which registers `SplashScreenClass` (procedure `FUN_006800e0`), loads
`WillowGame\Splash\PC\Splash.bmp` with `LoadImageW(LR_LOADFROMFILE)`, creates a `WS_POPUP | WS_BORDER`
window, makes two fonts from `DEFAULT_GUI_FONT` and runs its own message loop. `WM_PAINT` draws the
bitmap with `DrawStateW` and the progress and version text with `TextOutW`.
