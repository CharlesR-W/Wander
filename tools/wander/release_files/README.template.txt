{TITLE}  (version {version})
============================

{description}

There are no goals or enemies. Walk around and look.

Made with Wander, a small set of tools for building walkable places in
Godot 4.7.


RUNNING IT
----------
Linux (64-bit): unzip, then run ./{binary}.x86_64
(if it won't start: chmod +x {binary}.x86_64).

The screen may stay black for a few seconds while the place loads.


CONTROLS
--------
  Mouse              look
  W A S D / arrows   walk
  Shift              walk faster
  Ctrl or C          crouch
  E or left click    use (doors, switches)
  Right mouse (hold) zoom
  Esc                free the mouse (click to take it back); Esc again quits
  F11                fullscreen on/off
  F2                 change quality (low / medium / high / ultra)
  F3                 show frames per second
  F12                screenshot (saved in the folder named below)


SYSTEM REQUIREMENTS
-------------------
  - 64-bit Linux (x86_64)
  - A graphics card with Vulkan support

The quality starts at "medium". On a weak machine, press F2 until it reads
"low". Your choice is remembered.

Settings and screenshots are stored in:
  {user_dir}
Delete that folder to reset them.


CREDITS AND LICENCES
--------------------
CREDITS.txt lists every third-party model, texture and sound and its
licence. Many models are licensed CC BY 4.0 and are credited there by name.

The game runs on the Godot Engine (MIT licence): see GODOT_LICENSE.txt, and
GODOT_COPYRIGHT.txt for the third-party libraries included in the engine.
Wander's own code is MIT-licensed: see LICENSE.txt.
