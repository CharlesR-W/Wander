# PS1 spike

A render-path and pack-wrapping proof, not a finished place: a Kenney Retro Fantasy cottage (wrapped
pieces, x3.5) on a meadow with trees, a dirt path, crates and barrels, depth fog at dusk, one bulb
inside. Look: `PS1Style` node (core/style/ps1/): 480x270 internal, nearest upscale, snap 0.5, full
affine, per-pixel lambert, sun shadows only, 31-level dither. Best shots: `_shots/best/`.

Known faults: the long CSG path smears up close (affine mapping across one big quad; PS1 games
subdivided), the interior is lit evenly (light-coloured textures, no ambient occlusion), the cottage is
narrow and tall because the Kenney roof piece is one 3.5 m cell.

## Log
- 2026-12-07 spike built; walk all ok; perf Intel 1600x900: PS1 6.3-7.3 ms (after the Codex-critique fixes), same scene in medium 24.8-26.5 ms.
