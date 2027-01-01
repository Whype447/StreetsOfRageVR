STREETS OF RAGE VR 0.8.2.1
A fan-made VR mod for the Mega Drive game. You need your own copy of the game file:
    Streets of Rage (World) (En,Ja) (Rev A).md        524,288 bytes, CRC32 4052E845
The name may differ, and .bin, .gen or a .zip are fine too, but no other version works.
It is never changed, and it is not included here. An unofficial fan mod, not made by or
connected with Sega. Free; not for sale.


WINDOWS
  1  Right-click the .zip and choose "Extract All...". Don't start it inside the .zip.
  2  Put your game file in the extracted folder, next to "Streets of Rage VR".
     (Or skip this: the mod asks for the file and copies it there.)
  3  Start your headset's PC software (see HEADSETS), then double-click
     "Streets of Rage VR".
  Nothing is installed and no Python is needed.
  No headset? Double-click "Streets of Rage VR (flat screen)".
  "Windows protected your PC": this appears because the mod has no paid signature.
  Choose "More info", then "Run anyway". It only asks the first time.

LINUX PC (64-bit, with SteamVR or Monado)
  1  Extract Streets-of-Rage-VR-0.8.2.1-Linux.tar.gz.
  2  Put your game file in the extracted folder.
  3  Start SteamVR, then double-click streets-of-rage-vr.sh and choose Execute/Run.
     In a terminal:   ./streets-of-rage-vr.sh          (add --flat for the normal screen)
  Want the icon in your applications menu? Run add-to-applications-menu.sh once.
  In your Steam library? Run add-to-steam.sh once.
  Needs glibc 2.33 or newer (Ubuntu 22.04, Debian 12, Fedora 34, SteamOS 3 or later) and X11 or
  XWayland. "Choose file..." needs zenity or kdialog, which most desktops have.

STEAM FRAME, WITHOUT A PC
  1  On the headset open the dashboard, choose + (Launch Program), then Desktop.
  2  Get Streets-of-Rage-VR-0.8.2.1-Steam-Frame and your game file onto it, for example with
     its web browser. Leave both in Downloads. There is nothing to unpack.
  3  Double-click Streets-of-Rage-VR-0.8.2.1-Steam-Frame, then choose Execute and Continue.
     It finds the game file by itself, and remembers it.
  4  Choose "Add to Steam". From then on, start it from your Steam library, under
     Non-Steam, without the desktop.
  Everything is kept in .local/share/streets-of-rage-vr in your home folder: saves, a copy of
  your game file, and add-to-steam.sh, which adds it to Steam again. After the first start
  you can delete the download. A newer version's file updates it and keeps your saves.
  If it stutters, set Lighting to LOW in the pause menu. If it doesn't start, please send
  saves/log.txt from that folder. Playing from a PC through Steam Link works with the Windows
  version.

QUEST, WITHOUT A PC
  Get Streets-of-Rage-VR-0.8.2.1-Quest.apk from the Releases page on GitHub. It runs
  well on Quest 3; Quest 2, 3S and Pro haven't been tried. The steps are on the front page
  there. This download needs a PC, over Virtual Desktop, Steam Link or Meta Horizon Link.


HEADSETS
  Start the PC software first, and pick the right "OpenXR runtime", the part of it that
  connects the mod to your headset:
  STEAM FRAME   must be on SteamVR, or the mod won't find the headset. In SteamVR open
                Settings > OpenXR and choose "Set SteamVR as OpenXR runtime".
  QUEST 3       tested with VDXR. In the Virtual Desktop Streamer app on the PC, set
                "OpenXR Runtime" to VDXR.
  "SteamVR" below means the same setting as for Steam Frame.

  WORKS         Steam Frame                        by itself, or SteamVR from a Windows PC
                Quest 3                            Virtual Desktop (VDXR), from a Windows PC
  SHOULD WORK   Quest 2, 3S, Pro                   Virtual Desktop, Steam Link or Horizon Link
                Rift, Rift S                       Meta Horizon Link app, or SteamVR
                Valve Index, HTC Vive family       SteamVR
                Bigscreen Beyond                   SteamVR, with Index or Vive controllers
                Pico Neo 3, 4, 4 Ultra             Virtual Desktop, or Pico Connect + SteamVR
                PS VR2                             Sony's PC adapter + SteamVR
                Pimax                              SteamVR (not Pimax's own OpenXR)
                HP Reverb, other Windows MR        SteamVR, only on Windows versions that
                                                   still have Mixed Reality
  "Should work" means their software supports what the mod uses, but nobody has tried it
  yet. An Xbox controller works with every one of them: pause menu > Play with.
  Buttons wrong? SteamVR lets you change them: Settings > Controllers > Manage bindings.


BEING HIT
  While you can't attack, the screen is faintly red and your hands guard your face.
  In first person the left or right edge glows: turn that way, the shorter way round,
  to face the attacker. No edge glows if they are already in front of you.

YOUR HANDS (first person, motion controllers)
  Point       aim a hand at an item on the ground near you: it lights up.
  Trigger     (RT / R2 right hand, LT / L2 left) takes what you point at with that
              hand: a weapon is equipped, food is eaten. With a weapon in each hand,
              each swings its own.
  Grip        hold to carry the item without using it; a message tells you to pull
              that trigger to equip or eat it. Swing it and it hits. With a weapon
              equipped, Grip takes it in that hand to drop or throw.
  Throw       let go of the grip while swinging that hand. It flies about half the
              screen, hits as hard as the pipe and breaks phone booths and the like.
              Let go gently to drop it.
  Being hit drops what you carry and the left hand's weapon.
  Vive wands and older Windows MR controllers have no grip here: their grips are
  jump and special.

TUTORIAL
  Pause menu > Tutorial/Controls: pictures of the controls and how things work.
  The flat screen version has a third view, the original 2D game (press V).

COMBAT MODE (pause menu > VR Controls, first person only, off by default)
  Before your first game in VR, with nothing saved, the mod asks which you want.
  COMBAT ASSIST          Look at an enemy: a soft glow round them. A punch circle means
                         your punch will carry you to them. Red: out of bounds.
  COMBO & BLOCK          Look at an enemy: yellow circle. Land a punch, then answer
                         three calls (left, right, uppercut, straight), 1.8 seconds
                         each, with either hand. It does the damage of the original's
                         punch chain, so some enemies survive it. Finish and it carries
                         you to the next enemy. If you are attacked it waits: hold both
                         hands up in front of your face to block, then carry on, safe for
                         3 seconds. A finished combo keeps you safe for 2. Miss a call and combos are off for 5 seconds.
                         Playing with an Xbox controller: triggers are left and right,
                         A is uppercut, X is straight, both triggers block.


VR CONTROLS
                      Quest, Rift, Pico,      Steam Frame             Index
                      PS VR2, Pimax, Reverb
  Punch               punch! (or trigger)     punch! (or trigger)     punch! (or trigger)
  Walk where you look left stick              left stick              left stick
  Turn / turn around  right stick side/back   right stick side/back   right stick side/back
  Jump                A                       A                       right A
  Special             B                       B                       right B
  Pause menu          left menu or Y          left View, right Menu   left B or A
  Next view           R3                      R3                      R3
  Re-centre view      L3                      L3                      L3
  L3 = click the left stick, R3 = click the right stick.
  On PS VR2, A and B are X and O, and the pause menu is Triangle.
  Vive wands and older Windows MR: squeeze right to jump, squeeze left for the special.
  Vive wands: touch pads instead of sticks, right menu button for the next view.

XBOX CONTROLLER (headset: choose CONTROLLER next to PLAY WITH in the pause menu.
                 Flat screen: just plug it in)
  Left stick or D-pad walk        Right stick   turn (flat: look)
  X or a trigger      punch       A             jump
  B                   special     Start         pause menu
  Right stick click   next view   Left stick click or Back  re-centre your view

VIEWS (right stick click goes round them)
  1  First person
  2  3D VR: watch from across the street (right stick moves you around it)
  3  Theatre + table: the normal game on a big screen, and a small living
     model of the street on a table underneath

START MENU (the original one)
  Continue      appears once a round has been reached, and restarts that round
  2 Players     hidden for now

PAUSE MENU (stick moves, left/right or A changes, B goes back)
  Resume, Play with, VR Controls, VR Settings, Return to menu, Save and exit, and
  Cheats once you have unlocked it
  Your round is saved by itself each time a new round begins.

VR CONTROLS
  Smooth turn   on, or off for 45 degree snaps
  Turn speed    1 to 10
  Invert turn   swaps left and right on the turning stick
  Teleport      first person only: hold the left stick, aim the ring with your
                left hand, let go to jump there. You can only land on the part of
                the street the original game has on screen.

VR SETTINGS
  View          the same as clicking the right stick
  Bigger punch  first person only. ON: punches also land on enemies a bit further
  hitbox        up or down the street, and straight-up punches count. OFF: only
                punches that really line up with an enemy
  Enemy map     under the health bar, on your left wrist, or off. Up is where you
                look; new arrivals flash yellow; orange dots are off the map's edge
  FPS VR spawns FLAT NORMAL, or FPS HIGH to make enemies arrive from twice as
                far away (first person only)
  Walk back     off unless you turn it on: go back through the area you are in. The clock stops while
                you are well behind the furthest point you have reached.
  Pick-up icon  shows a picture of the item next to the map when you are close
                enough to take it, and a ring on the ground around it
  3rd person    80% to 150%. Higher shows more of the street. For the 3D VR view
  zoom          and the flat screen's third-person view
  Lighting      LOW turns off the wet-street reflections if the headset stutters
  Vignette      darkens the edges while you move or turn in first person
  Passthrough   for the theatre + table view. ON appears only if your VR software
                supports it. COLOUR KEY fills the background with pink instead:
                in Virtual Desktop turn on Streaming > VR Passthrough and set the
                colour to Red 255, Green 0, Blue 255 with a low similarity.
  Settings and your round are kept in the "saves" folder. Updating? Extract the new
  version over the old one, or copy "saves" and your game file across.

CHEATS (finish the game on Normal or harder to unlock this page. Easy does not
        count. The cheats are all off again each time you start the mod)
  Unlimited health
  One punch KO everyone
                any punch knocks out every enemy on screen. Bosses too
  Move speed    X1, X2 or X3
  Go to round   left/right picks the round, A goes there. This also becomes the
                round that Continue starts from
  Add item, Add enemy, Add boss
                left/right picks, A adds one. They appear near you when you
                resume, in any round. The twin sister takes about two seconds.

FLAT CONTROLS
  WASD walk, mouse look, left/right click punch, Space jump, E special,
  Q turn around, V next view (first, third, classic 2D), Enter or Esc pause menu

TUNING (files in the "app" folder, open in Notepad)
  vr.py      PUNCH_SPEED  lower = lighter punches count
             HAND         lower = smaller hands
             PX           lower = everything bigger
             TABLE        lower = bigger tabletop
  levels.py  ambient      higher = brighter shadows
             gain         higher = stronger neon and lamps
  game.py    REACH, REACH_WIDE  how far first-person punches carry along and
                                across the street
  props.py   ITEM         higher = bigger weapons and food
             gloss        0 to 1, how wet the ground looks

NOT DONE OR NOT TRIED YET
  Every headset under "should work", and the Linux PC version on a real headset: not tried yet.
  Passthrough is untested.
  FPS VR SPAWNS is in the pause menu only, not in the start menu's Options.
  One player only.

PROBLEMS?
  The mod writes what happened to saves/log.txt. Send that file along with your question.
  What changed in each build: app/CHANGES.txt.   Licences: app/licences.
