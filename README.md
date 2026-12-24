# Alive (PS1): English translation (v1.0)

English fan translation patch for **Alive** (General Entertainment, PlayStation, 1998, `SLPS-01527`, 3 discs), a live-action film adventure. The translation was made with AI (Claude).

This repository holds patches, the translated text and the build tools. It contains no discs or game files; you need your own copy of the Japanese discs.

## What is translated
- **Films:** 778 timed English subtitles, including the staff roll. Japanese messages shown only in the picture are in [square brackets]. Picture and sound are unchanged.
- **PDA:** calls and reply choices, news articles and photos, items, maps, ID cards and saving.
- **Both hacking games**, with their help pages.
- **System screens:** disc change, memory card and Theater Mode.
- The logo and title menu were already in English. The ending music has no lyrics.

## Applying the patch
Download `Alive_EN_v1.0_Patch.zip` from the [Releases page](https://github.com/jadekitten/alive-psx-en/releases/latest) and unpack it. Patch all three discs.

**Easy way (Windows, from `.chd` or `.bin`):** put `xdelta3.exe` (and `chdman.exe` for `.chd` files) next to `apply.ps1`, then run this in PowerShell with the folder that holds your Japanese discs:

```powershell
.\apply.ps1 -Source "D:\games\Alive"
```

It checks every disc before and after patching and does not change your originals.

**By hand**, for each disc:

```sh
chdman extractcd -i "Alive (Japan) (Disc 1).chd" -o jp1.cue -ob jp1.bin
xdelta3 -d -s jp1.bin "Alive (English) (Disc 1).xdelta" "Alive (English) (Disc 1).bin"
```

Keep the `.cue` and `.m3u` files next to the patched `.bin` files and open `Alive (English).m3u`.

| Image (one MODE2/2352 track) | Size | SHA-256 |
|---|---|---|
| Japanese disc 1 | 726,314,064 | `83209700f430f49cbaa2c1918aa33e4ff826b8cca0e7a5325c5362a7b4806297` |
| Japanese disc 2 | 722,473,248 | `6d781d27fb29eabdb4b6a709eb07081445158d37cdab909178c3cafa713e3ac4` |
| Japanese disc 3 | 722,242,752 | `d04a9c906003875af78047f7877b5473fe77275174ef5257623b04819af95803` |
| English disc 1 | 730,848,720 | `ff81e4d17e951fd211c033190a08099bdc770606f0713db00b3388c49132e12b` |
| English disc 2 | 727,007,904 | `715975856b1fc67afaf49fc224043afcb7c97cd1b5246a2dc147ae34da308607` |
| English disc 3 | 726,777,408 | `eefeaacdc54d8b340c5a9d177cb0aa15a17571c56046b2d28099f0bbf6750b6c` |

## Hidden developer mode
Hold **L1 + R2 + Start + Select** from power-on until the opening film starts (about 15-20 seconds), or use the GameShark code `800FB8CC 0001`. **Select** then leaves a film early and offers a Theater Mode save. See [Debug codes.txt](Debug%20codes.txt).

## Testing and known limits
- Tested in an emulator: all three discs start, disc changes, every subtitle line, calls, news, items, saving, loading as far as the "Loaded" message, Theater Mode, and starting and playing both hacking games.
- Scenes were reached by jumping to them. The game has not been played from start to finish, the hacking games were not played to their end, and it has not been tested on a real console.
- When the game asks for another disc, wait about two seconds before you change it. An instant swap in an emulator may not be noticed.
- Speech was transcribed with computer help. One muffled word (`MOV_16`, about 2:59) could not be made out and has no subtitle.
- Names in the credits, and some blurred text inside the films (such as ID MF72-D6309 and Ryou Urata), are best readings.
- Two ID cards give January 1, 2003 as a date of death in Japanese, but the dialogue and story need January 11. The English cards say January 11.
- The MANUAL film shows the Japanese PDA screens as they were filmed. Its speech is subtitled.

## Building from source
`text/` holds the translation, `src/eng.c` the subtitle engine, and `tools/` the build scripts. Building on Windows gives exactly the English discs listed above.

You need Python 3.12 with `numpy pillow opencv-python scipy llvmlite==0.44.0`, LLVM Clang (set `CLANG` if it is not in `C:\Program Files\LLVM`), and the standard Windows fonts. Put the Japanese images in `orig/` as `disc1.bin`, `disc2.bin` and `disc3.bin`, then:

```powershell
$env:PYTHONUTF8 = "1"; New-Item -ItemType Directory -Force build\files, build\disc | Out-Null
python tools/extract.py
foreach ($t in "mknews", "mkmisc", "mkacc", "mkgame", "mkidata") { python "tools/$t.py" }
python tools/build.py
```

The discs are written to `English/`.
