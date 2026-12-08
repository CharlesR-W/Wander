# Fast levels from pre-made parts: asset and approach survey

Surveyed 2026-12-07 by four research agents plus a synthesis pass. Licences were read on each source
page or in the downloaded `License.txt`. Anything not confirmed that way is marked *unverified*.
Nothing large was downloaded, and nothing was rendered or measured with `wander perf`, so every cost
below is an expectation, not a measurement. The full per-source tables, with quoted licence text, are
in `survey/`:

- `survey/A_kenney_quaternius_kaykit.md`: Kenney, Quaternius, KayKit, Poly Pizza
- `survey/B_retro_cc0_shaders.md`: itch.io and OpenGameArt retro packs, Sketchfab, Poly Haven and ambientCG, and Godot 4 shaders
- `survey/C_authoring_tools_prior_art.md`: func_godot, GridMap, Terrain3D, addons, an approach comparison, and LLM level-generation prior art
- `survey/D_audio.md`: sound and music, licence verdicts, and a per-environment ambience plan

---

## Recommendation

**Build two style kits first: "Retro PS1" and "Toybox low-poly".** Build them both the same way,
as **socketed module scenes on a grid**, wrapped once and reused. That is what makes "a cute
Myst-like island in an hour or two" feasible.

### 1. Retro PS1 (build first)

The look: low-poly geometry, 64–128 px nearest-filtered textures, vertex lighting, a low-resolution
render upscaled with nearest filtering, and depth fog.

- **Why first.** It is the cheapest look to render on the UHD 630, it hides mismatches between packs,
  and the user likes it. Of the stylised options it is the nearest to Wander's "real materials" spirit:
  the textures are still brick, plaster and wood, only crunchy.
- **What it suits.** Myst-like islands, houses, villages, dungeons, sewers and metro stations, and
  liminal or eerie places.

### 2. Toybox low-poly

The look: KayKit and Kenney palette-atlas models, flat or gently gradient-shaded, under one sun and
soft ambient light.

- **Why second.** It is the "cute" option. KayKit packs share one scale and one atlas convention.
  Every piece is a single material, the downloads are tiny, and per-pixel cost is minimal.
- **What it suits.** Cute islands, forests, dungeons, cosy interiors and small towns.

### What to keep doing

Keep the current Source-like realistic look for hand-made hero places. Making it modular is
worthwhile, but its parts have to be built from the kit (there is no CC0 realistic modular
architecture), so it can't be "fast" in the same way. See Style C.

### The authoring approach

Use **socketed modules**: room, corridor, stair and terrain-tile scenes on a fixed grid, each with
named door sockets, instanced in the place `.tscn` at grid positions and 90° yaws. Add a small
socket checker, and keep `Room`/CSG for one-off rooms.

- **Islands.** Use a `Heightfield` kit node fed by a numpy-generated 16-bit PNG, a cheap water
  shader, and scattered props.
- **GridMap.** Use it only behind a readable text source and an encoder.
- **func_godot.** Use it only if the user wants to draw levels in TrenchBroom.

### What has to be built (one-time work)

1. **A kit wrapper step.** Every pack piece becomes a `.tscn` holding:
   - the glTF;
   - a box or trimesh `StaticBody3D`. **No free pack ships collision**;
   - a scale normalised to Wander metres;
   - sockets.

   Then shoot a contact sheet so agents choose pieces by picture. A small `wander kit wrap <pack>`
   could generate the wrappers, and a human or agent pass would fix the odd piece.
2. **A per-place render path for Retro PS1:**
   - a SubViewport at about 1/3 resolution with nearest upscaling;
   - per-material vertex shading;
   - the PSX shader.

   Check `shots` and `perf` against it before committing, because the harness renders from marker
   cameras and must see through the SubViewport.
3. **A `Heightfield` node** (about 100 lines, the same pattern as `snowfield.gd`), and a socket
   checker (about 100 lines).
4. **The ambience library** (D, §3): about 8 environment beds plus new footstep kinds `stone`,
   `sand` and `water`, and a real `gravel` set.

Downloads for both kits plus audio come to **about 225 MB** (about 330 MB with the optional packs) (lists below).

---

## Download lists, in fetch order

All links were checked on 2026-12-07. Sizes are the zip sizes stated by the source page or its
download headers. Kenney and itch downloads can be scripted: see the A appendix for the token flows.

### Kit A: Retro PS1 (about 95 MB, plus 106 MB optional)

| # | Pack | URL | Size | Licence (as quoted) | Why |
|---|---|---|---|---|---|
| 1 | MenacingMecha godot-psx-style-demo (v2, Godot 4) | github.com/MenacingMecha/godot-psx-style-demo | small (git) | MIT ("MIT License … Copyright (c) 2020 MenacingMecha") | snapping, affine mapping, dither, colour depth, fog, SubViewport setup |
| 2 | Zorochase Ultimate Retro Shader Collection | godotshaders.com/shader/ultimate-retro-shader-collection-for-godot-4/ | small | MIT ("…code snippets in this post are under MIT license") | N64 3-point filtering, per-vertex fog, SM64 scrolling sky |
| 3 | Kenney Retro Fantasy Kit 2.0 | kenney.nl/assets/retro-fantasy-kit | 2.0 MB | CC0 | 100 pixel-textured castle and town pieces: walls, floors, roofs, stairs, ladders, fences |
| 4 | Kenney Retro Urban Kit 2.0 | kenney.nl/assets/retro-urban-kit | 2.2 MB | CC0 | 120 pixel-textured urban pieces |
| 5 | Kenney Retro Textures Fantasy | opengameart.org/content/retro-textures-fantasy | small | CC0 | 115 64×64 textures that match items 3 and 4 |
| 6 | Screaming Brain Tiny Texture Packs 1, 2 and 3 (128 px), Mini Pack 1 Tile Floors, Horror pack | screamingbrainstudios.itch.io | ≈30 MB at 128 px | CC0 ("released under the CC0/Public Domain license") | about 700 tiling 128 px materials; grime decals |
| 7 | Fertile Soil Modular House | opengameart.org/content/modular-house-3d-models | 1.3 MB | CC0 (OGA "License(s): CC0") | **Metric 1 m grid** (verified): walls, doorways, stairs, kitchen and bath, furniture. Flat colour, so retexture with item 6. Door 0.8 × 1.9 m |
| 8 | Elegant Crow Retro Modular House Pack | elegantcrow.itch.io/retro-modular-house-pack | 2.3 MB | CC0; "All textures come from AmbientCG.com" | 170+ walls, doors, windows, roofs (FBX) |
| 9 | Elegant Crow Retro House Pack | elegantcrow.itch.io/retro-house-pack | 33 MB | CC0 | 5 complete houses with interiors (GLB) |
| 10 | Elegant Crow Retro PSX Tree Pack and Retro PSX Nature Pack | elegantcrow.itch.io/psx-retro-style-tree-pack, …/retro-psx-nature-pack | 1.2 + 5.8 MB | CC0 | 36 trees of about 52 tris, bushes, grass, 4 seasons |
| 11 | valsekamerplant PSX Walls & Fences | valsekamerplant.itch.io/psx-style-walls-fences | 14 MB | CC0 ("released under the CC0/Public Domain license") | 79 walls, fences and gates (GLB) |
| 12 | Low poly water and Simple Sky with Noise Clouds shaders | godotshaders.com/shader/low-poly-water/, godotshaders.com/?p=4934 | tiny | CC0 (per post) | cheap island water and sky |
| 13 | *Optional:* Oxygen PS-Style Modular Dungeon | oxygen3d.itch.io/ps-style-dungeon-asset-pack | 1.5 MB | CC0 (row); ambientCG textures | about 112 dungeon pieces |
| 14 | *Optional:* valsekamerplant PSX Urban Stacked and PSX Office | valsekamerplant.itch.io | 84 + 20 MB | CC0 | town blocks on an 8 m road grid; 90s office |

**Hold back** Elbolilloduro's House, Metro and Gas Station packs. They are excellent and CC0 on
itch, but they state that their textures come from Textures.com, which forbids redistribution, so
they are unsafe to commit to a public repo. DissonantVoid's PSX interior kit is the best house kit
found, but its custom licence forbids redistribution.

### Kit B: Toybox low-poly (about 80 MB)

| # | Pack | URL | Size | Licence | Why |
|---|---|---|---|---|---|
| 1 | KayKit Forest Nature Pack | kaylousberg.itch.io/kaykit-forest | 6.4 MB | CC0 ("Creative Commons Zero v1.0 Universal") | 100+ trees, rocks, bushes, grass |
| 2 | Kenney Nature Kit | kenney.nl/assets/nature-kit | 10.5 MB | CC0 | 330 pieces: cliffs, paths, bridges, fences, tents, rocks. Largest nature set |
| 3 | Kenney Pirate Kit 2.1 | kenney.nl/assets/pirate-kit | 3.2 MB | CC0 | island tiles, palms, docks, boats, props |
| 4 | KayKit Dungeon Pack 1.1 | kaylousberg.itch.io/kaykit-dungeon-pack | 32.9 MB | CC0 | about 200 walls, floors, stairs, ceilings and props; the best walkable toy kit. Modules about 4 m (*inferred*) |
| 5 | KayKit Furniture Bits, Mixed Bag 1 and 2, Prototype Bits | kaylousberg.itch.io/{furniture-bits,mixed-bag-1,mixed-bag-2,prototype-bits} | 3.8 + 5.7 + 5.7 + 5.0 MB | CC0 | interiors, odd props (lighthouse, stove, frames), blockout walls and stairs |
| 6 | Kenney Furniture Kit and Building Kit | kenney.nl/assets/furniture-kit, …/building-kit | 5.1 + 1.6 MB | CC0 | 140 furniture pieces; 80 interior walls, windows, doors and stairs |
| 7 | Malcolmnixon/KayKitDungeon (reference only) | github.com/Malcolmnixon/KayKitDungeon | small | MIT code, CC0 assets | a worked Godot port with colliders and a MeshLibrary: copy its collider approach |
| 8 | *Optional:* Quaternius Ultimate House Interior / Ultimate Nature | quaternius.com/packs/ultimatehomeinterior.html, …/ultimatenature.html | small (Google Drive, manual) | CC0 | flat-colour interiors and nature. Drive refused scripted downloads today |

Kenney and KayKit use **different and inconsistent scales**. The Kenney dungeon is a heroic 4 m
grid with 4.2 m walls, the Kenney City kits are 1-unit miniatures, and KayKit is consistent within
itself. Normalise scale once, in the wrapper scenes, never per place.

### Shared by both: sound (about 50 MB of CC0 sources, baked to much less)

| # | Source | URL | Licence | Gives |
|---|---|---|---|---|
| 1 | Kenney audio: Impact, RPG, Interface, UI and Sci-fi Sounds | kenney.nl/assets/category:Audio | CC0 (`License.txt`) | doors, creaks, latches, UI, sci-fi doors and hums. The sci-fi "loops" click, so crossfade them. About 9 MB |
| 2 | brooto Sea Waves Ambience | itch.io (brooto) | CC0 (row) | seamless beach and rocky-shore loops: **the island bed** |
| 3 | Nox_Sound packs: Ambiances (26791), Footsteps (29889), Atmosphere (37670) | freesound.org/people/Nox_Sound/ | CC0 (every sound) | 42 loops (cave, crickets, forest wind, streams, rain, traffic, campfire) and 22 footstep surfaces. Take the HQ OGG previews through the existing API key |
| 4 | rubberduck "100 CC0 SFX" #1 and #2, "30 CC0 SFX loops", "40 CC0 water/splash" | opengameart.org (rubberduck) | CC0 (OGA) | doors, wet and wood steps, water and machine loops |
| 5 | OGA footsteps: Fantozzi (grass, sand, stone), Corsica_S (42 snow and gravel), Thimras (metal) | opengameart.org | CC0 (per item; check each page, because OGA's filter leaks) | new `stone`, `sand` and real `gravel` kinds |
| 6 | JaggedStone Loopable Dungeon Ambience | opengameart.org | CC0 | dungeon bed |

**Excluded for a public repo:**

- **Sonniss GDC bundles.** The v2.0 licence forbids supplying the sounds "as sound effects … as part
  of a … asset pack, project template", modified or not. Use them only locally, gitignored.
- **Pixabay.** Not CC0, and it bans standalone redistribution and bulk copying.
- **BBC RemArc.** Non-commercial only.
- **Sound-Ideas.** A paid library.

---

## 1. What exists: summary tables

### 1a. Modular environment kits

Unless marked, every pack below is **CC0** and ships **no collision**. "Grid" is measured only where
the A or B appendix says so.

| Pack | Maker / URL | Style | Contents | Pieces | Grid / scale | Format | Size |
|---|---|---|---|---|---|---|---|
| Modular Dungeon Kit 2.1 | Kenney / kenney.nl/assets/modular-dungeon-kit | pastel palette atlas, 2 variations | corridors, rooms, stairs, gates, animated door | 40 | **4 m, walls 4.2 m (measured)**: heroic, scale ×0.6–0.7 | GLB/FBX/OBJ | 6.9 MB |
| Modular Space Kit / Modular Cave Kit | Kenney | same series | sci-fi rooms; cave tiles | 40 / 40 | probably 4 m (*unverified*) | GLB/FBX/OBJ | 7.0 / 7.0 MB |
| Building Kit | Kenney | grey and white plus wood | interior and exterior walls, windows, doors, arches, stairs, railings | 80 | *unverified* | GLB/FBX/OBJ | 1.6 MB |
| Space Station Kit | Kenney | lilac and orange | sci-fi interior walls, floors, doors, stairs, props | 90 | *unverified* | GLB/FBX/OBJ | 1.8 MB |
| Retro Fantasy / Retro Urban Kit | Kenney | **pixel-textured, PS1-like** | castle and town; urban | 100 / 120 | *unverified* | GLB/FBX/OBJ | 2.0 / 2.2 MB |
| Castle, Fantasy Town, Modular Buildings | Kenney | palette | exteriors | 75 / 160 / 100 | tabletop | GLB/FBX/OBJ | 2–4 MB |
| City Kits (Suburban, Commercial, Industrial, Roads) | Kenney | palette | whole buildings, roads | 40–90 | **1-unit miniature (measured)** | GLB/FBX/OBJ | 3–5 MB |
| Dungeon Pack 1.1 | KayKit / kaylousberg.itch.io/kaykit-dungeon-pack | 1024² gradient atlas, chunky | walls (doorway, window, arched), floors, 6+ stairs, ceiling, pillars, props | ≈200 | about 4 m (*inferred*) | glTF/FBX/OBJ | 32.9 MB |
| Prototype Bits 1.1 | KayKit | grey blockout + textured | walls, doorways, slopes, stairs, beams | 64+ | KayKit-consistent | glTF/FBX/OBJ | 5.0 MB |
| Medieval Village MegaKit (Standard tier) | Quaternius / itch | **textured, painterly** | timber and stone walls, roofs, floors, stairs, doors, windows | 176 of 304 free | *unverified* | glTF/FBX/OBJ | 153 MB |
| Modular Sci-Fi MegaKit (Standard tier) | Quaternius / itch | textured | walls, floors, columns, door frames, stairs | 190 of 277 free | *unverified* | glTF/FBX/OBJ | 46 MB |
| Downtown City MegaKit (Standard tier) | Quaternius / itch | textured | brick facade modules, roads | 153 of 315 free | *unverified* | glTF/FBX | 223 MB |
| Ultimate Modular Ruins / Ultimate Modular Sci-Fi / Ultimate House Interior | Quaternius / Google Drive | flat colour | arches and columns; sci-fi interior; 123 home furniture and fittings | 90 / 46 / 123 | *unverified* | FBX/OBJ/Blend | small, manual download |
| Fertile Soil Modular House (+ Dungeon, Temple) | OGA | flat colour | walls, doorways, stairs, kitchen and bath, furniture | 120 | **1 m metric (measured)** | OBJ+MTL | 1.3 MB |
| Elegant Crow Retro Modular House / Retro House Pack | itch | PS1, ambientCG textures | walls, doors, windows, roofs / 5 full houses | 170+ / 5 | *unverified* | FBX / FBX, GLB, OBJ | 2.3 / 33 MB |
| valsekamerplant PSX Walls & Fences / Urban Stacked / Office / Going Medieval | itch | PS1 | walls and fences / town / 90s office / medieval blocks | 79 / 200+ / 75+ / 172+ | roads 8 m, buildings 3 m (author) | GLB/FBX | 14 / 84 / 20 / 61 MB |
| Oxygen PS-Style Modular Dungeon | itch | PS1, ambientCG | walls, floors, doors, columns, braziers | ≈112 | *unverified* | OBJ/FBX/blend | 1.5 MB |
| chilly_durango Retro Medieval Building Kit | itch | 16-colour, 256 px | walls, floors, roof, stairs, door, fireplace, furniture | ≈48 | *unverified* | **.blend only** | 0.9 MB |
| domi236 PSX Houses | itch | PS1 | houses, **collision geometry stated** | n/s | n/s | n/s | 1.6 MB |
| godgoldfear PSX Industrial | itch | PS1 | floors, walls, bridges, pipes | 76 | n/s | FBX/GLB | 3.1 MB, **CC-BY 4.0** |

### 1b. Props and nature

| Pack | Licence | Contents | Size |
|---|---|---|---|
| Kenney Nature Kit | CC0 | 330 trees, rocks, cliffs, paths, fences, bridges | 10.5 MB |
| Kenney Furniture / Food / Survival / Pirate / Graveyard / Holiday kits | CC0 | 70–200 each | 2–5 MB each |
| KayKit Forest Nature / Furniture Bits / Restaurant Bits / Mixed Bags / Halloween Bits | CC0 | 50–144 each | 4–11 MB each |
| Quaternius Stylized Nature MegaKit / Fantasy Props MegaKit (Standard tiers) | CC0 | 68 / 94 free, textured | 99 / 143 MB |
| Elegant Crow PSX Tree / Nature packs | CC0 | about 52-tri trees, bushes, grass | 1.2 / 5.8 MB |
| Newc42 PSX 2000's Nostalgia; Flipperside Soviet Apartment Props; Lurid Dream PSX Shipyard; Kkryy interior, street and forest packs; Daniel Jurys PSX Derelict Furniture | CC0 | small PS1 prop sets | 1.7–15 MB |
| Poly Haven models (522) | CC0 | photoreal props, plus themed mini-kits (`the_shed`, `smugglers_cove`, `project_lighthouse`, `pine_forest`) | per model |
| Poly Pizza (10,800+ models) | per model: CC0 or **CC-BY 3.0** | single props via API (`License=1` gives CC0 only); needs a free API key; no scraping | per model |
| Sketchfab | CC0 is mostly museum scans of 50k–2M faces. PSX game sets are mostly **CC-BY 4.0** (vanillao03 doors, McPato PS1 interior) | hero props only | — |

### 1c. Textures

| Source | Licence | Notes |
|---|---|---|
| Screaming Brain Tiny Texture Packs 1–3, Horror, Tile Floors | CC0 | about 700 textures at 128/256/512 px |
| Aquilarius Retro Textures | CC0 | 60, 128 px, Quake palette |
| Foxtex Complete | CC0 | 4000+, 1.3 GB: cherry-pick only |
| Kenney Retro Textures Fantasy (OGA) | CC0 | 115 at 64×64 |
| ambientCG and Poly Haven | CC0 | already wired into `wander asset`. Albedo only, downscaled to 128 px and nearest-filtered, gives a consistent retro set at true physical scale |

---

## 2. Sound

See the D appendix for the full inventory and the per-environment plan.

- **Core sources:** Kenney audio (CC0), Freesound filtered to CC0, OpenGameArt (check each page's own
  licence), and brooto's beach loop.
- **The best single Freesound source is Nox_Sound** (all CC0, made for games). kyles, felix.blume,
  TRP and craigsmith are almost entirely CC0.
- **Credit-required (CC-BY):** Kevin MacLeod, JC Sounds Nature Ambient, and congusbongus footsteps.
  Allowed, but keep them out of the CC0 core.
- **Exclude:** Sonniss, Pixabay, BBC and Sound-Ideas, for the reasons given above.
- **Synthesise rather than source:** cave drips, single crickets, sci-fi hum and fan stacks, wind
  beds and distant city rumble. Keep **rain** as a recording, because filtered noise sounds fake.
- **Calm CC0 music is thin.** cynicmusic (OGA), Komiku and HoliznaCC0 are the best bets, and they
  need the user's ear.

---

## 3. Style kits

| | **A. Retro PS1** | **B. Toybox low-poly** | **C. Source-realistic, modular** | **D. Painterly (Quaternius MegaKits)** |
|---|---|---|---|---|
| Packs | Kenney Retro Fantasy/Urban; Fertile Soil house; Elegant Crow house and nature; valsekamerplant walls; Screaming Brain textures; downscaled ambientCG albedo | KayKit Dungeon, Forest, Furniture, Mixed Bags, Prototype; Kenney Nature, Pirate, Furniture, Building | Today's kit (`Room`, Fixture, CSG) + Poly Haven/ambientCG + assets/shared props, wrapped as socketed modules | Medieval Village, Stylized Nature, Fantasy Props, Modular Sci-Fi MegaKits |
| How well they mix | **Well.** Low texel density and nearest filtering hide differences. Retexturing flat-colour kits (Fertile Soil) with the shared 128 px set unifies them. Scales differ, so normalise in the wrappers | **Well within KayKit** (one scale, one atlas style). Kenney is pastel against KayKit's saturated look, and Kenney's scale varies by kit. Recolour atlases to a shared palette if they clash | Already coherent (triplanar materials at physical scale) | Good within the MegaKits (shared texture sets). Mixes poorly with A and B |
| What's missing | Collision everywhere; verified grid sizes for itch kits; a metric door (Fertile Soil's is 0.8 × 1.9); interior props beyond small sets; glTF conversion of the FBX-only and .blend-only packs | Collision; sockets; real-scale doors (KayKit and Kenney are chunky and oversized); island ground (the Pirate Kit tiles are tabletop) | **There is no CC0 modular realistic architecture.** Modules must be built from `Room`/CSG, so first-time builds are slow and only later reuse is fast | Collision (only the paid Source tier has it); the full kits are paid; downloads are large (100–220 MB each) |
| Expected cost on UHD 630 (*unmeasured*) | **Lowest.** About 1/3-resolution SubViewport (9–16× fewer shaded pixels than native), vertex lighting, depth fog instead of volumetric, no SSAO or glow needed | **Low.** One material per pack, 1–10k tris per piece. One directional light (+1 shadow cascade) + ambient; vertex shading optional. Flat-shading tricks are about free | **As today:** night-office 32–35 ms at medium; per-pixel light count dominates | **Medium.** Textured PBR-ish materials, more texture fetches; similar to C minus the many lights |
| Suits | Myst-like island, house, village, dungeon, sewer/metro, liminal and eerie | cute island, forest, dungeon, cosy interior, toy town | night interiors, offices, institutional and atmospheric places (the current brief) | fairy-tale village, fantasy interior, Ghibli-ish forest |

C is worth doing gradually: whenever a place builds a corridor or room that could recur, save it as a
module. D is good-looking, but it is heavier, part-paid and a poor mixer, so it is the last of the
four to build.

---

## 4. Rendering tricks per style (permissive licences)

**Built into the engine** (Godot 4.7 docs; nothing to license):

- **Per-vertex shading.** Set `shading_mode = SHADING_MODE_PER_VERTEX` per material, or the
  project-wide `rendering/shading/overrides/force_vertex_shading`. The docs say it "can increase
  performance a lot". Use it **per material, not project-wide**, because realistic places share the
  project. Large quads light poorly, so subdivide floors and walls.
- **Low-resolution render.** A `SubViewportContainer` with `stretch_shrink` 3–4 and
  `texture_filter = nearest`. Godot's `scaling_3d_mode` has no nearest mode. This is the largest win
  on per-pixel cost.
- **Depth and height fog.** `FOG_MODE_DEPTH` plus `fog_height_density` cost about nothing, against
  volumetric fog's froxel cost. They also let `Camera3D.far` come down.
- **Skies.** `ProceduralSkyMaterial` or a painted `PanoramaSkyMaterial` are cheap.
- **Faceted flat shading.** `NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)))` in a spatial
  shader, or split normals on import.

**Shaders and addons:**

| Use | Pick | Licence | Notes |
|---|---|---|---|
| PS1 look | MenacingMecha godot-psx-style-demo v2 | MIT | Godot 4 only; snapping, affine mapping, dither, colour depth, fog |
| PS1 / N64 extras | Zorochase Ultimate Retro Shader Collection | MIT | all renderers; N64 3-point filtering; SM64 scrolling sky |
| Retrofit existing materials | scolastico psx_visuals_gd4 | MIT | auto-swaps `StandardMaterial3D` for PSX shaders at runtime through global uniforms |
| Drop-in for 4.7 | PSX Look Free | **CC BY 4.0** | 4.3–4.7, `PSXScreen` nearest upscale, level material converter; attribution needed |
| Post dither / colour limit | GEG PSX-Style Camera Shader; Grau PS1 post-processing | MIT; CC0 | one full-screen pass |
| Toon | Flexible Toon Shader (Godot 4 port) | MIT | a custom `light()` per light per pixel is **more expensive** than standard materials; for B, prefer unshaded or vertex-lit palette materials |
| Sky | Simple Sky with Noise Clouds | CC0 | cheap. Avoid GDQuest's Stylized Sky (ray-marched; its textures are CC-BY-NC-SA). Sky3D (MIT) only with a fixed time of day |
| Water | Low poly water (Verssales) | CC0 | vertex waves, faceted. On 4.3+ it needs a `hint_depth_texture` uniform. Boujie Water (MIT, Gerstner) for a nicer shore. Avoid screen-texture toon water and the FFT ocean on this GPU |
| Foliage | Stylized MultiMesh Grass; vertex-paint wind sway | CC0; MIT | ProtonScatter (MIT) places the instances |
| Terrain (if a heightfield isn't enough) | Terrain3D 1.1 | MIT | supports 4.5–4.8, has a `lightweight` shader for low-end GPUs; data is binary, so the agent writes heightmap images |

---

## 5. Authoring approach for a text-editing agent

| | (a) Socketed modules on a grid | (b) GridMap + MeshLibrary | (c) `.map` via func_godot | (d) Parametric `Room` + props (today) |
|---|---|---|---|---|
| Coordinate reliability | **High.** Grid multiples and 90° yaws; a checker can prove every socket meets a partner | High cells, but rotations are opaque 0–23 indices | Low to medium: Z-up Quake units, 3-point planes, winding errors fail silently | Medium. The `thickness` gap and `skip_walls` are the usual errors |
| Diff readability | **Best:** one instance line plus a position | Worst: packed int32 triples | Poor | Good |
| Collision | **Baked and verified once per module** | Per item, by construction | Automatic per convex brush | `Room` yes; props are often forgotten |
| Checks | Socket lint **before** rendering, then `plan`, `walk` and `shots` unchanged | same | needs a build step | works today |
| Organic outdoor | No; use a heightfield | No | Poor | Only via special nodes |
| Speed once the kit exists | **About 15 lines for a 5-room place** | Fast for big repetitive floors | Slow by text | Moderate |
| Draw calls | Sum of module parts; shared resources | **Best** (one MultiMesh per item per octant) | merged per entity | fine |

**Verdict: (a), built from (d).** A module is a small `.tscn` made from `Room`/CSG/props or wrapped
pack pieces, judged once with `shots` and `walk`, then reused. The proposed conventions:

- a 2 m grid, with origin at the floor centre;
- sockets as `Marker3D` named `sock_<dir>_<width>`;
- a header comment in each module giving footprint, sockets and materials;
- a `kit-<style>` showcase place whose contact sheet agents pick from;
- a `wander sockets <slug>` lint for unmatched sockets, overlaps and off-grid transforms;
- an extended `wander plan` with facing arrows and module labels. LayoutVLM found that a gridded,
  annotated top-down view is the strongest spatial input for a VLM.

### Prior art, condensed

The full table of about 25 works with links is in the C appendix.

- **LLMs are weak at raw coordinates and reliable at discrete choices from a curated library,
  checked by a tool.** Holodeck (relational constraints plus a solver over Objaverse assets),
  SceneCraft (a scene graph plus a render critic: 88.9 against BlenderGPT's 5.6), LayoutVLM (an
  annotated top-down grid render) and MineAnyBuild ("severe limitations" in free spatial planning).
- **The nearest prior art to (a) is Xu & Verbrugge (AIIDE 2025, arXiv 2508.18533):** an LLM-built
  database of room templates, rule-based assembly, then a navigability repair pass. The survey found
  no paper on LLMs assembling levels from socketed kit pieces as such.
- **Visual feedback is worth about 10 points in Godot specifically.** GameDevBench (arXiv
  2602.11103) measured 41.1 → 52.0% with image feedback. Lint and repair passes help (T2BM), and
  playability must be measured by an agent, not claimed (MarioGPT, Todd et al.). Wander's `walk`
  already does this.

---

## 6. Caveats and open items

- **Unmeasured:**
  - every render cost here, in particular the SubViewport and vertex shading path, Terrain3D and
    Sky3D. Run `wander perf --sweep` on a small testbed of each style first;
  - whether `shots` and `walk` work through a SubViewport render path: the harness renders from
    marker cameras.
- **Unverified scales:**
  - the grid and scale of Kenney Retro, Building and Space Station kits, KayKit (4 m is inferred),
    the Quaternius MegaKits and most itch kits. Run `wander info` on each before wrapping.
- **Formats:**
  - FBX-only packs (Elegant Crow modular, some valsekamerplant) import in Godot 4.3+, but
    converting them to glTF in Blender is safer.
  - chilly_durango's kit is .blend only.
- **Downloads:**
  - Quaternius' Google Drive packs refused scripted downloads today, so retry them or fetch them by
    hand.
  - Poly Pizza needs a free API key and forbids scraping.
- **Policy:** AGENTS.md is written for the Source-realistic look ("The picture is the product",
  Source materials). Adopting styles A and B needs a per-place `style.md`, plus a short AGENTS.md
  section saying which kit and render path a style uses, so that agents don't "fix" a PS1 place
  toward realism.
- **Review:** this synthesis has not had a cross-model critique pass.
