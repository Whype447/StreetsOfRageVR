<p align="center"><img src="docs/icon.png" width="200" alt="Streets of Rage VR"></p>

# Streets of Rage VR

Play the first Mega Drive *Streets of Rage* in VR: walk its streets in first person and punch with your own hands. The original game runs underneath, and the mod draws its world in 3D around you.

> **This is an unofficial fan mod.** It is not made by, connected with or approved by Sega. **The game is not included**: you need your own copy of the game file. Free, and not for sale.

| First person | From across the street |
|---|---|
| ![First person view](docs/first-person.jpg) | ![Third person view](docs/third-person.jpg) |

- [What you get](#what-you-get)
- [Requirements](#requirements)
- [Install](#install): [Windows](#windows) · [Linux](#linux-pc) · [Steam Frame without a PC](#steam-frame-without-a-pc) · [Quest without a PC](#quest-without-a-pc)
- [Headsets](#headsets)
- [Controls](#controls)
- [Settings and views](#settings-and-views)
- [If something goes wrong](#if-something-goes-wrong)
- [Building from source](#building-from-source)
- [Credits and licences](#credits-and-licences)

## What you get

- All eight rounds with 3D scenery: streets, beachfront, bridge, ship, factory, lift and palace.
- Three views, changed with a click of the right stick: first person, 3D from across the street, and a big theatre screen with a small living model of the street on a table.
- Real punches with motion controls, or an Xbox controller if you prefer.
- Smooth or snap turning, teleport, a vignette, and an enemy map on your wrist or under the health bar.
- Progress saved at each new round, and a Cheats page you unlock by finishing the game on Normal or harder.
- A flat screen mode for playing without a headset.

One player only for now.

**Playable on Quest 3 and Steam Frame**, streaming from a Windows PC: earlier builds were played on both. The 1.0 downloads are the first that need nothing installed, and that new package hasn't been tried on a real PC or headset yet, so 1.0 is marked as a pre-release. Other headsets [should work](#headsets) but are untested.

## Requirements

**The game file.** Only this version works:

| | |
|---|---|
| Name | `Streets of Rage (World) (En,Ja) (Rev A).md` |
| Size | 524,288 bytes (512 KB) |
| CRC32 | `4052E845` |
| MD5 | `59a3b22a1899461dceba50d1ade88d3a` |
| SHA-1 | `731cdf182fe647e4977477ba4dd2e2b46b9b878a` |

Your file may have another name, and may end in `.md`, `.bin` or `.gen`, or be inside a `.zip`. What counts is that it is this version. The mod checks it, tells you if it is a different one, and never changes your file. Please don't ask for the game here.

**The rest**

| | Windows | Linux PC | Steam Frame without a PC |
|---|---|---|---|
| System | 64-bit Windows 10 or 11 | 64-bit x86, glibc 2.33 or newer, X11 or XWayland | the headset's own SteamOS |
| VR software | SteamVR, Virtual Desktop or Meta Horizon Link | SteamVR or Monado | built in |
| Graphics | a card and driver with OpenGL 3.0 | the same | built in |

There is nothing else to install. Python and the other parts come inside the download.

## Install

Get the file for your system from the [Releases page](https://github.com/Whype447/StreetsOfRageVR/releases). `sha256sums.txt` there lets you check that a download is complete.

### Windows

1. Download `Streets-of-Rage-VR-1.0-Windows.zip`, right-click it and choose **Extract All**. Don't start the mod from inside the zip.
2. Put your game file in the extracted folder. If you skip this, the mod asks for the file and copies it there.
3. Start your headset's PC software, then double-click **Streets of Rage VR**.

To play without a headset, double-click **Streets of Rage VR (flat screen)**.

Windows may say **"Windows protected your PC"** the first time, because the mod has no paid signature. Choose **More info**, then **Run anyway**.

### Linux PC

1. Download `Streets-of-Rage-VR-1.0-Linux.tar.gz` and extract it.
2. Put your game file in the extracted folder.
3. Start SteamVR, then run `streets-of-rage-vr.sh`. Add `--flat` to play without a headset.

Run `add-to-applications-menu.sh` once if you want the mod, with its icon, in your applications menu.

### Steam Frame without a PC

**Experimental: nobody has tried this on a real headset yet.** It may stutter or not start. Playing from a Windows PC over Steam Link uses the Windows version instead.

1. On the headset, open the dashboard, choose **+** (Launch Program), then **Desktop**.
2. Copy `Streets-of-Rage-VR-1.0-Steam-Frame.tar.gz` and your game file onto the headset. Extract the download in your home folder and put the game file in the extracted folder.
3. Run `add-to-applications-menu.sh` once. In the applications menu, right-click **Streets of Rage VR** and choose **Add to Steam**.
4. Start it from the Non-Steam part of your library.

If it stutters, set **Lighting** to **LOW** in the pause menu.

### Quest without a PC

**Not available yet.** There is no APK to install. For now, a Quest needs a PC, over Virtual Desktop, Steam Link or Meta Horizon Link.

### Updating

Extract the new version over the old one. Or copy the `saves` folder and your game file into the new folder.

## Headsets

Start the PC software before the mod. Where the table says SteamVR, make sure that SteamVR is also the current OpenXR runtime: **SteamVR > Settings > OpenXR**.

| Headset | How to connect | Status |
|---|---|---|
| Quest 3, Steam Frame | streaming from a Windows PC | Earlier builds were played. This packaged version hasn't been yet |
| Quest 2, 3S, Pro | Virtual Desktop, Steam Link or Meta Horizon Link | Should work |
| Rift, Rift S | Meta Horizon Link app, or SteamVR | Should work |
| Valve Index, HTC Vive family | SteamVR | Should work |
| Bigscreen Beyond | SteamVR, with Index or Vive controllers | Should work |
| Pico Neo 3, 4, 4 Ultra | Virtual Desktop, or Pico Connect with SteamVR | Should work |
| PS VR2 | Sony's PC adapter and SteamVR | Should work |
| Pimax | SteamVR, not Pimax's own OpenXR | Should work |
| HP Reverb, Windows Mixed Reality | SteamVR, on Windows versions that still have Mixed Reality | Should work |

**"Should work"** means that the headset's software supports what the mod uses, but nobody has tried it. Reports are welcome.

**What has been tested:** the Windows version was started and run on the flat screen under Wine, not on a real Windows PC. The Linux version ran with a simulated headset. For the standalone Steam Frame version, only the emulator and its Python were tested, not the graphics or VR.

## Controls

### VR controllers

| | Quest, Rift, Pico, HP Reverb, Vive Cosmos and Focus 3 | Steam Frame | Valve Index | PS VR2 |
|---|---|---|---|---|
| Punch | punch, or trigger | punch, or trigger | punch, or trigger | punch, or R2 / L2 |
| Walk where you look | left stick | left stick | left stick | left stick |
| Turn | right stick left/right | right stick left/right | right stick left/right | right stick left/right |
| Turn right around | right stick back | right stick back | right stick back | right stick back |
| Jump | A | A | right A | Cross |
| Special (police car) | B | B | right B | Circle |
| Pause menu | left menu button, or Y | left View, or right Menu | left B or A | Triangle |
| Next view | click right stick | click right stick | click right stick | click right stick (R3) |
| Re-centre your view | click left stick | click left stick | click left stick | click left stick (L3) |

Pimax controllers are expected to follow the PS VR2 column by position: the lower and upper right-hand buttons jump and do the special, and the upper left-hand button pauses. The PS VR2 and Pimax layouts are untested.

| | HTC Vive wands | Older Windows Mixed Reality |
|---|---|---|
| Punch | punch, or trigger | punch, or trigger |
| Walk / turn | left / right touch pad | left / right stick |
| Jump | squeeze right grip | squeeze right grip |
| Special | squeeze left grip | squeeze left grip |
| Pause menu | left menu button | left menu button |
| Next view | right menu button | click right stick |
| Re-centre your view | click left touch pad | click left stick |

SteamVR lets you change the buttons: **Settings > Controllers > Manage controller bindings**.

### Xbox controller

It works with every headset and on the flat screen. With a headset, choose **Play with: Controller** in the pause menu.

| | |
|---|---|
| Walk | left stick or D-pad |
| Turn or look | right stick |
| Punch | X or a trigger |
| Jump | A |
| Special | B |
| Pause menu | Start |
| Next view | click right stick |
| Re-centre your view | click left stick, or Back |

### Keyboard and mouse (flat screen)

| | |
|---|---|
| Walk | W A S D or arrow keys |
| Look | mouse |
| Punch | left or right mouse button |
| Jump | Space |
| Special | E |
| Turn around | Q |
| First or third person | V |
| Start, pause menu | Enter |
| Pause menu, or quit from the title screens | Esc |

## Settings and views

The pause menu holds the VR settings: view, turning, teleport, punch hitbox, enemy map, zoom, lighting, vignette and passthrough. The `README.txt` in each download explains every line, and lists the values you can tune by hand. Passthrough hasn't been tested.

Settings and your saved round are kept in the `saves` folder next to the program.

## If something goes wrong

- **"The headset could not be started"**: check that the headset is on and its PC software is running, then choose **Try again**.
- **"The rest of the mod is missing"**: it was started from inside the zip. Extract it first.
- **It says my game file is another version**: compare it with the table under [Requirements](#requirements).
- **Anything else**: open an [issue](https://github.com/Whype447/StreetsOfRageVR/issues) with your headset, how it is connected, and the file `saves/log.txt`. That log can include the folder path, which often has your user name in it, so check it first. Never attach the game file.

## Building from source

| Folder | What is in it |
|---|---|
| `mod/` | The mod itself, in Python: `game.py` runs the game and reads what happens in it, `render.py` draws, `vr.py` is the headset part, `sor1_3d.py` starts it. `light/` holds precomputed lighting |
| `packaging/` | The start-up program, icon, player's README and build scripts |
| `docs/` | Pictures for this page |

The packages are built on Linux with Python 3.13, git, make, curl, gcc, mingw-w64 and the aarch64 Linux gcc and g++:

```sh
sh packaging/get_parts.sh /tmp/parts                 # fetches Python and the libraries, builds the emulator core
python3 packaging/build.py mod /tmp/parts /tmp/out   # makes all three packages; add windows, linux or frame for one
```

Prefer that over starting the source by hand on Windows: the headset library `pyopenxr` 1.1.6501 needs a small change there, which the build makes.

What changed in each build is in [CHANGES.txt](packaging/CHANGES.txt).

## Credits and licences

- *Streets of Rage* and its characters belong to **Sega**. No game file is in this repository or its downloads. The screenshots show the game running in the mod.
- The emulator core is [Genesis Plus GX](https://github.com/libretro/Genesis-Plus-GX) by Charles MacDonald and Eke-Eke. Its licence allows sharing it but **not selling it or using it commercially**.
- The other parts are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- The mod's own code is under the [MIT licence](LICENSE).
