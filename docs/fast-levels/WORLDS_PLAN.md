# Worlds: a repertoire for larger Myst-like places (plan, 2026-12-07)

## The user's direction (verbatim)
"dont worry too much about the scores - on the whole, feel free to finish up your stuff now, but
I'd think maybe also focus on building a repertoire for making larger environments similar to myst
(not so much the puzzles, but the worlds to explore). also ofc make sure we're making dilligent use
of existing assets and/or setups"

My reading: stop tuning quick-level scores. Build the parts and the method for an explorable world:
an island (or a few linked ones) 150–300 m across with 5–8 distinct landmarks, paths, vistas,
strange machines and quiet interiors; light interaction (switches, levers, doors), no puzzles.
Reuse before building: existing kit, modules, arctic-station work, downloaded and surveyed CC0 packs.

### Clarification from the user, same day (verbatim)
"yeah i guess i dont mean myst so much as i mean larger sweeping environments in general, where the
details of houses etc dont matter much. just tbc"

My reading, which **overrides the emphasis below**: the product is the landscape. Priority order is
(1) large shaped terrain with long sightlines (valleys, coasts, cliffs, hills, plains), (2) sky,
light, weather and distance (vistas at 300 m–1 km+, far ranges, horizon), (3) nature at scale
(trees, rock, grass, water), (4) paths worth walking and places to stand and look, (5) buildings
only as exteriors and silhouettes seen in the landscape: no furnished interiors needed. Work
package D shrinks to exterior-only landmarks; C (links, machines) drops to a small `Link` only;
A, B and vistas (design item 6) become the bulk. Area sizes grow: aim for a walkable 300–500 m
with a visible world well beyond it, and find out what the frame budget allows.

### Revision after Codex critique (2026-12-07): pilot first
Verdict was "proceed with the listed changes". Adopted, together with the clarification above:
- **Pilot before catalogue.** Work packages A–F below are superseded by three now, then decide:
  1. **Landscape pilot + terrain spike** (one owner of `core/kit/terrain.gd`, `snowfield.gd`,
     `scaffold.py`, harness): the smallest extension of existing Terrain against the Terrain3D
     add-on on the same sweeping landscape and route; reskinned shared cliff geometry
     (`ice_crevasse.gd`) tested before any new cliff tool; a branching route with authored
     waypoints; a terrain-aware plan image; Intel 1600×900 medium, median ≤ 40 ms and p95 reported
     on the longest vista. No stamp vocabulary, no automatic bridges.
  2. **One coherent nature set** (own directory, no core edits): a tree, a shrub, a rock/cliff
     family, shore/ground dressing, with far representations; cost measured at real density.
  3. **Sky and distance** (own files): what is seen beyond the walkable ground, and what fog
     distance the budget allows.
- No scene-size rule until measured (346 m is a single navmesh tile, not a limit). Links, actuators
  and machines deferred. Landmarks: existing exteriors only, as silhouettes.
- Success is judged by exploration: destinations you can see and want to reach, approaches,
  varied views, return routes, an affordable assembled scene. Not a reviewer score.
- Inventory correction: Terrain has been used at a 34 m island radius (`places/mod-stone`).

## What exists (inventory, 2026-12-07)
- Terrain (`core/kit/terrain.gd`): noise island/field on one height grid, flat pads, painted
  rectangles, scatter, one sea level. Proven at 14 m island radius only. No hand-shaped cliffs,
  coves, levels or carved paths.
- 40 modules (stone, curiosity, home, outdoor incl. lighthouse), facades, steel stairs/walkways,
  six Weather presets (`foggy_island` among them) + four PS1 looks, ~75 props, curios, ~30 loops.
- Interaction: door, slide door, light switch, note, narration, rail car + call box. Nothing loads
  another place; nothing generic moves a thing on a lever.
- Arctic-station wings (observatory sphere, tower, library, cavern, crevasse generator): place-private,
  liftable, arctic-skinned.
- `tools/quick/make.sh` + `wander scaffold` (layout TOML: socket joins, terrain, treeline, facade,
  props): proven on 3–7 module places.
- Surveyed, not brought in: Kenney Nature/Castle/Pirate/Factory kits, Quaternius ruins and nature,
  KayKit forest, Poly Haven themed sets (`pine_forest`, `project_lighthouse`, `smugglers_cove`,
  `the_shed`), ambientCG scanned rocks, Terrain3D and ProtonScatter add-ons, Freesound water loops.
  Downloaded PSX tree/nature/wall packs are in `~/.cache/wander-packs/`.
- Limits measured: frame budget binds first (per-pixel lights, fog distance; arctic 43–46 ms);
  one navmesh bake fits up to ~346 m square; region hiding gained nothing.

## Design
1. **A world is a few linked places, each a walkable area of 100–200 m, not one 400 m scene.**
   A `Link` node (a book, a door, a boat, a lift) fades out and loads another place at a named
   spawn. This keeps each place inside the frame budget and the navmesh limit, lets the quick
   pipeline build one area at a time, and lets a world grow by adding places. One island with
   5–8 landmarks is still the main unit.
2. **Shaped terrain from an image.** The island's form (cliffs, cove, plateau, saddle) is a
   heightmap PNG plus a splat/paint PNG, read by Terrain; paths are polylines in the layout that
   flatten, paint and (where steep) place steps or a bridge. Heightmaps are composed by a small
   tool from named stamps (plateau, cove, ridge, cliff, beach) so a builder writes ten lines, not
   pixels. Spike Terrain3D (MIT add-on) against extending `terrain.gd` first; choose on: works in
   the headless harness, walk/navmesh, triplanar library materials, PS1 style, effort.
3. **Landmarks placed by coordinates, not only by socket joins.** Layout gains `[[landmark]]`
   (a module group or prefab set down on a pad at a position and yaw) and `[[path]]` between them.
   Each landmark has an exterior worth seeing from afar and a cheap far silhouette.
4. **Nature from CC0 sets**: real trees and rocks (Poly Haven sets, ambientCG rocks for the Source
   look; Kenney/Quaternius/PSX packs through `kit-wrap` for the PS1 look), scattered by Terrain's
   existing scatter with draw distances.
5. **Light interaction**: one `Actuator` (lever, button, valve, crank) that plays an
   AnimationPlayer or calls a method on a target; 5–6 finished "machines" that use it (a gate, a
   drawbridge or rising walkway, a rotating beacon/orrery, a lift, a sluice, a generator that
   lights a path).
6. **Vistas**: per preset, a "far" variant (fog to ~300 m), distant islets and landmark
   silhouettes, checked against the frame budget.

## Work packages
- **A. Terrain and paths** (Opus): spike, then heightmap + stamps tool + `[[path]]`; a 150 m
  showroom island with a cove, a cliff walk, a plateau and a beach; walk + frame time.
- **B. Nature and rock** (Opus, Sonnet children): trees, cliffs, rocks, shore dressing, water
  variants (pond, stream, waterfall if cheap), water/stream loops; both looks; draw distances.
- **C. Links and machines** (Opus): `Link`, `Actuator`, machines, a linking-book prop, hub support;
  a two-place demo.
- **D. Landmarks** (Opus, Sonnet children): 8–10 landmark exteriors with interiors from existing
  modules and lifted arctic wings re-skinned (observatory, library, tower), Poly Haven sets,
  ruins, a bridge, long outdoor stairs, a dock/boathouse; far silhouettes.
- **E. Scaffold and guide** (after A–D): `[[landmark]]`, `[[path]]`, heightmap in the layout;
  `docs/fast-levels/WORLD.md` (one page, like QUICK.md); `make.sh --size world` with an Opus
  builder and a larger render budget.
- **F. Proof**: one island world from a one-paragraph idea, plus a second small linked place;
  judged from sheets and a walk by fresh eyes and then by the user in play.

A–D run in parallel now; E then F. Each package reports what it reused, what it downloaded, and
what it built new and why nothing existing would do.

## Out of scope
Puzzles and inventory, save games, streaming of one giant scene, new render features.
