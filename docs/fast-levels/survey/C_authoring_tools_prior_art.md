# C. Level-authoring tools, authoring approaches, and prior art for a text-editing agent

Surveyed 2026-12-07. The project runs Godot 4.7.2 on a weak GPU (Intel UHD 630 / Quadro P620). Places are hand-authored `.tscn` files built from `@tool` kit nodes (`Room`, `Stairs`, `Fixture`, CSG, CC0 props) and checked with `shots`, `plan` and `walk`.

**How the facts were checked.** I read each licence from the repo's LICENSE file through the GitHub API (`gh api repos/<r>/license`), and for several items I cross-checked it against the Godot Asset Library API (`godotengine.org/asset-library/api/asset`). Versions and dates come from GitHub releases or recent commits. I read the GridMap storage format directly from `godotengine/godot` master (`modules/gridmap/grid_map.{h,cpp}`). I read the func_godot manual from its docs repo (`func-godot/func_godot_docs`) and Terrain3D's docs from `doc/docs/*.md` in its repo. "Unverified" marks the few claims I could not check against a source. A subagent compiled the prior art in section 3, fetching each arXiv abstract and GitHub URL.

---

## 1. Godot 4 level-authoring tools

### 1a. Brush and map tools

| Tool | URL | Licence (quoted from source) | Godot 4.x compat / latest | What it gives | Text-editability for an agent |
|---|---|---|---|---|---|
| **func_godot** | https://github.com/func-godot/func_godot_plugin | LICENSE: "MIT License / Copyright (c) 2023 func-godot". Asset Library #1631 says MIT | Manual: "FuncGodot's official requirement is always the latest Godot 4.x release." Pure GDScript. Latest release **2025.12** (2025-12-28); repo pushed 2026-12-03; Asset Library entry targets 4.5. Not tested on 4.7 here, but "latest 4.x" policy and active commits suggest it works | Builds Godot scenes from Quake `.map` and Valve `.vmf` files: meshes, UVs and materials from brush faces, plus "Convex and concave collision shapes". Entities are defined per classname in FGD resources. `worldspawn`/`func_geo` produce "a single StaticBody3D with a child MeshInstance3D and multiple convex CollisionShape3D children" plus an `OccluderInstance3D`. `func_detail` has no occluder, and `func_illusionary` has no collision. Point entities become nodes or packed scenes. Textures: the map names a texture, func_godot looks for a prebuilt material in *Base Material Dir*, then a Texture2D in *Base Texture Dir*, and falls back to `default_texture.png`. Quake units are scaled by an *Inverse Scale Factor* (default 32 units = 1 m). Can build at runtime: set `local_map_file` and call `build()`, which emits `build_complete`/`build_failed` | `.map` is plain text, but each brush is a **set of 3-point planes** (see the sample below), in Z-up Quake units. Axis-aligned boxes are easy to write from a template. Wedges, slopes and rotated brushes need correct point winding and convexity, and an inverted or non-convex plane set makes a missing or garbage brush with no clear error. The built output is a normal scene, but "Any work you did within the FuncGodot Map's branch ... will be erased when you rebuild", so edits must go next to the map node, not under it |
| **Qodot** | https://github.com/QodotPlugin/Qodot | MIT (GitHub SPDX; LICENSE starts "Copyright 2023 Hannah "EMBYR" Crawford / Copyright 2019 Josh "Shifty" Palmer") | **Retired.** README: "QODOT IS NOW OFFICIALLY RETIRED ... considered incompatible with the latest versions of Godot and TrenchBroom ... switch to the successor plugin FUNC_GODOT". Last release 2024.1 (2024-03-20); last tested engine 4.2 rc1; repo archived | Predecessor of func_godot | Don't use |
| **TrenchBroom** (editor) | https://github.com/TrenchBroom/TrenchBroom | "GNU GENERAL PUBLIC LICENSE Version 3". This covers the editor only; the maps you make with it are yours | v2026.2 (2026-08-21), active | Quake-style brush editor. func_godot exports a GameConfig for it | A GUI for the user. The agent would not use it, but the user could fix or sketch a map in it and the agent then reads the `.map` |
| **Cyclops Level Builder** | https://github.com/blackears/cyclopsLevelBuilder | LICENSE: "Copyright 2023 Mark McKay / Permission is hereby granted, free of charge ..." (MIT text) | README: "Cyclops Level Builder 1.5.0 works with Godot version 4.7 and later". v1.5.3 released 2026-12-04 | In-editor convex-block modelling, like TrenchBroom inside Godot. Blocks are `CyclopsBlock` nodes with per-block collision type and layers | Poor. Geometry is stored as `block_data: ConvexBlockData` / `mesh_vector_data: MeshVectorData` sub-resources (packed vertex and face arrays), so it is editor-driven. The README also warns: "Some updates may break previously built scenes" |

**Sample: one axis-aligned box brush in Quake `.map` text.** I wrote this from the format for illustration; it has not been run.

```
{
"classname" "worldspawn"
{
( 0 0 0 ) ( 0 1 0 ) ( 0 0 1 ) concrete_wall 0 0 0 1 1     // -X face
( 64 0 0 ) ( 64 0 1 ) ( 64 1 0 ) concrete_wall 0 0 0 1 1  // +X face
( 0 0 0 ) ( 0 0 1 ) ( 1 0 0 ) concrete_wall 0 0 0 1 1     // -Y
( 0 128 0 ) ( 1 128 0 ) ( 0 128 1 ) concrete_wall 0 0 0 1 1
( 0 0 0 ) ( 1 0 0 ) ( 0 1 0 ) floor_tile 0 0 0 1 1        // -Z (floor)
( 0 0 96 ) ( 0 1 96 ) ( 1 0 96 ) concrete_wall 0 0 0 1 1
}
}
```

A room takes about six such brushes (floor, ceiling, four walls), and each door gap splits a wall into three brushes. The current `Room` node does the same job in about four readable lines (`size`, `openings`, materials).

### 1b. GridMap + MeshLibrary (built into the engine)

- **Licence:** part of Godot (MIT). Compatible with 4.7.
- **How cells are stored in `.tscn`** (read from `grid_map.cpp`, `_get("data")`): `data = { "cells": PackedInt32Array(...) }`, three int32 per cell.
  - int 0 and int 1 hold the little-endian 64-bit `IndexKey`: `x` (int16) and `y` (int16) in int 0, and `z` (int16) in the low half of int 1.
  - int 2 holds the `Cell` bitfield: `item:16 | rot:5 | layer:8`. `rot` is the orthogonal-basis index, 0–23.
  - Examples I computed: (0,0,0) item 1 gives `0, 0, 1`. (−1,0,2) item 3 rot 10 gives `65535, 2, 655363`. (0,−1,0) item 0 gives `-65536, 0, 0`.
- **Hand-editability:** possible, but **opaque**. A diff is a wall of integers, negative coordinates wrap, and rotations are basis indices. An agent should never edit it directly. Two workable routes:
  1. A tiny CLI encoder, e.g. `wander grid encode layout.txt`, writes the PackedInt32Array from an ASCII layer map or JSON cell list. The `.tscn` stays a native GridMap and the readable source is the layout file.
  2. A `@tool` script that calls `set_cell_item()` from a data file on load. That is the existing kit pattern, since `Room` also regenerates its children.
- **MeshLibrary:** each item is a mesh, optional collision shapes and an optional navmesh, usually exported from a scene of `MeshInstance3D` + `StaticBody3D` children. The library is a binary or text `.tres`. Coding-Solo/godot-mcp even exposes `export_mesh_library`.
- **Rendering:** cells are grouped into octants (default size 8). Each octant builds **one MultiMesh per item** (`MultiMeshItemPlacement` in the source), so many repeated tiles cost few draws. The catch is that a whole octant is culled and drawn together, and items cannot carry scripts, lights, sockets or per-instance materials.
- **Limits:** one cell size per GridMap, only 90° rotations, and organic shapes are poor. Best for repeating floors, walls, cave or ice tiles, shelving runs and sidewalks.

### 1c. Terrain

| Tool | URL | Licence | Godot compat / latest | Cost on weak iGPU | Data format / text-editability |
|---|---|---|---|---|---|
| **Terrain3D** (TokisanGames) | https://github.com/TokisanGames/Terrain3D | GitHub SPDX MIT; Asset Library #5572 "MIT" | v1.1.0-stable (2026-10-30). Release notes: "**Supports Godot 4.5-4.8+**", which covers 4.7. Windows, Linux and macOS are supported; mobile and web are experimental. "The OpenGLES 3.0 Compatibility renderer is fully supported since Terrain3D 1.0 and Godot 4.4." C++ **GDExtension**, so it ships a platform binary | No UHD 630 figure published (**unverified**). Its performance doc says "The number one performance issue is poor configuration of textures" and recommends a **`lightweight` shader** in `extras/shaders` "for significant performance gains on low-end hardware". Clipmap geometry. Needs measuring with `perf` before adopting | **Binary.** One `Terrain3DRegion` `.res` per region, "Godot binary resource file with `ResourceSaver::FLAG_COMPRESS`" (`.tres` is possible but "Not recommended"). An agent would author by **generating a heightmap image** (EXR with real heights, or r16) with numpy and importing it through the importer script or the API (`terrain.data.set_height(pos, h)`, image import). The control map uses a "proprietary format" |
| **HTerrain** (Zylann) | https://github.com/Zylann/godot_heightmap_plugin | `LICENSE.md`: "HeightMap terrain for Godot Engine / Copyright (c) 2016-2020 Marc Gilleron / Permission is hereby granted, free of charge ..." (MIT text; GitHub shows NOASSERTION only because of the header). The Asset Library lists the old 1.7.2 entry as MIT | README: "Heightmap-based terrain for Godot 4.6+". `plugin.cfg` version "1.8.1 dev"; commits up to 2026-11-13. "This plugin is not in 'active' development ... only do bug fixes these days." Pure GDScript | Lighter feature set (texture painting, holes, LOD, grass). Not measured (**unverified**) | Data directory with `data.hterrain`, `height.res` (binary) and PNG maps (splat, colour). Same agent route: generate images. Terrain3D can import HTerrain's `res` directly |
| **DIY heightfield** (no addon) | Godot built-ins: `HeightMapShape3D` + an `ArrayMesh`/`PlaneMesh` plus a vertex shader | Engine, MIT | Any 4.x | Cheapest: one mesh, one material, and LOD is up to you. Fine for a small island (a few hundred metres) | Best fit for this project: a `Heightfield` kit node (`@tool`, like `snowfield.gd`) that loads a 16-bit PNG or EXR the agent generated with numpy (radial falloff + noise + hand-placed hills) and builds mesh + collision on load. The scene holds a path and a few parameters; the image is data the agent can look at |

### 1d. Modular / procedural level addons

| Tool | URL | Licence | Compat / latest | What it gives | Agent fit |
|---|---|---|---|---|---|
| **SimpleDungeons** (Majikayo) | https://github.com/MajikayoGames/SimpleDungeons | README: "This addon is available under the CC0 license." (GitHub SPDX CC0-1.0) | "SimpleDungeons for Godot 4"; last push 2025-04-02; no releases | "procedurally generated 3D dungeons/levels using user defined prefab rooms". Room scenes carry door markers and the generator connects them on a voxel grid | Worth borrowing **its room and door convention** (prefab room scene + door nodes on a grid), not its randomness. CC0, so code can be copied freely |
| **godot-constraint-solving** (WFC) | https://github.com/AlexeyBond/godot-constraint-solving | LICENSE: "Copyright 2023 Alexey Bondarenko / Permission is hereby granted, free of charge ..." (MIT) | "WFC ... for Godot 4"; release 1.7 (2024-10-04); last push 2025-05-13 | WFC over TileMap and GridMap with rules learned from a sample map | Procedural, not authored. Of little use for hand-directed places |
| **ProtonScatter** | https://github.com/HungryProton/scatter (mirror of https://codeberg.org/hungryproton/proton_scatter) | LICENSE: "Copyright (c) 2020-present HungryProton. Permission is hereby granted, free of charge ..." (MIT; Asset Library #1866 "MIT") | Rewritten for Godot 4; Asset Library entry "4.1", updated 2026-01-02; Codeberg updated 2026-09-27 | Fills an area or path with props through a stack of modifiers (random, project-on-floor, relax, …). Output can be MultiMesh instances | Good for undergrowth, rocks, debris, books and litter. The settings (shapes and a modifier stack) are text resources in the scene; the result is deterministic per seed |
| **Spatial Gardener** | https://github.com/dreadpon/godot_spatial_gardener | LICENSE: "MIT License / Copyright (c) 2022 Greg Woods" | "requires at least Godot v4.2"; v1.4.1 (2025-03-05) | Paint plants on surfaces with an octree of MultiMeshes and LODs | Brush-driven (editor painting). An agent can't paint, so prefer ProtonScatter |

### 1e. Sky, water and foliage

| Tool | URL | Licence | Compat / latest | Notes |
|---|---|---|---|---|
| **Sky3D** (TokisanGames) | https://github.com/TokisanGames/Sky3D | LICENSE: "MIT License / Copyright (c) 2023-2026 Cory Petkovsek and Contributors / Copyright (c) 2021 J. Cuéllar"; "Third party assets have their own licenses found under assets/thirdparty"; Asset Library #5167 "MIT" | "Supports Godot 4.3+, Forward, Mobile, and Compatibility renderers"; v2.1.0 (2026-05-19) | Day/night cycle, atmospheric sky, clouds, sun and moon. A moving sky re-renders the radiance map, so on this GPU use a fixed time of day and check with `perf` (**unverified** cost) |
| **godot-4-stylized-sky** (GDQuest) | https://github.com/gdquest-demos/godot-4-stylized-sky | "This project uses 2 licenses: 1. The demo's source code ... MIT license. 2. Art assets (image textures and 3D models) are CC-BY-NC-SA 4.0" | "Compatible with ... version 4"; pushed 2026-12-05 | Shader code is MIT, but **the bundled textures are non-commercial share-alike**, so use the shader with your own noise textures |
| **Godot_sky_shader** (Lexpartizan) | https://github.com/Lexpartizan/Godot_sky_shader | GitHub SPDX MIT (LICENSE text not opened) | Last push 2023-03-09; Godot 4 port status **unverified** | Older procedural sky and clouds |
| **Waterways** (Arnklit) | https://github.com/Arnklit/Waterways | LICENSE: "MIT License / Copyright (c) 2021 Kasper Arnklit Frandsen" | Default branch `main` is Godot 3 era (release v0.2.1, 2021). Branches `godot4_0` and `godot4_5_1` (plugin.cfg version "0.3") had commits merged 2025-12-17. The Asset Library also has "Waterways .NET" (#2607, MIT, 4.2) | River meshes from bezier curves with baked flow and foam maps. Use the `godot4_5_1` branch and test it |
| **Boujie Water Shader** | https://github.com/Chrisknyfe/boujie_water_shader | LICENSE: "MIT License / Copyright © 2023-present Zach Bernal and contributors" | "Godot Engine 4.1+"; v1.0.1 (2023); pushed 2026-04-16 | Ocean and lake surface shader with Gerstner waves. Probably the right weight for an island shoreline |
| **GodotOceanWaves** | https://github.com/2Retr0/GodotOceanWaves | LICENSE: "MIT License / Copyright (c) 2024 Ethan Truong" | Last push 2025-04-29 | FFT ocean in compute shaders. Likely **too heavy for a UHD 630**, and compute needs Forward+ or Mobile |
| Terrain3D ocean | (above) | MIT | 1.1 | 1.1 adds "an ocean mesh with default shader". Convenient if Terrain3D is adopted anyway |
| Foliage | ProtonScatter / Spatial Gardener (above); Terrain3D's instancer and particle-grass example | MIT | — | For a small island: ProtonScatter with a few CC0 Poly Haven plant models, as MultiMesh |

---

## 2. Authoring approaches compared (for an LLM editing text)

The four candidates:

- **(a) Socketed modules.** Pre-made room, corridor and stair scenes (themselves built from the kit and CC0 props). Each has door sockets (`Marker3D` children with a name such as `door_n`, a width and a facing). They are instanced in the place `.tscn` with `position` on a grid and `rotation_degrees.y` ∈ {0, 90, 180, 270}.
- **(b) GridMap + MeshLibrary.**
- **(c) `.map` via func_godot.**
- **(d) Today's approach:** parametric `Room`/CSG brushes + prefab props.

| Criterion | (a) Socketed modules | (b) GridMap | (c) func_godot `.map` | (d) Parametric Room + props |
|---|---|---|---|---|
| **Coordinate reliability** | **High.** Positions are grid multiples and yaw is a multiple of 90°. A checker can prove every socket meets a partner socket or an explicit cap | **High for cells** (integers), but rotations are 0–23 basis indices that nobody reads, so it needs an encoder | **Low–medium.** Z-up Quake units ×1/32, 3-point planes, winding order. Boxes are fine and anything else fails easily | **Medium.** Real metres, readable. The thickness-gap rule between adjacent rooms and `skip_walls` are the usual source of errors, which the `plan` render catches |
| **Diff readability** | **Best**: `[node name="Corridor3" instance=ExtResource("corr_4m")]` + `position = Vector3(8, 0, -12)` | Worst (packed ints) unless the ASCII source file is what gets diffed | Poor (rows of plane triples) | Good (`size`, `openings` dicts) |
| **Collision correctness** | **Baked into each module once** and verified once (`walk` on a kit test place), so it is right by construction | MeshLibrary items carry shapes, so it is right by construction | Automatic per brush (convex), clip/skip textures supported. Good, *if* the brushes are valid | Room makes its own collision; props need hand-made `StaticBody3D` boxes, which are often forgotten (models have no collision) |
| **Checking via plan/shots/walk** | Easy. A socket checker can run *before* rendering; `walk` and `plan` work unchanged | Easy (same) | Works after a build step (needs the editor or a runtime `build()` hook in the harness) | Works today |
| **Flexibility** | Interiors excellent; unique hero rooms need a new module or a fallback to (d). Islands and organic shapes: no | Repetitive architecture and caves on a grid; organic: no | Any convex brushwork (bevels, slopes, arches by pieces); organic terrain poor | Boxes, openings, stairs; organic only through special kit nodes (`ice_cave`, `snowfield`) |
| **Speed of building a new place** | **Fastest** once the kit exists: a 5-room place is about 15 instance lines | Fast for big repetitive floors | Slow by text; fast for a human in TrenchBroom | Moderate, as now |
| **Performance (weak GPU)** | Each module is a few meshes, and identical modules share mesh and material resources. Draw calls ≈ sum of module parts; `perf --draws` measures it. Lighting per pixel dominates here anyway (AGENTS.md) | **Best draw-call batching**: one MultiMesh per item per octant (`grid_map.cpp`). Coarse culling per octant | Single merged mesh per entity plus occluders; cheap | CSG meshes are generated at load; fine at this scale |

**Hybrid notes:**

- Approaches (a) and (d) are not rivals. The existing kit is how modules get built: a module is just a small `.tscn` made from `Room`/CSG/props, judged once with `shots`, and then reused.
- GridMap fits *inside* a module or place for tiled surfaces (e.g. a 40 m station platform or a cave floor), not as the main level format.
- func_godot is worth it only if the user wants to sketch or edit levels visually in TrenchBroom. As a text format for the agent it is strictly worse than `Room`.

### Recommendation

**Primary: (a) socketed module scenes on a fixed grid, built from the existing kit (d), with a small socket checker. Keep (d) for one-off hero spaces, and add a heightfield kit node for outdoor ground.** The reasons:

1. **It plays to what the prior art shows LLMs do reliably** (section 3). LLMs are unreliable at raw coordinates and good at choosing from a curated library and setting a few discrete parameters. Snapping on a grid with 90° turns turns placement into a choice from a small discrete set, which is the move behind Holodeck's relation solver, LayoutVLM's gridded plan, and Xu & Verbrugge's room database plus navigability repair.
2. **Errors become checkable before rendering.** A `wander sockets <slug>` pass (about 100 lines in `tools/wander/` or the harness) can list unmatched sockets, overlapping module bounds and off-grid transforms, which is cheaper and more specific than reading `shots`. This is T2BM's "deterministic repairer" idea.
3. **Collision and look are verified once per module**, not once per place. Every reuse inherits a module that already passed `walk` and `shots`.
4. **The diffs stay readable** in plain `.tscn`, consistent with golden rule 8 ("Data in the scene"), with no binary data and no build step.

**Concrete conventions to adopt:**

- A **2 m grid** (corridor width and door spacing fit; 4 m room modules).
- Origin at the floor centre (as `Room` already does).
- Sockets as `Marker3D` named `sock_<dir>_<w>`, e.g. `sock_n_0.9` for a single door or `sock_e_1.8` for a double.
- A module header comment giving footprint, sockets and materials.
- A `kit-modules` showcase place, with every module shot from fixed markers, so agents pick from a contact sheet.

**Outdoor islands:**

- Ground: a `Heightfield` kit node fed by a numpy-generated 16-bit heightmap. The agent can view and edit the PNG, and collision comes from `HeightMapShape3D`.
- Water: Boujie water.
- Vegetation: ProtonScatter with CC0 plants.
- Only adopt Terrain3D (MIT, supports 4.5–4.8) if a place outgrows a single heightfield, and run `perf` with its `lightweight` shader first.

**GridMap:** use only behind a text source plus encoder, for large repetitive floors.

**func_godot:** optional, only if the user wants to draw in TrenchBroom.

---

## 3. Prior art: LLMs generating 3D and game levels

(A subagent compiled this section. It fetched every arXiv ID's abstract page and checked every GitHub URL. It found the Unity and Roblox vendor pages through search only.)

| Work | Source | What the LLM emits | What worked / limits | Lesson for us |
|---|---|---|---|---|
| Level Generation Through LLMs (Todd et al., Sokoban) | [arXiv 2302.05817](https://arxiv.org/abs/2302.05817) | ASCII grid (fine-tuned GPT-2/3) | GPT-2 reached 0.54 playability and GPT-3 0.93 on augmented Microban. Coarse controls (empty space) were 1.00 accurate, solution length only 0.17 | Functional properties must be *measured* (`walk`), not trusted |
| MarioGPT | [arXiv 2302.05981](https://arxiv.org/abs/2302.05981), [GitHub](https://github.com/shyamsn97/mario-gpt) | Column-serialised tile strings | 88.4% playable by an A* agent; prompts about counts only 68% accurate | An automated playability agent is the core gate |
| Word2World | [arXiv 2405.06686](https://arxiv.org/abs/2405.06686), [GitHub](https://github.com/umair-nasir14/Word2World) | Story, then extracted entities, then tile placement (JSON) | Staged decomposition, ablated step by step | Brief → list of what must exist → placement |
| T2BM (Minecraft) | [arXiv 2406.08751](https://arxiv.org/abs/2406.08751) | JSON spans: walls and roofs as start/end + material | A deterministic repairer fixes illegal blocks; complete-and-satisfying only 0.38 with GPT-4 | Span primitives + an auto-repair/lint pass |
| APT (Minecraft) | [arXiv 2411.17255](https://arxiv.org/abs/2411.17255) | Chain-of-thought blueprint, then blocks, with memory and reflection | Reflection corrects errors | Plan in words first; keep a mistakes log (RECIPES.md) |
| MineAnyBuild | [arXiv 2505.20148](https://arxiv.org/abs/2505.20148) | Executable build plans | Finds "severe limitations" in MLLM spatial planning | Don't let the agent do free spatial planning unchecked |
| 3D-GPT | [arXiv 2310.12945](https://arxiv.org/abs/2310.12945) | *Parameters* for Infinigen procedural generators | Reliable because the generator is well-behaved | Parametric kit nodes (`Room`) are the right level of abstraction |
| SceneCraft | [arXiv 2403.01248](https://arxiv.org/abs/2403.01248) | Scene graph of relations, then Blender Python scoring functions, plus a GPT-4V render critic and library learning | Constraint score 88.9 vs BlenderGPT 5.6 (small eval) | The render → critique → revise loop, with fixes promoted into a library |
| BlenderGPT | [GitHub](https://github.com/gd3kr/BlenderGPT) | Free-form `bpy` code | Near-zero constraint satisfaction as a baseline | Free-form code without structure or feedback fails at layout |
| Blender MCP | [GitHub](https://github.com/ahujasid/blender-mcp) | MCP tools: run code, scene info, viewport `look`, Poly Haven/Sketchfab import | Popular. README: work in small steps, code runs unsandboxed | Scene summary + look tool + small revertible steps |
| LayoutGPT | [arXiv 2305.15393](https://arxiv.org/abs/2305.15393) | CSS-like numeric boxes from in-context examples | Few collisions; semantic alignment only 16.6 in LayoutVLM's benchmark | Worked examples help; raw numbers still go semantically wrong |
| **Holodeck** (AI2) | [arXiv 2312.09067](https://arxiv.org/abs/2312.09067), [GitHub](https://github.com/allenai/Holodeck) | GPT-4 writes the floor plan, materials, doors and windows, object choices from Objaverse, and **relational constraints** solved by DFS, as scene JSON | Preferred over ProcTHOR for residential scenes, but weak on fine intent | Split architecture from furnishing, place furniture by relations, render to check |
| I-Design | [arXiv 2404.02838](https://arxiv.org/abs/2404.02838) | Multi-agent relational scene graph, then a placement solver | Better conceptual fidelity; VLM judge | Relational graph + VLM judge |
| Infinigen Indoors | [arXiv 2406.11824](https://arxiv.org/abs/2406.11824) | (Not an LLM) Python constraint DSL + solver | Solver guarantees validity | Constraints are a good LLM output target |
| **LayoutVLM** | [arXiv 2412.02193](https://arxiv.org/abs/2412.02193) | The VLM sees a **top-down render with a 2 m grid, axes and facing arrows**, and emits initial poses + constraint calls, refined by differentiable optimisation | Physically-grounded semantic score 58.8 vs 16.6 (LayoutGPT) and 5.6 (Holodeck) | **An annotated plan is a strong spatial input.** Add facing arrows and node labels to `wander plan` |
| Scenethesis (NVIDIA) | [arXiv 2505.02836](https://arxiv.org/abs/2505.02836) | LLM coarse layout + a generated *image* as layout guidance + optimisation + judge | States outright that LLMs "struggle with spatial realism" | Concept image → written inventory → blockout is the right pipeline |
| SceneWeaver | [arXiv 2509.20414](https://arxiv.org/abs/2509.20414) | Tool-using planner with scored reflection | The closed loop is critical | Critique against named criteria, with scores |
| Text2Room | [arXiv 2303.11989](https://arxiv.org/abs/2303.11989) | (No LLM) image diffusion + depth fused into a single mesh | Looks plausible, but not editable or walkable | Generated meshes are no substitute for a kit-built scene graph |
| **Database-driven 3D level gen** (Xu & Verbrugge, AIIDE 2025) | [arXiv 2508.18533](https://arxiv.org/abs/2508.18533) | The LLM builds *offline* databases of room templates and facilities; levels are assembled by topology + constraint layout + **two-phase navigability repair** | Diverse, navigable multi-floor levels | **The closest prior art to socketed modules.** Creativity goes into the curated kit; assembly follows rules, then a navigability check |
| DreamGarden | [arXiv 2410.01791](https://arxiv.org/abs/2410.01791) | Plan tree whose leaves become Unreal assets and code | Human steers at plan nodes | The user directs at the brief and concept level |
| UniGen | [arXiv 2509.26161](https://arxiv.org/abs/2509.26161) | Plan, generate C#, Unity scene automation, debug agents | Engine integration is the usual gap | The `check` error loop is essential |
| AutoUE | [arXiv 2603.07106](https://arxiv.org/abs/2603.07106) | Multi-agent UE system driving UE's PCG graph, RAG over engine docs, auto play-tests | End-to-end small games | Feed the kit docs (AGENTS.md, header comments) |
| **GameDevBench** | [arXiv 2602.11103](https://arxiv.org/abs/2602.11103) | 333 **Godot** tasks | Best agent 53.8%; **image or video feedback raised GPT-5.4 from 41.1% to 52.0%** | Direct evidence, in Godot, that visual feedback is worth about 10 points |
| Godot MCP (Coding-Solo) | [GitHub](https://github.com/Coding-Solo/godot-mcp) | Tools: `create_scene`, `add_node`, `run_project`, `get_debug_output`, `export_mesh_library` | Thin; no visual feedback | Minimum loop is run + read errors |
| Godot MCP (tomyud1) | [GitHub](https://github.com/tomyud1/godot-mcp) | 69 editor tools incl. screenshots, input injection, undo | Rich | The off-screen harness here already covers this |
| Roblox Assistant (agentic Studio, Apr 2026) | [docs](https://create.roblox.com/docs/ai/build-with-assistant) (search-verified only) | Planning mode, relative placement, play-test subagent with screenshots and input | Beta | Same loop commercially: plan with the user → relational build → play-test |
| Unity AI (replaces Muse, 6.2) | [manual](https://docs.unity3d.com/6000.2/Documentation/Manual/com.unity.ai.assistant.html) (search-verified only) | Agent edits the scene graph | No quality data | Vendors are converging on "agent edits scene graph" |
| Roblox Cube | [arXiv 2503.15475](https://arxiv.org/abs/2503.15475) | 3D shape tokens + LLM | Shape-level, not layout | Keep mesh generation separate from layout |

The subagent found no paper in which an LLM assembles levels from **socketed kit pieces on a snapping grid**; Xu & Verbrugge is the nearest. Two further titles, MineCEraft and LMBuild, appeared only in search results and are **unverified**.

### Cross-cutting lessons

1. **LLMs are weak at raw coordinates and strong at discrete choices, parameters and relations that a tool checks** (Holodeck, SceneCraft, LayoutVLM, MineAnyBuild, Scenethesis). Socketed grid modules turn placement into discrete choices.
2. **A visual feedback loop is the best-supported improvement** (SceneCraft, SceneWeaver, GameDevBench's +10.9 points in Godot). The `shots`/A-B protocol is right. Make critiques score named criteria.
3. **An annotated top-down plan helps spatial reasoning** (LayoutVLM). Add facing arrows, node and module labels, and socket marks to `wander plan`.
4. **Structured output + a deterministic lint/repair pass** (T2BM, Xu & Verbrugge). This is the case for a socket checker.
5. **Prove playability with an agent, not the model's claim** (MarioGPT, Todd et al., Roblox play-tester). That is `walk`.
6. **Curated, verified libraries beat generating from scratch** (Voyager, SceneCraft, Xu & Verbrugge, 3D-GPT). Build the module kit and keep RECIPES.md current.
7. **Plan, then geometry, with the human at the plan level** (Word2World, APT, Holodeck, Roblox Planning Mode). This matches brief → concept → inventory → blockout.
8. **Generated meshes are a dead end for walkable, editable levels** (Text2Room, Cube). Keep explicit scene graphs.

---

## Not verified

- Terrain3D, Sky3D and HTerrain frame cost on a UHD 630: no published figures. Measure with `wander perf`.
- Lexpartizan's Godot_sky_shader: Godot 4 support, and the LICENSE text itself (only GitHub's MIT detection was seen).
- func_godot on Godot 4.7 specifically: the policy is "latest 4.x" and the repo is active, but I did not test it.
- Waterways `godot4_5_1` branch on 4.7: not tested.
- Asset Library entries for Cyclops and SimpleDungeons: not found through the API query, so I relied on the repo licences.
- CC0 modular kits that could seed a module library (Kenney, Quaternius) are stylised rather than Source-realistic. I did not check their licences in this survey.
