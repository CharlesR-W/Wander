# Recipes: things that worked

A shared notebook for building agents. **Before you build something, search this file and
`assets/shared/`. After you solve something non-obvious, append a short recipe**, with the file
it lives in and one line on why it works. Keep entries short.

Use this index to choose a topic, then read only that file; search `docs/recipes/` for a specific detail. Append new recipes to the matching topic file, adding an index entry for a new topic.
Paths in code spans retain their original repository-root or scene-local meaning. Dated notes and superseded advice are preserved verbatim.

- [assets-and-examples.md](recipes/assets-and-examples.md): Stock assets, the night-office worked example, and other legal sources. Read before making or downloading assets.
- [materials.md](recipes/materials.md): Wall grime, screen emission and moving textures. Read when setting up materials.
- [lighting-and-frame-time.md](recipes/lighting-and-frame-time.md): Light composition, profiling commands and measured GPU costs. Read when lighting or reducing frame time.
- [sound.md](recipes/sound.md): Loops, levels, Arctic ambience, footsteps, and per-place music (`Place.music`, Music bus, M mutes; shared CC BY tracks). Read when adding sound or music.
- [interaction.md](recipes/interaction.md): Switches, airlock doors, rail cars and call boxes, with scene snippets. Read when wiring interactions or boarding waypoints.
- [structural-steel.md](recipes/structural-steel.md): Walkways, stairs, rails and ladders. Read when building steel circulation routes.
- [fast-levels/OUTDOORS.md](fast-levels/OUTDOORS.md): Environment presets, Terrain (island/field, water, grass, rocks), Treeline, Facade, outdoor modules. Read when building any outdoor place.
- [landmarks.md](recipes/landmarks.md): Exterior-only landmark prefabs (lighthouse, fort, stones, bridge, wreck, windmill, turbine, mast, barn, chapel), the near/far switch and the lmkit generator. Read when placing buildings in a big landscape.
- [weather-and-polar.md](recipes/weather-and-polar.md): Weather states, Indoors, fog, snowfields and drifts. Read when building polar exteriors or sheltered interiors.
- [glass-vaults.md](recipes/glass-vaults.md): GlassVault junctions, glazing and banked snow. Read when building glazed halls.
- [nature.md](recipes/nature.md): Trees with impostors, rocks, cliffs, ground cover and NatureScatter, with their measured costs. Read when building outdoor landscapes or scattering vegetation.
- [water.md](recipes/water.md): Lakes, tarns and pools at any height, rivers along a polyline, waterfalls; wading, sound, cutting beds, cost. Read when a landscape needs water above sea level.
- [volcanic.md](recipes/volcanic.md): Volcanic ground (black sand, moss, rust, lava rock), basalt columns (organ-pipe walls, walkable causeways, islands, towers), lava boulders, steam vents, hot springs, crater lake, the caldera landform. Read when building volcanic or basalt land.
- [desert.md](recipes/desert.md): Red-rock desert kit: sandstone/sand/cracked-earth ground material, mesa + slot canyon + oasis basin landform, desert light (vista_desert, dusk), palms, reeds, scrub, dead wood, air and sound. Read when building a desert or canyon.
- [ambient-life.md](recipes/ambient-life.md): Wind in grass and plants, cloud shadows, birds, motes, fluff, leaves, mist, spray, surf, slow sun drift; motion strips. Read when an outdoor place looks still.
- [traversal.md](recipes/traversal.md): Rope and plank bridges between two points, boardwalks, cliff steps and switchbacks, climbable ladders, rope/chain rails, cairns and waymarks, a field gate, levers/cranks (Actuator) and a drawbridge; worn and repaired variants. Read when a route has to cross, climb or be followed.
- [events.md](recipes/events.md): Things that happen, as scene data: Sequence (timed tween/set/sound/call/fire/weather steps), TriggerZone, GazeTrigger, Actuator wiring, and set pieces (rising stones, lantern line, stone door, beacon, bell, water drain, startled flock, time shift); before/after shots and walking over what an event makes. Read when the world should answer the player.
- [relics.md](recipes/relics.md): Relics, a past written into the land: colossal doorway (with a portal sky), half-sunk stone rings, stairs to nothing or into water, obelisks and avenues, lantern/instrument/mast lines, winch, aqueduct, beacon tower, bells, colossal statues, a camp; kept/abandoned/ancient and moss/sand/snow/ash on one shader; driving them from the events kit; arranging them to imply a past. Read when a landscape needs destinations with a story.
- [rail-ride.md](recipes/rail-ride.md): A narrow-gauge line on a landscape (railbed.py cuts the bed in the landform; RailLine lays track, tall and low viaducts, lined tunnels through a heightfield, halts on platforms or piers, poles, signals) and an inspection car to ride between named halts, with arrived/passed signals for the events kit and `walk` riding it. Read when a place needs a railway or a ride.
- [rock-forms.md](recipes/rock-forms.md): Caves through a hillside (trench + lid, mouths, bends, a chamber with a skylight, chained prefabs), natural arches, sea stacks and pillars with a flat top for a monument, overhangs, slot-canyon walls; re-skinnable rock. Read when a landscape needs rock a height map can't make.
- [floating-isles.md](recipes/floating-isles.md): Floating islands of turf and rock (FloatingIsland: lobed top with paths and pads, stratified cliff, ragged underside, roots, stalactites; a rock spire; cheap decor isles), the IsleSet ground that bridges, relics and scatter use, VoidReturn for falls, and the CloudSea deck below. Read when a place floats in the sky.
- [orrery.md](recipes/orrery.md): The enormous walkable brass orrery prefab (one `[[prop]]` line): exports, route, the lever event, and why spiral stairs need slope < 0.5 and layered nav regions under `walk`. Read when placing it or building big walkable machines.
- [props-and-furniture.md](recipes/props-and-furniture.md): ShelfRun, books and the shared reading furniture. Read when furnishing rooms or libraries.
- [readables.md](recipes/readables.md): Quote cards (verified Latin/Greek), handwritten notes and log sheets, station labels, all set in real fonts; legibility sizes; quotes are rare and the resident's notes carry the load. Read before putting any text in a place.
- [ice.md](recipes/ice.md): Ice materials, caves, caverns, formations, crevasses, floods and environment zones. Read when building with the ice kit.
- [glacier.md](recipes/glacier.md): Glacier kit: crevassed glacier tongue over a map Terrain, an ice step with a cave, see-through ice with a ship frozen in it, refuge hut, the glacier valley landform, sound. Read when a landscape needs a glacier or something seen inside ice.
- [deep-forest.md](recipes/deep-forest.md): Deep ancient broadleaf forest: giant trees (buttresses, moss, collision), a leaf-sheet canopy with clearings, far trunks, dappled sun and god rays (SunPatch), a walkable fallen-trunk bridge, understory logs/stumps/ferns/fungi/hanging moss, the misty forest look; a clearing recipe and measured cost. Read when a place is in a wood.
- [forest-dwelling.md](recipes/forest-dwelling.md): Spiral stair round a giant trunk to a ring deck, a trunk door, hanging glass lanterns (one or a cloud of hundreds) lit by the events kit. Read when a forest is lived in.
- [arctic-arrival.md](recipes/arctic-arrival.md): Arrival doors, thresholds, wind, glass and boundary poles. Read when changing the arrival wing or diagnosing snowy doorways.
- [arctic-commons.md](recipes/arctic-commons.md): Commons lighting, materials, glazing, curtains and furniture. Read when changing the commons wing.
- [arctic-l1.md](recipes/arctic-l1.md): L-1 light wells, underground rooms, finishes and sound. Read when changing L-1; its doorway note refers to the arrival topic.
- [arctic-library.md](recipes/arctic-library.md): Library arms through the lighting-budget pass, shelving, snow, fog and Intel probe corruption. Read when changing the library nave or galleries.
- [arctic-library-centre.md](recipes/arctic-library-centre.md): Centre-wing interfaces, stairs, sunken floors, materials and furniture overrides. Read when changing the library centre.
- [arctic-observatory.md](recipes/arctic-observatory.md): Dome, maze, glass deck, helix navigation, snow shaders and light costs. Read when changing the observatory or diagnosing its navigation.
- [arctic-tower.md](recipes/arctic-tower.md): Shaft stairs, lookout, beacons, lighting and drifts. Read when changing the tower.
- [arctic-far-room.md](recipes/arctic-far-room.md): Far-room interface and revisions, panels, storm glass, window light and open-snow placement. Read when changing the far room.
- [arctic-cavern.md](recipes/arctic-cavern.md): Cavern wing revisions, airlocks, lighting, reverb, passages and elevated rooms. Read when changing the cavern wing.
- [arctic-crossing.md](recipes/arctic-crossing.md): The rail line along the crevasse (and the retired short crossing), moving-car views, navigation rebakes, crevasses and beacons. Read when changing the rail route.
- [arctic-assembly.md](recipes/arctic-assembly.md): The station's master place (long rail line) and large-route navmesh tiling. Read when editing the master place or diagnosing large walk bakes.

- Don't rip assets from commercial games (Source/HL2 etc.): their licences don't allow it.
Record every non-CC0 asset's licence and author in `assets/LICENSES.csv`.


- **No clearcoat (2026-12-06).** `clearcoat_enabled = true` produces NaN/Inf pixels on the Intel UHD 630
  (the player's GPU) that TAA history and glow spread into a white/magenta blob; NVIDIA renders are
  clean, so pin `WANDER_GPU=intel` when checking. It is off in `furniture_oak`, `furniture_walnut` and
  `l1_oak_furn`. Don't enable clearcoat in any material; lower roughness instead.
- **Pause-menu teleports (2026-12-10).** A marker with `kind = "teleport"`, `label = "Library"`, `order = 5`,
  `aim = true`, `aim_at` = where to face, placed at floor level, clear of door swings and props. The pause
  menu shows "Go to…" only when the place has any (in any instanced wing). `Place.teleport()` emits
  `Wander.player_teleported`: RailCar (idle) snaps to the dock nearest the landing, VoidReturn/FallReturn
  take the landing as their safe spot; Area3D zones, music polling and Weather need nothing. Verify with
  `wander teleports <slug>` (all `ok`, then look at `sheet.png`).
- `assets/shared/props/ice/icicle_fringe.gd` + `materials/icicle.tres`: icicle curtains or spikes along a polyline (one MultiMesh, faintly glowing); see recipes/arctic-cavern.md "cavern v3".
- `assets/shared/audio/ambience/ride_*_loop.ogg` + `sfx/ride_*`: weight layers for a slow heavy car (RailCar `Rumble`/`Strain`/`Joint`/`Creak`/`Jolt`/`Settle`, `exact_ride_levels`); see recipes/sound.md "A heavy car".
