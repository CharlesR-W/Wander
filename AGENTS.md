# Wander — instructions for the building agent

Wander is a Godot 4.7 project for making small, atmospheric, first-person **places** to walk
through: in spirit, a single level of *The Beginner's Guide*. The look is Source-engine:
architected rooms, believable real-world materials, pools of light from visible fixtures, haze,
props, and sound. Some places carry a light narrative (notes, narration); many are just somewhere
to walk while the user listens to an audiobook. You (the agent) build them; the user directs.

The previous attempt (`~/Programming/TheFortress`) failed. It had a beautiful brief and concept art,
but 2,200 lines of procedural GDScript produced untextured grey boxes in near-black fog, and the
effort went into save systems, packaging and validation gates. **The picture is the product.**
Everything below is meant to keep you looking at the picture.

## Quick levels (an exception to the workflow below)

When the task says **quick level**, `docs/fast-levels/QUICK.md` is the whole guide and replaces the
workflow, review protocol and recipe reading in this file: one builder, existing parts, a fixed
render budget, batched looking. Everything else here applies to full builds.

## Before you start

- Read `docs/RECIPES.md` and look in `assets/shared/` and `wander asset list`. Don't rebuild a
  prop, fetch a texture or synthesize a loop that already exists.
- `places/night-office/` is a finished worked example. Skim its `place.tscn` to see the kit in use.
- When you make something reusable (a prop, a material, an ambience loop, a fixture trick), put it
  in `assets/shared/` and add a line to the matching topic file linked from `docs/RECIPES.md`. The next agent starts where you stopped.

## Golden rules

1. **Small and finished beats big and grey.** 2–5 spaces, a 2–10 minute slow walk. Make one space
   look right before you build the next.
2. **Never grey for long.** Real materials go on in the blockout stage, not at the end. Albedo
   and roughness change how lighting reads, so you can't judge lighting on grey boxes.
3. **Look after every visual change.** Run `./wander shots <slug>`, then *open the images and look
   at them*. Read the A/B sheet. A command that ran without errors proves nothing about the picture.
4. **Every light has a visible source.** Use `Fixture` nodes. Leave darkness between pools of light;
   contrast is the atmosphere.
5. **Detail density along the path.** Trim, frames, baseboards, outlets, vents, pipes, clutter,
   signage. Bare boxes read as a prototype even when textured. Detail goes where the player walks
   and looks, not everywhere.
6. **Scale is metric and real** (table below). Most "this looks off" moments are scale problems.
7. **No infrastructure busywork.** No save systems, menus, settings screens, packaging, test suites
   or extra validation layers unless the user asks. If the harness is missing something you
   need, add the smallest version to `tools/wander/` or `core/harness/` and mention it.
8. **Data in the scene, not code that generates the scene.** Places are hand-authored `.tscn`
   files built from kit nodes. Don't write a GDScript that procedurally builds a level.

## The CLI (`./wander …`, run from the repo root)

| command | what it gives you |
|---|---|
| `new <slug> [--look interior_night\|interior_day\|overcast\|dusk\|void]` | scaffold `places/<slug>/` |
| `concept <slug> "<prompt>" [-n 4] [--ref img]` | GPT-image concept art → `concept/` (~1–2 min per image) |
| `design <slug> [--frames]` | the design page from `places/<slug>/design.toml`, no Godot: key art in route order, route diagram with walk times, to-scale plan and sections, a greybox to walk in the browser, room lists. `--frames` saves greybox stills for paint-overs (`concept --ref`). See `docs/DESIGN_FIRST.md` |
| `concept <slug> "<prompt>" --art [--aspect 2:3]` | flat 2D in-game art (poster, painting, sign, note, label, backdrop) → `art/` |
| `asset search <words> [--type texture\|model\|hdri]` | CC0 Poly Haven / ambientCG search; **look at the contact-sheet PNG it prints** |
| `asset get <id>` / `asset list` | download; textures become world-triplanar `.tres` materials |
| `info <model.gltf>` | a model's size, base offset and parts (models are often *sets* of variants), plus a collision box to use |
| `shots <slug> [--only A,B] [--view name:x,y,z:lx,ly,lz] [--quality high] [--draft]` | off-screen renders of every shot marker + spawn view, contact sheet, annotated plan, **A/B vs previous run**. `--draft` is a quick look for iteration: half resolution, 20 settle frames, kept and compared apart from full runs |
| `landform <slug>` | runs `places/<slug>/terrain/landform.py`: height + paint map for a Terrain `shape = "map"` landscape, and a preview (docs/fast-levels/LANDSCAPES.md) |
| `plan <slug>` | top-down height-coded plan: walls light, floors dark, 1 m grid, markers |
| `walk <slug>` | drives the real player controller from Spawn to each waypoint in order; reports stuck/fell/no-path; walkthrough frames + route on the plan |
| `teleports <slug>` | jumps the player to each `teleport` marker as the pause menu does; reports floor/fall/overlap per destination, shots of each landing and the Go to list |
| `perf <slug> [--only A,B] [--view …] [--sweep] [--profile] [--draws groups] [--present]` | frame time per view, measured off-screen. `--sweep` costs each effect; `--profile` gives per-pass GPU ms; `--draws Path,Path/*` counts the draws each node group adds (untimed); `--present` only checks that presenting works (V-Sync holds it at 16 ms). `--view` adds to the markers: without `--only` every marker is timed too (arctic-station: 10+ min) |
| `bake <slug>` | bakes `VoxelGI` nodes (optional; see Lighting) |
| `voice <slug> <id> "<text>" [--voice bm_george]` | Kokoro TTS line → `audio/voice/<id>.ogg` |
| `check [slug]` | import + load; script/scene errors. Run after every hand edit of a `.tscn` or `.gd` |
| `play [slug]` | opens the game on the user's desktop. **Only when the user asks**, since it takes focus |
| `release <slug> [--version V] [--push] [--github]` | standalone Linux build of one place (about 1 min): export, smoke test, zip in `build/<slug>/dist/`; `--push` uploads to itch.io, `--github` attaches the zip to a GitHub release (both publish: only when the user asks). See `docs/RELEASING.md` |

Renders happen off-screen in a headless compositor (`cage`), so they never touch the user's desktop.
Each run is saved under `places/<slug>/_shots/<timestamp>-<task>/`, with symlinks `shots` and
`shots-prev` (likewise `walk`, `plan`; drafts use `shots-draft`). A full shots run takes about
10 s and a `--draft` about 6 s for night-office; big places take longer to load. Use drafts
while moving things around, and judge the picture on a full run.

Old runs are deleted automatically: each place keeps, per task, the linked runs, the newest three,
and anything under two hours old. Before citing a run's path in a brief, note or review page,
`touch <run>/.keep` so it is never pruned, or copy what you need into a named folder such as
`_shots/compare/`.

All agents share three render lanes, so a run may wait its turn (also when memory is short). `perf` (all its modes except
`--draws`) and `bake` take every lane for as long as they run (10–60 s) and stop everyone else's renders
meanwhile: run them at milestones, not after each change.

## Workflow

**Design first.** Steps 0 and 1, and the layout that step 2 builds, are settled with the user before
anything is built in Godot: intent, look, route, plan and sections, a greybox walked in the browser,
and what goes in each room. `docs/DESIGN_FIRST.md` says how, and when a step can be skipped.
`wander design` makes the page the user reviews. Building starts from the agreed `brief.md` and
`design.toml`; redesigning by re-rendering a dressed scene is the expensive mistake to avoid.

**0. Brief (with the user).** Fill in `brief.md`: intent, mood, 2–5 spaces, route, sound.
Ask the user what they want; don't invent a big narrative. "Somewhere to walk" is a valid brief.
Edit `style.md` if the place has a specific look.

**1. Concept.** `wander concept <slug> "…" -n 4`. Show the user and let them pick. Then write down
what the chosen image actually contains in `brief.md`: palette, the 4–6 key materials, the light
sources and their colour temperature, the defining shapes, and the props. **Check that its defining
geometry is buildable** with the kit, CSG and CC0 props. If it isn't, change the concept, not reality.

**2. Blockout with real materials.** Rooms, openings, stairs and the main masses, at correct
scale. Fetch 3–5 materials right away (`asset search` → look → `asset get`). Place `shot` markers
for the views that matter (entry, reveal, look-back) and `waypoint` markers along the route.
Then `walk` (must be all ok) and `shots`. Judge composition and scale.

**3. Light.** Fixtures where the concept has them, the look preset tuned in `place/look.tres`,
and fog. Compare against the concept, using the same markers every time.

**4. Dress.** Trim and frames (Room `trim_material`), CC0 props, `--art` posters, signs and
paintings (on `Decal`s or thin `MeshInstance3D` quads), clutter where the eye lands. Fewer, better props.

**5. Sound.** Room tone per space (`AmbientZone`), point sources (`AudioStreamPlayer3D` on a hum,
clock or rain), footsteps by surface (Room `footstep`). Music only if the user wants it.
Narration only if the brief calls for it.

**6. Review and polish** (below), then `perf`, then tell the user it's ready to `play`.

Keep a dated one-line-per-session status log at the bottom of `brief.md`.

### Review protocol

- Change one thing at a time where you can. Re-shoot with the **same markers**, then read `ab.png`.
  Keep the change if it is visibly better; otherwise revert it.
- Look at full-resolution shots, not only the contact sheet. Texture stretching, z-fighting,
  floating props and light leaks only show at full size.
- Run `walk` after any geometry change. Its walkthrough sheet shows what lies *between* the hero
  views, which is where levels usually look worst.
- At milestones, get fresh eyes: a subagent that has not seen your reasoning gets the concept
  image(s), the latest `sheet.png`, `walk_sheet.png` and the plan, and is asked "what are the 3
  biggest differences between the concept and the render, and which single change would close the
  most of the gap?" Don't tell it what you think is wrong.
- The user is the final judge. Show them shots at milestones, briefly.

## Building with the kit

Place scenes are text. Edit them directly, keeping `ext_resource` ids unique. Write
`position = Vector3(...)` and `rotation_degrees = Vector3(...)` instead of `Transform3D(...)`
matrices; both are valid in `.tscn`. Use `aim = true` + `aim_at = Vector3(...)` on markers. Kit
scripts live in `core/kit/`. Read a script's header comment before using it.

| node (script) | use |
|---|---|
| `Place` (`core/place.gd`) | scene root. `title`, optional `bed` (a global ambience/music stream) |
| `Room` (`core/kit/room.gd`) | parametric room brush: `size` (interior), `thickness`, `openings` (doors/windows with frames), `skip_walls`, materials, `trim_material` (baseboards and frames), `footstep` |
| `Stairs` (`core/kit/stairs.gd`) | solid staircase climbing toward −Z, with a smooth invisible ramp |
| `CSGBox3D` / `CSGCylinder3D` / `CSGPolygon3D` | any other brushwork: columns, ledges, counters, beams. Set `use_collision = true` for walkable or solid things |
| `Fixture` (`core/kit/fixture.gd`) | motivated light: `panel` / `bulb` / `lamp` / `window` / `sconce`, with optional `flicker` and `hum` |
| marker (`core/kit/markers.gd`) | `kind` = `spawn` (node named `Spawn`), `shot`, `waypoint`, or `teleport` (a pause-menu "Go to" destination: `label`, listed by `order`, on the floor, aim = facing; check with `wander teleports`) |
| `narration.gd` (Area3D) | plays a line and subtitle on entering |
| `note.gd` (StaticBody3D) | readable text on [E] |
| `door.gd` | hinged door on [E]. The node origin is the hinge. Its solid part should be an `AnimatableBody3D` with `sync_to_physics = false`, or `start_open` is ignored. `walk` opens every unlocked hinged door before walking; sliding airlock doors (`slide_door.gd`) are instead operated during the walk the way the player would, so a stuck interlock fails the leg. A door left ajar must open about 88° or more to count as passable |
| `ambient_zone.gd` (Area3D) | ambience loop that fades in while the player is inside |

Adjacent rooms leave a gap of exactly `thickness` between their interiors. The opening goes in one
room's wall and the other room lists that wall in `skip_walls`. Always check the plan.

### Scale (metres)

| thing | size |
|---|---|
| eye height / FOV | 1.62 (player capsule r 0.3, h 1.75) / 60° vertical, about 90° horizontal like Source; markers default to 60 too |
| door | 0.9 × 2.1 (double door 1.6–1.8) |
| ceiling | home 2.5–2.8 · office 2.7–3.0 · institutional 3–4.5 · hall 6+ |
| corridor width | 1.2 home · 1.8–2.4 office/school |
| stair riser / tread | 0.17–0.18 / 0.28 (`Stairs` takes total `rise` and `run`) |
| window sill / head | 0.8–1.0 / 2.1–2.3 |
| desk / table · chair seat · counter | 0.75 · 0.45 · 0.9 |
| light switch · outlet | 1.2 · 0.3 |
| walk speed | 2.4 m/s, so 10 m takes 4 s |

The player cannot step up ledges taller than about 0.15 m. Use `Stairs` or ramps.

### Materials

`asset get` writes world-space triplanar materials, so brushes need no UVs and texel density stays
consistent. Texture scale comes from the asset's physical size. If bricks look giant, fix
`uv1_scale` in the `.tres`. For a place-specific variant (tint, roughness), copy the `.tres` into
`places/<slug>/materials/` and edit the copy. Flat colours are fine for small painted details.

- World triplanar textures *swim* on anything that moves, such as doors. Give movers a copy with
  `uv1_world_triplanar = false`.
- Grain direction can't be rotated in triplanar. Rotate the image itself if wood grain or carpet
  runs the wrong way.
- Emission textures default to ADD, which washes screens and signs to white. Set
  `emission_operator = 1` (multiply) or use `emission_texture` with a dark `emission`.
- Library textures can carry surprises, such as glossy grid bars that streak under every light. Look
  at a full-size shot, then fix roughness in your local copy.

### Lighting and the frame-time budget

The laptop (since 2026-12-31) has one GPU, an Intel Arc Pro B390, about 16 times faster on
night-office than the old machine's UHD 630; "35 ms" budgets in older docs are from that one. **Budget: 10 ms median in the
heaviest view at `--quality ultra --res 1920x1200`** (the panel's resolution), which leaves room under
16.7 ms (60 fps) for battery power and heat. Measured 2027-01-01, median ms per view, plugged in:

| place | medium, 1600×900 | ultra, 1600×900 | ultra, 1920×1200 |
|---|---|---|---|
| night-office | 2.0 | 3.2 | 4.4–4.9 |
| adv-caldera | 1.7–2.5 | 2.5–4.0 | 4.0–6.3 |
| arctic-station (5 views) | 8.5–12.3 | 7.5–10.4 | 9.3–11.6 |

The game and `shots` still default to `medium` (render scale 0.6 with FSR, SSAO, glow, volumetric fog,
no SSIL), so `shots` matches play. `high` is scale 0.77 and `ultra` 1.0, both with SSIL if the look
enables it. F2 cycles levels in game. Judge at medium, and check hero views at `--quality ultra` too.

- **Lights:** about 20 shadowed lights may cover one view. At ultra, 1920×1200, each light whose range
  covers the whole view costs about 0.25 ms shadowed and 0.12 ms unshadowed (0.08 and 0.04 at
  medium, 1600×900), on a 4.4 ms base. These were still lights with still casters; moving ones cost more.
  Keep `shadows = false` on fills: it halves their cost.
- **Scripts can cost more than the picture.** arctic-station's GPU work is 2–7 ms; its per-frame
  scripts and physics add about 6 ms (11.2 → 4.8 ms with processing off). Compare `rgpu` with the
  frame median in `perf`, and find the cause with `--floor-steps off:<node>`. Turn off `_process`
  on things far from the player.
- **Effects** at ultra, 1920×1200: native render scale instead of half 3 ms; SSIL, SSAO, glow and
  volumetric fog up to 1.5 ms each. `perf --sweep` lists them for a view, `--profile` by pass.
- SSIL is affordable, but medium doesn't run it. Until the default changes, fake bounce light with a
  few dim unshadowed `OmniLight3D`s of the surface's colour.
- `VoxelGI` + `wander bake` gives real bounce for a small interior. Test the cost with `perf`.
  Godot's LightmapGI can't bake from a script, and CSG can't receive lightmaps, so don't use it.
- Volumetric fog makes light shafts. Use `Fixture(kind=window)` from outside a window opening.

### Props and 2D art

CC0 models: `asset search chair --type model`. Poly Haven models are realistic and fit the Source
look. Instance the `.gltf` as a child of the place scene. Run `wander info <path>` first: it shows the
size, whether the base sits at y = 0, and whether the file is a *set* of several variants laid out
side by side. Use `[editable path="..."]` in the `.tscn` to hide unwanted parts of an instanced
model. That is fine; just don't rewrite the model's own internals. Models have **no collision**.
Give anything the player shouldn't walk through a `StaticBody3D` + `BoxShape3D` (size from
`info`). `walk` builds its navmesh from visual meshes plus colliders, so it can walk "through"
props the player can, or route around props the player can't. Treat its results accordingly.

Poly Haven is thin on period and office props (no CRT or filing cabinet). Build those from a few
CSG boxes with good materials, and use `--art` images for their screens and labels.

GPT-image is best for concept art and for flat 2D in-game art: posters, paintings, signs, book
covers, labels, notes and backdrops seen through windows (`--art`). It is poor at tileable PBR
textures, so use CC0 texture libraries for those.

### Sound

Ambience, hum and bed streams are forced to loop at runtime, whatever their import flags say.
Footsteps come from `core/audio/footsteps/<kind>/`, chosen by the floor's `footstep` meta (Room
`footstep`). `AmbientZone` and `AudioStreamPlayer3D` handle ambience. A quiet room tone in every
space matters more than music. If no CC0 loop fits, ask the user, or synthesize one with ffmpeg
(brown noise plus a 50/60 Hz hum, filtered).

## Godot gotchas

- Run `./wander check <slug>` after editing any `.tscn` or `.gd`. Godot's parse errors are fatal,
  and the CLI aborts and prints them.
- GDScript can't infer types from `Dictionary` or `Array` values. Annotate them (`var x: float = d["w"]`).
- Kit `@tool` nodes regenerate their children on load. Those children aren't saved in the `.tscn`,
  so don't edit them in the scene file.
- A `.gltf` instance's root can be moved, rotated and scaled, but don't hand-edit its internals.
- Godot imports every image under `res://`. `_shots/` holds a `.gdignore`; keep big scratch files
  outside the project.

## Harness internals (when you need to extend it)

- `tools/wander/*.py`: the CLI. Each module has `register(subparsers)`.
- `core/harness/harness.gd`: an autoload, active only with `-- --harness=job.json`. Its tasks are
  shots, plan, walk, perf, sweep and bake. It writes `report.json` and PNGs.
- `tools/wander/godot.py`: runs Godot inside headless `cage`
  (`~/.local/opt/cage-root`, extracted without root). It kills Godot on fatal script errors and
  if it hangs at exit. Its header comment records the measurements behind what follows.
  - Lanes: three on the Arc GPU, handed out in arrival order through `.godot-queue.lock`. More
    lanes gain nothing, and pictures are bit-identical whatever runs beside them. The GPU uses
    system RAM (up to 2.5 GB per heavy place), so the second and third lanes wait while memory is
    short. Where an NVIDIA driver is installed (the old laptop) there is one lane per GPU instead,
    and a failed NVIDIA run is repeated on Intel.
  - Off-screen jobs (everything except `bake` and `perf --present`) do not present: the harness
    turns the render loop off and draws each frame itself, and Godot runs with `--fixed-fps 30`,
    so 60 settle frames are always 2 s of scene time whatever the machine load. `perf` (and
    `--sweep`, `--floor`, `--profile`) takes every lane plus the import lock, so no other
    render skews it; other agents' CPU work still can, and `perf` warns when it is high.
  - Presenting on Intel inside cage needs cage's GLES2 renderer: under its default pixman renderer
    the Vulkan surface is lost every frame (VK_ERROR_SURFACE_LOST_KHR). `bake` and `perf --present` get the GLES2 renderer (`godot.py` `_intel_present_env`).
  - The harness seeds Godot's global random generator (job `seed`, default 1), so Weather's gusts and
    fixture flicker repeat exactly: two runs of the same views give identical storm shots.
  - The first shot or perf view of a run first captures every ReflectionProbe in view
    (`_capture_probes_in_view`); otherwise `Indoors` ambient arrives late and a shot depends on
    the markers rendered before it.
  - The asset import before each run is skipped while a fingerprint of the tree matches the last
    clean import (`.godot/wander-import-stamp`). Editing an existing `.tscn` or `.tres` needs no
    import; a new or changed asset or script does (about 8 s, twice for a new asset).
  - Overrides: `WANDER_LANES=n` (lane count), `WANDER_GPU=intel` (one run alone), `WANDER_PRESENT=1`
    (old presenting loop), `WANDER_IMPORT=always` (force the import).
- Godot binary: `~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64` (override with `WANDER_GODOT`).
