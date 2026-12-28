Hello, and thank you for taking this on. You are working in the Wander repo (Godot 4.7; small walkable
first-person places) at ~/Programming/Wander. Read AGENTS.md (the CLI table and "Props and 2D art"),
the header of tools/wander/kitwrap.py, and the "Placing set pieces by relation" section of
docs/fast-levels/QUICK.md.

We are trialling AI-generated furniture "set pieces" (TRELLIS.2 image-to-3D, GLB, about 27k triangles,
2048 px textures, Y-up, intended front +Z, base at y = 0, already scaled to metres). Six test pieces are in
/tmp/wander-b/models-spike/*.glb. Your job is to take them all the way into a room once, so we know the
path works before 23 more arrive.

1. Create the pack `assets/gen/arctic-b/`: copy the GLBs into `models/` as `spike_<name>.glb`; write
   `pack.json` (name "Arctic station generated set pieces", author "generated: GPT-image concept ->
   TRELLIS.2-4B (MIT)", license "project-owned generated output", url "", scale 1.0, scale_note saying the
   generator already scales to metres, rules: everything kind `setpiece` with collision `box`, written so
   later files without the `spike_` prefix match too).
2. Run `./wander kit-wrap assets/gen/arctic-b` and LOOK at `catalog.png` and CATALOG.md: sizes sensible
   next to the 1.75 m figure? textures present (not grey/white/black)? base on the floor?
3. Make a scratch place `places/b-gentest/` from the bare room used by `places/b-placetest/`
   (`modules/room_bare.tscn`; copy it, do not edit b-placetest). With `tools/quick/place.py`, place 4-5 of the
   pieces: reading_table in the centre, bookshelf and coat_rack against walls, armchair in a corner,
   radio_desk against another wall. Run scaffold, check, then ONE full `./wander shots b-gentest` with 2-3
   `--view`s that show every piece, and look at the full-size images.
4. Judge, per piece: does it face into the room (is +Z really the front, or what `yaw_fix` does it need)?
   Does it sit on the floor? Are materials and textures right under game lighting (too dark, too shiny,
   blown out)? Is the box collider sensible? Is the placed footprint what place.py drew?
   If something is systematically wrong (for example all pieces too glossy or imported without texture),
   find the smallest fix on the import/wrap side (e.g. an import setting, or a note for pack.json) and say
   exactly what it is. Do not edit kitwrap.py unless a fix there is tiny and clearly right.

Limits: at most 2 picture runs besides kit-wrap's own sheet. No `play`, `perf` or `bake`. Do not commit or
push. Only write under `assets/gen/arctic-b/` and `places/b-gentest/`.

Final reply (short): verdict per piece, the facing convention you observed, any fix needed before the batch,
the exact commands to re-wrap after new GLBs are dropped into `models/`, and how many picture runs you used.
