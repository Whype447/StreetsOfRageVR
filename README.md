<p align="center"><img src="docs/heroes-in-vr.jpg" width="100%" alt="Streets of Rage cover art, with Axel in a Quest 3, Adam in a Steam Frame and Blaze in a Bigscreen Beyond 2"></p>

# Streets of Rage VR

Play the first Mega Drive *Streets of Rage* in VR: walk its streets in first person and punch with your own hands. The original game runs underneath, and the mod draws its world in 3D around you.

> **This is an unofficial fan mod.** It is not made by, connected with or approved by Sega. **The game is not included**: you need your own copy of the game file. Free, and not for sale.

**The three views, at the same moment in round 1**

| First person | 3D VR | Theatre + table |
|---|---|---|
| ![First person view of round 1](docs/round1-first-person.jpg) | ![3D VR view of round 1, from across the street](docs/round1-3d-vr.jpg) | ![Theatre screen with a tabletop model of round 1](docs/round1-theatre-tabletop.jpg) |

**More rounds, in first person**

| Round 3: beachfront | Round 4: bridge | Round 6: factory |
|---|---|---|
| ![Round 3, the beachfront in the rain](docs/round3-beach.jpg) | ![Round 4, the bridge](docs/round4-bridge.jpg) | ![Round 6, the factory](docs/round6-factory.jpg) |

- [What you get](#what-you-get)
- [Requirements](#requirements)
- [Install](#install): [Windows](#windows) · [Linux](#linux-pc) · [Steam Frame without a PC](#steam-frame-without-a-pc) · [Quest without a PC](#quest-without-a-pc)
- [Headsets](#headsets)
- [Controls](#controls)
- [Views](#views)
- [Pause menu](#pause-menu)
- [If something goes wrong](#if-something-goes-wrong)
- [Building from source](#building-from-source)
- [Credits and licences](#credits-and-licences)

## What you get

- All eight rounds with 3D scenery: streets, beachfront, bridge, ship, factory, lift and palace.
- Three views, changed with a click of the right stick: first person, 3D from across the street, and a big theatre screen with a small living model of the street on a table.
- Real punches with motion controls, or an Xbox controller if you prefer.
- Three ways to fight in first person VR: classic controls, **Combat Assist** or **Combo & Block**.
- Pick up, dual wield and throw things with your own hands in first person.
- Smooth or snap turning, teleport, a vignette, and an enemy map on your wrist or under the health bar.
- Progress saved at each new round, and a Cheats page you unlock by finishing the game on Normal or harder.
- A flat screen mode for playing without a headset.

One player only for now. What's new is in the [changelog](CHANGELOG.md).

**Played on Quest 3 and Steam Frame**, with and without a PC. Other headsets [should work](#headsets) but are untested.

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

| | Windows | Linux PC | Steam Frame without a PC | Quest without a PC |
|---|---|---|---|---|
| System | 64-bit Windows 10 or 11 | 64-bit x86, glibc 2.33 or newer, X11 or XWayland | the headset's own SteamOS | Quest 2, 3, 3S or Pro, in developer mode |
| VR software | SteamVR, Virtual Desktop or Meta Horizon Link | SteamVR or Monado | built in | built in |
| Graphics | a card and driver with OpenGL 3.0 | the same | built in | built in |

There is nothing else to install. Python and the other parts come inside the download.

## Install

Get the file for your system from the [Releases page](https://github.com/Whype447/StreetsOfRageVR/releases). `sha256sums.txt` there lets you check that a download is complete.

### Windows

1. Download `Streets-of-Rage-VR-0.8.2.1-Windows.zip`, right-click it and choose **Extract All**. Don't start the mod from inside the zip.
2. Put your game file in the extracted folder. If you skip this, the mod asks for the file and copies it there.
3. Connect your headset (**Steam Frame: SteamVR, Quest 3: Virtual Desktop**, see [Headsets](#headsets)), then double-click **Streets of Rage VR**.

To play without a headset, double-click **Streets of Rage VR (flat screen)**.

Windows may say **"Windows protected your PC"** the first time, because the mod has no paid signature. Choose **More info**, then **Run anyway**.

### Linux PC

1. Download `Streets-of-Rage-VR-0.8.2.1-Linux.tar.gz` and extract it.
2. Put your game file in the extracted folder.
3. Start SteamVR, then run `streets-of-rage-vr.sh`. Add `--flat` to play without a headset.

Run `add-to-applications-menu.sh` once if you want the mod in your applications menu, or `add-to-steam.sh` to have it in your Steam library.

### Steam Frame without a PC

**Runs on a real Steam Frame from version 0.8.1.** A slight flicker may remain.

1. On the headset, open the dashboard, choose **+** (Launch Program), then **Desktop**.
2. Get `Streets-of-Rage-VR-0.8.2.1-Steam-Frame` and your game file onto it, for example with its web browser. Leave both in **Downloads**. There is nothing to extract.
3. Double-click `Streets-of-Rage-VR-0.8.2.1-Steam-Frame`, then choose **Execute** and **Continue**. It finds your game file by itself.
4. Choose **Add to Steam**. From then on, start it from the Non-Steam part of your Steam library.

Saves, settings and `log.txt` are in `.local/share/streets-of-rage-vr/saves` in your home folder. If it stutters, set **Lighting** to **LOW** in the pause menu.

### Quest without a PC

**Version 0.8.0 ran well on Quest 3.** Version 0.8.2.1 hasn't been tried on a real Quest yet. Quest 2, 3S and Pro haven't been tried, and it may stutter on Quest 2. Playing from a PC uses the Windows version instead.

1. Turn on developer mode once: in the Meta Horizon phone app, choose your headset, then **Headset settings > Developer mode**. Meta asks you to sign up as a developer first, which is free.
2. On a computer, install [SideQuest](https://sidequestvr.com), connect the headset with a USB cable and allow the connection in the headset.
3. In SideQuest, choose **Install APK file from folder on computer** and pick `Streets-of-Rage-VR-0.8.2.1-Quest.apk`.
4. Copy your game file, unzipped, into the headset's **Download** folder.
5. In the headset, open **Unknown sources** in your apps and start **Streets of Rage VR**. Press A and choose your game file. It only asks the first time.

If the file chooser doesn't open, copy the game file into `Android/data/fanmod.streetsofrage.vr/files` instead. Saves, settings and `log.txt` are there too. If it stutters, set **Lighting** to **LOW** in the pause menu.

### Updating

On Windows and Linux, extract the new version over the old one. Or copy the `saves` folder and your game file into the new folder. On Steam Frame without a PC, run the new file once. On Quest without a PC, install the new APK over the old one: removing the app also removes your saves.

## Headsets

Start the PC software before the mod, and pick the right **OpenXR runtime**, the part of that software that connects the mod to your headset:

- **Steam Frame with a PC: it must be SteamVR**, or the mod won't find the headset. In SteamVR, open **Settings > OpenXR** and choose **Set SteamVR as OpenXR runtime**.
- **Quest 3: tested with VDXR**, Virtual Desktop's own runtime. In the Virtual Desktop Streamer app on your PC, set **OpenXR Runtime** to **VDXR**.
- **Where the table says SteamVR**, use the same setting as for Steam Frame.

| Headset | How to connect | Status |
|---|---|---|
| Steam Frame | SteamVR, from a Windows PC | **Works** |
| Steam Frame | without a PC | **Works**, maybe with a slight flicker |
| Quest 3 | Virtual Desktop with VDXR, from a Windows PC | **Works** |
| Quest 3 | without a PC, with the APK | **Works** |
| Quest 2, 3S, Pro | without a PC, with the APK | Not tried yet |
| Quest 2, 3S, Pro | Virtual Desktop, Steam Link or Meta Horizon Link | Should work |
| Rift, Rift S | Meta Horizon Link app, or SteamVR | Should work |
| Valve Index, HTC Vive family | SteamVR | Should work |
| Bigscreen Beyond | SteamVR, with Index or Vive controllers | Should work |
| Pico Neo 3, 4, 4 Ultra | Virtual Desktop, or Pico Connect with SteamVR | Should work |
| PS VR2 | Sony's PC adapter and SteamVR | Should work |
| Pimax | SteamVR, not Pimax's own OpenXR | Should work |
| HP Reverb, Windows Mixed Reality | SteamVR, on Windows versions that still have Mixed Reality | Should work |

**"Should work"** means that the headset's software supports what the mod uses, but nobody has tried it. Reports are welcome.

The Linux version has only run with a simulated headset.

## Controls

**L3** means click the left stick, and **R3** means click the right stick.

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
| Next view | R3 | R3 | R3 | R3 |
| **Re-centre your view** | **L3** | **L3** | **L3** | **L3** |

Pimax controllers are expected to follow the PS VR2 column by position: the lower and upper right-hand buttons jump and do the special, and the upper left-hand button pauses. The PS VR2 and Pimax layouts are untested.

| | HTC Vive wands | Older Windows Mixed Reality |
|---|---|---|
| Punch | punch, or trigger | punch, or trigger |
| Walk / turn | left / right touch pad | left / right stick |
| Jump | squeeze right grip | squeeze right grip |
| Special | squeeze left grip | squeeze left grip |
| Pause menu | left menu button | left menu button |
| Next view | right menu button | R3 |
| **Re-centre your view** | click left touch pad | **L3** |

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
| Next view | R3 |
| **Re-centre your view** | **L3**, or Back |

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

## Fighting in first person

| | |
|---|---|
| **Classic controls** | As in the original |
| **Combat Assist** | Look at an enemy. A punch circle means your punch carries you to them |
| **Combo & Block** | Land a punch, then follow the calls: left, right, uppercut, straight. Attacked? Hold both hands up to block |

With motion controllers, point a hand at an item and pull that trigger to equip or eat it. Hold **grip** to carry it, and let go while swinging to throw it.

## Views

Press **R3** to go to the next one.

- **First person**: you are in the street.
- **3D VR**: watch from across the street. The right stick moves you around it.
- **Theatre + table**: the original game on a big screen, with a small living model of the street on a table below.

## Pause menu

Up and down pick a line, left and right (or A) change it, and B goes back. Changes are saved straight away.

| Main page | |
|---|---|
| **Resume** | Back to the game |
| **Play with** | Motion controls, or an Xbox controller |
| **VR Controls** | Turning, teleport and combat mode, see below |
| **Tutorial/Controls** | Pictures of the controls and how things work |
| **VR Settings** | View, picture and gameplay options, see below |
| **Cheats** | Appears once you finish the game on Normal or harder |
| **Return to menu** | Back to the title menu. **Continue** there restarts the round you reached |
| **Save and exit** | Closes the mod. You carry on from the start of the round you reached |

| VR Controls | Default | |
|---|---|---|
| **Smooth turn** | On | Off turns you in 45° steps |
| **Turn speed** | 4 | 1 (slow) to 10 (fast), for smooth turning |
| **Invert turn** | Off | Swaps left and right on the turning stick |
| **Teleport** | Off | First person only. Hold the left stick, aim the ring with your left hand, and let go to jump there |
| **Combat mode** | Off | First person only. Combat Assist or Combo & Block, see [Fighting in first person](#fighting-in-first-person). You are also asked before your first game |

| VR Settings | Default | |
|---|---|---|
| **View** | First person | The same three views as R3 |
| **Bigger punch hitbox** | On | First person only. Makes enemies easier to hit. Off means that a punch has to line up properly |
| **Pick-up icon** | On | Shows which item you can pick up, and puts a ring around it on the ground |
| **Enemy map** | Health bar | Under the health bar, on your left wrist, or off |
| **3rd person zoom** | 100% | 80% to 150%. Higher shows more of the street |
| **FPS VR spawns** | Flat normal distance | First person only. **FPS high distance** makes enemies arrive from twice as far away |
| **Walk back** | Off | Lets you go back through the area you are in |
| **Lighting** | High | Low turns off the wet-street reflections. Try it if the picture stutters |
| **Vignette** | Off | First person only. Darkens the edges while you move or turn, which can help with motion sickness |
| **Passthrough** | Off | Shows your room around the theatre and table. Untested. If **On** isn't offered, use **Colour key** with Virtual Desktop's VR Passthrough, set to Red 255, Green 0, Blue 255 |

| Cheats | |
|---|---|
| **Unlimited health** | Your health keeps refilling |
| **One punch KO everyone** | Any punch knocks out every enemy on screen, bosses too |
| **Move speed** | X1, X2 or X3 |
| **Go to round** | Pick a round and press A. **Continue** then starts from it too |
| **Add item / enemy / boss** | Pick one and press A. It appears near you when you resume |

Cheats are off again each time you start the mod. On the flat screen, the menu has one **Settings** page without the VR-only lines.

Settings and your saved round are kept in the `saves` folder next to the program.

## If something goes wrong

- **"The headset could not be started"**: check that the headset is on, its PC software is running and the right [OpenXR runtime](#headsets) is chosen (SteamVR for Steam Frame), then choose **Try again**.
- **"The rest of the mod is missing"**: it was started from inside the zip. Extract it first.
- **It says my game file is another version**: compare it with the table under [Requirements](#requirements).
- **Anything else**: open an [issue](https://github.com/Whype447/StreetsOfRageVR/issues) with your headset, how it is connected, and the file `saves/log.txt`. That log can include the folder path, which often has your user name in it, so check it first. Never attach the game file.

## Building from source

| Folder | What is in it |
|---|---|
| `mod/` | The mod itself, in Python: `game.py` runs the game and reads what happens in it, `render.py` draws, `vr.py` is the headset part, `sor1_3d.py` starts it. `light/` holds precomputed lighting |
| `packaging/` | The start-up program, icon, player's README and build scripts |
| `quest/` | What the Quest app adds to `mod/`, and its build scripts |
| `docs/` | Pictures for this page |

The packages are built on Linux with Python 3.13, git, make, curl, gcc, mingw-w64 and the aarch64 Linux gcc and g++:

```sh
sh packaging/get_parts.sh /tmp/parts                 # fetches Python and the libraries, builds the emulator core
python3 packaging/build.py mod /tmp/parts /tmp/out   # makes all three packages; add windows, linux or frame for one
```

The Quest app also needs a Java compiler, and a signing key of your own with its password in a file beside it, named like the key plus `.pass`:

```sh
sh quest/get_parts.sh /tmp/quest-parts
python3 quest/build.py mod /tmp/quest-parts /tmp/out my-key.jks
```

On Windows, prefer the packages over starting the source by hand: the headset library `pyopenxr` 1.1.6501 needs a small change there, which the build makes.

## Credits and licences

- *Streets of Rage*, its characters and its cover art belong to **Sega**. The headsets on the cover were added for this mod. No game file is in this repository or its downloads. The screenshots show the game running in the mod.
- The emulator core is [Genesis Plus GX](https://github.com/libretro/Genesis-Plus-GX) by Charles MacDonald and Eke-Eke. Its licence allows sharing it but **not selling it or using it commercially**.
- The other parts are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- The mod's own code is under the [MIT licence](LICENSE). The cover picture and icons are not.
