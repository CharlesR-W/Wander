# Night Office

Demo place, built from `concept/corridor.png` with no user brief; this one was written by the building agent.

## Intent
An office floor after everyone has gone home. Nothing happens. You stand in a carpeted corridor
under humming fluorescent panels, look through an interior window at a dark office where one
monitor was left on, and walk towards the end where the light gives out. Somewhere to walk for a
minute or two; no narrative beyond one memo.

## Mood & references
Concept: `concept/corridor.png` (1990s office corridor at night, Source-engine look).
- Palette: greige plaster walls, dark brown trim and doors, blue-grey carpet, grey-beige ceiling tiles, putty-coloured steel cabinets. Cool-white light, near-black shadows.
- Key materials: painted plaster (Poly Haven `plastered_wall`, tinted, with a generated grime layer), loop carpet (ambientCG `Carpet012`, desaturated), drop-ceiling tile grid (generated, 0.6 m), wood veneer doors (`rosewood_veneer_02`, rotated so the grain runs vertically), flat painted trim.
- Light: three recessed 0.6 x 1.2 m fluorescent troffers, each dimmer than the last (the far one flickers); CRT glow in the office; a red EXIT sign at the far end (not in the concept; added so the dark end has a destination).
- Defining shapes: long narrow corridor, big two-pane interior window on the left, recessed doors in dark frames, small blinded windows further down.
- Props: filing cabinet with a box, potted plant in a white pot, wall clock, notice board, safety poster, fire extinguisher, wet-floor sign; in the office a steel desk, CRT, chair, three cabinets, year planner, bookshelf, boxes.

## Spaces
1. **Corridor** 2.4 x 17 m, ceiling 2.7 m. Spawn at the south end looking north (the concept view).
2. **Office** 4 x 6.4 m on the west side, seen through the window, entered by the open door 5 m from spawn. Lit only by the monitor and spill from the corridor.

The other six doors are closed and fixed. The two small windows have closed blinds.

## Route
Spawn, down the corridor past the window, cabinet and plant, into the dark end under the EXIT sign,
back (the look-back shows the lit corridor from the dark), then through the open door into the office
to the desk, where the memo can be read ([E]). About 30 m: 12 s at full walking speed, a minute or so
at a wandering pace with stops. It is shorter than the 1-2 minutes asked for; the scope (one corridor,
one room) does not hold more.

## Sound
Low HVAC room tone everywhere (`audio/room_tone.ogg`), ballast hum on each ceiling panel, PC fan at
the desk, clock tick by the wall clock, carpet footsteps. All four loops are synthesized (numpy +
ffmpeg). No music, no narration.

## Status log
- 2026-12-05: built in one session. Blockout with materials, light, dressing, sound, four `--art` sheets (notice board, CRT screen, year planner, safety poster). One fresh-eyes review (Opus) led to: stronger light falloff, desaturated walls and carpet, brown instead of black trim, dressing at the far end and in the office. walk: all five legs ok. perf (UHD 630, medium, 1600x900): 32-35 ms median per view; volumetric fog is 8 ms of that.
- Open: walls could use more visible staining; office back half is sparse; the plant is a small calathea, not the concept's taller plant; player FOV (72 vertical) makes the corridor read narrower than the concept (see `ShotConceptFov`, 56).
