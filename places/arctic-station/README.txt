{TITLE}  (version {version})
============================

A research station in the snow: comfortable and well kept, with nobody in it.
You arrive on foot through a storm. Inside there is a long glass library, a
warm centre room, a lookout tower, rooms underground, a glass observatory
dome, a rail car over a crevasse, and a cavern carved in the ice.

There are no goals or enemies. Walk around and look.

Made with Wander, a small set of tools for building walkable places in
Godot 4.7.


RUNNING IT
----------
Linux (64-bit): unzip, then run ./{binary}.x86_64
(if it won't start: chmod +x {binary}.x86_64).

The screen stays black for a few seconds while the station loads. The first
launch takes about 10 seconds longer, because the ice cavern is built then
and saved for next time.


CONTROLS
--------
  Mouse              look
  W A S D / arrows   walk
  Shift              walk faster
  Ctrl or C          crouch
  E or left click    use: doors, light switches, the rail car's buttons
  Right mouse (hold) zoom
  Ladders            walk into one facing it; W / S climb; Space jumps off
  Esc                free the mouse (click to take it back); Esc again quits
  F11                fullscreen on/off
  F2                 change quality (low / medium / high / ultra)
  F3                 show frames per second
  F12                screenshot (saved in the folder named below)


SYSTEM REQUIREMENTS
-------------------
  - 64-bit Linux (x86_64)
  - A graphics card with Vulkan support
  - About 1 GB of free disk space

The quality starts at "medium". On a laptop's Intel UHD 630 graphics, medium
runs at roughly 25-45 frames per second, depending on where you are. On a
weak machine, press F2 until it reads "low". With a good graphics card, try
"high" or "ultra". Your choice is remembered.

Settings, screenshots and the ice-cavern cache are stored in:
  {user_dir}
Delete that folder to reset them.


CREDITS AND LICENCES
--------------------
CREDITS.txt (the same text as CREDITS.md) lists every third-party model,
texture and sound and its licence. Many models are licensed CC BY 4.0 and
are credited there by name.

The game runs on the Godot Engine (MIT licence): see GODOT_LICENSE.txt, and
GODOT_COPYRIGHT.txt for the third-party libraries included in the engine.
Wander's own code is MIT-licensed: see LICENSE.txt.
