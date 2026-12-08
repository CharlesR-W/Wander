# B. Retro / PS1 CC0 assets (itch.io, OpenGameArt, Sketchfab), Poly Haven / ambientCG, and Godot 4 shaders

Surveyed 2026-12-07. Kenney, Quaternius, KayKit and Poly Pizza are out of scope here (covered by survey A), though they turn up inside OGA collections. Licence quotes come from each asset's own page unless marked. "n/s" means the page doesn't say. Almost nothing ships with collision, so plan on box `StaticBody3D`s (as Wander already does) or Godot's `-col`/`-colonly` import suffixes.

**Licence caveat (itch.io):** itch's "CC0" filter only reflects a box the creator ticked. Some packs marked CC0 (rows tagged ⚠TX) say their textures came from Textures.com, whose terms forbid redistributing the images. That conflicts with CC0, so redistributing those textures in a public repo is uncertain. Shipping them inside a built game is the normal use either way. Packs whose textures came from ambientCG, or are CC0 or the author's own, are clean.

---

## 1. itch.io: CC0 / CC-BY retro packs

Data for this section came from a sub-agent that fetched every page. Licence text is quoted from the "Asset license" row or the description.

### 1a. Textures (low-res, tiling)

| Pack | Licence (quoted) | Res | Count | Size | Notes |
|---|---|---|---|---|---|
| [Screaming Brain: Tiny Texture Pack 1](https://screamingbrainstudios.itch.io/tiny-texture-pack) | "released under the CC0/Public Domain license"; row: "Creative Commons Zero v1.0 Universal" | 128/256/512 | 125 ×3 sizes | 9.8 MB @128 | brick, wood, tile, roof, grass; PNG |
| [Tiny Texture Pack 2](https://screamingbrainstudios.itch.io/tiny-texture-pack-2) | same | 128/256/512 | 160 ×3 | 5.1 MB @128 | plaster, metal, stone, tile, wood |
| [Tiny Texture Pack 3](https://screamingbrainstudios.itch.io/tiny-texture-pack-3) | same | 128/256/512 | 240 ×3 | ~9 MB small | cloth, grating, terrain, weave |
| [Horror Texture Pack](https://screamingbrainstudios.itch.io/horror-texture-pack) | "released under the CC0/Public Domain license" | 128/256/512 | 100 ×3 | 3.9 MB @128 | grime, stains with alpha (decals) |
| [Mini Texture Pack 1: Tile Floors](https://screamingbrainstudios.itch.io/mini-texture-pack-1) | "released under the Public Domain (CC0) license" | 128/256/512 | 72 ×3 | 1.7 MB | floor tiles |
| [Foxtex Complete](https://foxh3ad.itch.io/foxtexcom) | "free-to-use texture pack under the CC0 license" | ≤512 | 4000+ | 1.3 GB | Doom-ish, huge; cherry-pick |
| [Aquilarius Retro Textures](https://aquilarius.itch.io/aquilariusrt) | "License: CC0… No credit needed" | 128, Quake palette | 60 | 2.9 MB | medieval |
| [PhobicPaul Low-poly 64x64](https://phobicpaul.itch.io/low-poly-64x64-textures) | CC0 row | 64 | 10 + variants | 87 kB | |
| [n64dude N64 Texture Pack B](https://n64dude.itch.io/n64-texture-pack-b) | "Public domain"; CC0 row | ~32 | n/s | 2.7 MB | N64 style; stretch with bilinear filtering |
| [Top Bit CC0 PSX Road Textures](https://top-bit-studios.itch.io/cc0-psx-road-textures) | "License: CC0 1.0, Public Domain" | PSX | 3 | 94 kB | |

### 1b. Models: modular kits, buildings, interiors

| Pack | Licence (quoted) | Contents | Pieces / grid | Format | Size |
|---|---|---|---|---|---|
| [Elbolilloduro: House](https://elbolilloduro.itch.io/house) ⚠TX | "The models in this package are under the CC0 license" | suburb street; houses with full interiors (kitchen, bath, bedrooms, wooden stairs), streetlights, trees | n/s; a commenter mentions a `house_colliders` file (unverified) | FBX | 12 MB |
| [Elbolilloduro: Abandoned House](https://elbolilloduro.itch.io/abandoned-house) | same | derelict house, inside and out | n/s; no collision | FBX, DAE, GLB, blend | 20 MB |
| [Elbolilloduro: Metro](https://elbolilloduro.itch.io/metro) ⚠TX | same | station, tiled corridors, stairs, turnstiles, benches, train car | n/s | FBX, DAE, GLB | 6.6 MB |
| [Elbolilloduro: Sewers](https://elbolilloduro.itch.io/sewers) | same | modular tunnels, curves, pipes | n/s | FBX, DAE, blend | 5.8 MB |
| [Elbolilloduro: Gas station](https://elbolilloduro.itch.io/gas-station) ⚠TX / [Buildings](https://elbolilloduro.itch.io/buildings) ⚠TX / [Vegetation](https://elbolilloduro.itch.io/vegetation) / [Objects Interior (Village)](https://elbolilloduro.itch.io/objects-interiorvillage-alpha) / [Paquete PSX 2](https://elbolilloduro.itch.io/paquete-de-modelos-low-poly-estilo-psx-2) ⚠TX | same ("Los modelos de este paquete están bajo la licencia CC0") | shop interior; 10 buildings; trees, rocks, shrubs; furniture; a Latin-American town (~217 items) | various | FBX (some DAE/GLB) | 8–42 MB |
| [Elegant Crow: Retro Modular House Pack](https://elegantcrow.itch.io/retro-modular-house-pack) | "The models on this pack are under the CC0 license… All textures come from AmbientCG.com" | walls, doors, windows, roofs | 170+; grid n/s | FBX | 2.3 MB |
| [Elegant Crow: Retro House Pack](https://elegantcrow.itch.io/retro-house-pack) | "The models on this pack are under the CC0 license" | 5 houses with modelled interiors and separate doors; 3 texture sets × 3 resolutions | 5 | FBX, GLB, OBJ | 33 MB |
| [valsekamerplant: PSX Urban Stacked](https://valsekamerplant.itch.io/psx-style-urban-stacked-pack) | "This pack is CC0 and all textures where obtained by using CC0 textures or my own photos." | buildings and parts, roads, sidewalks, lights, fences, bus stops | 200+; roads 8×8, buildings 3×3 (author) | GLB, FBX | 84 MB |
| [valsekamerplant: PSX Office](https://valsekamerplant.itch.io/psx-style-opulent-office) | same | 90s office: 24 desks, 19 file cabinets, chairs, 48 cubicle dividers, water cooler, carpet | 75+ | FBX, GLB | 20 MB |
| [valsekamerplant: PSX Walls & Fences](https://valsekamerplant.itch.io/psx-style-walls-fences) | "released under the CC0/Public Domain license" | brick, plaster and stone walls; picket and metal fences; gates | 79 | GLB, FBX | 14 MB |
| [valsekamerplant: PSX Going Medieval](https://valsekamerplant.itch.io/psx-style-going-medieval) | "This pack is CC0…" | 34 blocks, 33 roofs, doors, windows, 8 stairs | 172+ (snapping issues per comments) | FBX | 61 MB |
| [valsekamerplant: Modular Vents](https://valsekamerplant.itch.io/psx-style-modular-vents) ⚠TX | CC0 row | crawl vents | n/s | FBX | 139 kB |
| [chilly_durango: 3D Retro Medieval Building Kit](https://chilly-durango.itch.io/medieval-building-parts) | "licensed under the CC0 1.0 Universal license, requiring no attribution" | walls, floors, roof, beams, stairs, windows, door and frame, fireplace, furniture | ~48 + 21 textures (256 px, 16 colours) | .blend only | 0.9 MB |
| [chilly_durango: Shacks/Sheds/Gantries](https://chilly-durango.itch.io/3dretroshacks), [Plumbing & Wiring](https://chilly-durango.itch.io/3d-retro-plumbing-wiring) | same | sheds, walkways, chainlink fence; pipes, valves, breakers, generator | 14 / n/s | .blend | 1–4 MB |
| [Oxygen: PS-Style Modular Dungeon](https://oxygen3d.itch.io/ps-style-dungeon-asset-pack) | CC0 row (textures from ambientCG) | walls, floors, doors, columns, braziers, traps; one 512/1024 material | ~112 | OBJ, FBX, blend | 1.5 MB |
| [Daniel Jurys: PSX Modular Brick Building](https://daniel-jurys.itch.io/psx-modular-brick-building) | CC0 row; "no crediting required" | wall, doors, windows, storefront, roof | 12 | blend, GLB | 4.8 MB, **$1 minimum** |
| [domi236: PSX Houses](https://domi236.itch.io/psx-houses) | "These assets are distributed under the CC0 license." | houses; **collision geometry stated** | n/s | n/s | 1.6 MB |
| [ZonPSX: FREE PSX Building Pack](https://zonpsx.itch.io/free-low-poly-psx-style-building-pack) | CC0 row | 14 building exteriors, 1 shared texture | 14 | FBX, OBJ, blend | <1 MB |
| [valsekamerplant: Retro Modular Dungeon](https://valsekamerplant.itch.io/retro-modular-dungeon-tileset) | "released under the CC0/Public Domain license" | 1-bit-style dungeon tiles, ladders | 35 | FBX/blend | n/s |
| [gualtierisgg: Low Poly RPG Modular Dungeon pt 3](https://gualtierisgg.itch.io/low-poly-rpg-bundle-modular-dungeon-part-3) | "CC0 1.0 Universal (CC0 1.0)" | walls, arches, pillars | 17+ | n/s | 8.4 MB |
| [RGS_Dev: Free Modular Low Poly Dungeon](https://rgsdev.itch.io/free-modular-low-poly-dungeon-pack-by-rgsdev) | "License is CC0. Credit is not needed." | flat colour, no UVs: walls, doors, floors, stairs | n/s | FBX | 6.7 MB |
| [Fertile Soil: Modular Village](https://fertile-soil-productions.itch.io/modular-village-pack) | CC0 row | flat colour, exterior only | 155 | OBJ+MTL | 0.9 MB |
| [godgoldfear: PSX Industrial Environment](https://godgoldfear.itch.io/psx-industrial-environment-asset-pack) | **CC-BY**: "Creative Commons Attribution v4.0 International" | floors, roads, walls, bridges, containers, pipes | 76 | FBX, GLB | 3.1 MB |

### 1c. Props and nature (itch)

| Pack | Licence (quoted) | Contents | Format | Size |
|---|---|---|---|---|
| [Elegant Crow: Retro PSX Tree Pack](https://elegantcrow.itch.io/psx-retro-style-tree-pack) | "The models on this pack are under the CC0 license" | 36 trees and 8 bushes, ~52 tris each | FBX | 1.2 MB |
| [Elegant Crow: Retro PSX Nature Pack](https://elegantcrow.itch.io/retro-psx-nature-pack) | "…under CC0 License" | 8 trees, 8 bushes, 12 grass; 4 seasons | glTF (per comments) | 5.8 MB |
| [Kkryy: Interior](https://kkryy.itch.io/retro-interior-pack) / [Street Furniture](https://kkryy.itch.io/streetfurniture) / [Forest](https://kkryy.itch.io/forestmodelpack) | CC0 row | 15 / 13 / 20 models | n/s | 2–3 MB |
| [Daniel Jurys: PSX Derelict Furniture](https://daniel-jurys.itch.io/psx-derelict-furniture) | "This asset pack uses the CC0 license." | 6 broken furniture pieces | GLB, FBX, blend | 1.7 MB |
| [Newc42: PSX 2000's Nostalgia](https://newc-42.itch.io/psx-nostalgia) | "available under CC0 lincese… without attribution" | PC, CRT, TV, desk, chair, books, mugs, lamp | FBX, blend | 2.7 MB |
| [Flipperside: PSX Soviet Apartment Props](https://flipperside.itch.io/psx-soviet-apartment-props) | CC0 row; "No attribution required." | apartment block, bed, trolley, mugs | blend, FBX, GLB, OBJ | 15 MB |
| [Lurid Dream: Retro PSX Shipyard Kit](https://luriddream.itch.io/retro-psx-style-shipyard-kit) | "This Kit is under the CC0 license" | crates, containers, warehouse | FBX/GLB/blend | 4.1 MB |

**Unclear or custom licences** (left out of the tables above):
- DissonantVoid [PSX modular house interior](https://dissonantvoid.itch.io/psx-retro-interior-pack): the best interior kit found (303 pieces, 4 m / 2 m grid, 64–256 px textures), but its custom licence says "may not… redistribut[e] the assets", and the source is unclean if committed to a public repo.
- SlopMaster [PSX Ultra Mid Budget](https://slopmaster.itch.io/psx-ultra-mid-budget) and [Soviet Decay](https://slopmaster.itch.io/soviet-decay): the CC0 row contradicts "Do not resell or redistribute".
- Pizza Doggy [PSX Mega Pack](https://pizzadoggy.itch.io/psx-mega-pack) (paid) and [Retro Tree Pack](https://pizzadoggy.itch.io/retro-tree-pack): the licence is in a PDF I couldn't read.
- Stark Crafts PSX Forest: no licence on the page.
- Mutum Studios 3D RetroWorld: the licence is in an external doc.
- Qabsurdo modular house: "CC0" appears only in a comment reply.
- 046games PSX Dungeon, Crimsongcat PS1 Old Interior (CC-BY but €15), Little Martian Retro Textures ($12, no redistribution), Nightshade PSX Textures ($5, no redistribution): paid or custom terms.
- Doctor_sci3nce: never located on its own page.
- "Ultimate Low Poly": no CC0 itch pack by that name confirmed.

---

## 2. OpenGameArt (CC0)

OGA blocks WebFetch, so I fetched pages with curl and parsed the "License(s)" line from each. Every row below reads "License(s): CC0".

| Pack | Contents | Pieces / grid | Format | Size |
|---|---|---|---|---|
| [Modular House – 3D Models](https://opengameart.org/content/modular-house-3d-models) (Fertile Soil) | walls (base/main/top), doorways, doors, windows, floor, roof, straight and curved stairs, railings, kitchen and bath cabinets, beds, tables, curtains | **120 OBJs (67 structure + 53 props); 1 m grid (Asset Forge)**, verified in the sample below | OBJ+MTL, **flat colours, no textures** | 1.3 MB |
| [Modular Dungeon](https://opengameart.org/content/modular-dungeon-3d-models) / [Modular Temple](https://opengameart.org/content/modular-temple-3d-models) (Fertile Soil) | same style | Asset Forge grid | OBJ | 0.1–0.8 MB |
| [Modular Concrete Interior 3D](https://opengameart.org/node/125163) | "designed for use in first-person games"; very low poly; 3 materials at 2k | n/s | n/s | 50 MB |
| [House Exterior Kit](https://opengameart.org/content/house-exterior-kit) / [Dungeon Interior Kit](https://opengameart.org/content/dungeon-interior-kit) | building blocks sharing one texture atlas; "1 or half meter grid" / "base grid for each tile is 3x3" | small | .blend | 0.8 / 1.9 MB |
| [Low Poly House Interior](https://opengameart.org/content/low-poly-house-interior) | "Around 50 low poly models… A single texture is used for all" | ~50 | n/s | 1.1 MB |
| [3D dungeon modular wall set 1](https://opengameart.org/content/3d-dungeon-modular-wall-set-1) / [set 2](https://opengameart.org/content/3d-dungeon-modular-wall-set-2) (Paul Wortmann) | walls only (no floor); CC0 source textures | n/s | blend + OBJ | 5 / 21 MB |
| [3D Castle/Dungeon Tileset Extended](https://opengameart.org/content/3d-castle-dungeon-tileset-extended) | tiles, gate, torch, switch | n/s | blend | 22 MB |
| [Modular Castle Level Construction Kit](https://opengameart.org/content/modular-castle-level-construction-kit) | 11 pieces, "power of 2 grid", 40–100 tris, one material with diffuse, normal and specular maps | 11 | n/s | 75 MB |
| [Nobiax Modular building asset](https://opengameart.org/content/modular-building-asset-0) | modular building, PBR | n/s | 7z | 70 MB |
| [Modular (3D) buildings](https://opengameart.org/content/modular-3d-buildings) | "100 elements to create buildings and city landscapes" | 100 | OBJ+MTL, SKP | 1.5 MB |
| [Retro World 64](https://opengameart.org/content/retro-world-64) | N64/PS1 style; 2 buildings, 2 animals, crate | 5 | blend | 2.2 MB |
| [PSX style medieval house](https://opengameart.org/content/psx-style-medieval-house) | 120 tris, 256 px atlas (atlas built from a third-party pixel pack; check) | 1 | n/s | 25 kB |
| [Miscellaneous Low Poly Objects](https://opengameart.org/content/miscellaneous-low-poly-objects) | "kinda like ps1/psx type stuff" | small | zip | 118 kB |
| [BlutRot's Assets](https://opengameart.org/content/blutrots-assets) | assets from a cancelled retro FPS | n/s | Unity zip | 10 MB |
| [Ps1 Trees](https://opengameart.org/content/ps1-trees) | re-upload of Elbolilloduro trees | n/s | 7z | 1.6 MB |
| [Big LowPoly Environment Pack](https://opengameart.org/content/big-lowpoly-environment-pack) | 10 trees, 18 rocks | 28 | n/s | 6.5 MB |
| [3TD Furniture Pack](https://opengameart.org/content/3td-furniture-pack) | bookshelf, hutch, cupboard, desk, tables, workbench; textured | 8 | DAE | 3 MB |
| [3D House Construction Site](https://opengameart.org/content/3d-house-construction-site-lowpoly-cc0) | building under construction ("staircase fully walkable"), cranes, containers | many | FBX + blend | 3.3 MB |
| [Soviet Panel Apartment House 3D](https://opengameart.org/content/soviet-panel-apartment-house-3d) | 786 tris, 1024 px diffuse | 1 | FBX/OBJ/blend | 4.1 MB |
| [Modular_Sewer_System](https://opengameart.org/content/modularsewersystem) | beginner WIP, normals face inward, some bad UVs | n/s | n/s | 2.5 MB |
| [N64 Texture Pack](https://opengameart.org/content/n64-texture-pack) | tileable 32×32 N64-style textures | n/s | PNG | 165 kB |
| [Free 1980 MidPoly Retro Rooms](https://opengameart.org/content/free-1980-midpoly-retro-rooms-free-low-poly-3d-model) | 80s room sample: wallpaper wall, panel, floor, ceiling, bookcases, poster | ~10 | Unity + FBX | 24 MB |

The two useful OGA collections are [CC0 ASSETS 3D LOW POLY](https://opengameart.org/content/cc0-assets-3d-low-poly) (~120 items, many by Kenney or Quaternius) and [CC0 3D Building](https://opengameart.org/content/cc0-3d-building) (31 items). Kenney's [Retro Urban Kit](https://opengameart.org/content/retro-urban-kit), [Retro Medieval Kit](https://opengameart.org/content/retro-medieval-kit) and [Retro Textures Fantasy](https://opengameart.org/content/retro-textures-fantasy) (115 PS1-style 64×64 textures, CC0) belong to survey A but fit this style directly.

### Sample downloaded and inspected
`sample-retro/modular_house_collection.zip` (Fertile Soil Modular House, 1.3 MB) holds 240 files: 120 `.obj` + 120 `.mtl`, 58k faces in total. There is no licence file in the zip, only the OGA page. Materials are flat `Kd` colours with no textures. Measured pieces:
- Walls come in 1 m modules (1.0 × 1.0 × 0.1 m), stacked as Base, Main and Top.
- Floor is 1 × 0.2 × 1 m.
- Doorway is 1 × 2.0 m; the door leaf is 0.8 × 1.9 m, smaller than the 0.9 × 2.1 m Wander uses.
- Straight stairs are 1.2 m rise over 1 m.
- Props are real scale (queen bed 2.15 × 2.65 m, chair seat ≈0.45 m), but many are heavy for low poly (bed 2.9k faces, curved railing 1.4k).
- Origins are centred, y = 0 at the base.

No collision. In short: a usable metric kit, but flat colour, so retexture it with the 128 px textures from 1a.

---

## 3. Sketchfab (CC0 filter)

Searched through the public API (`/v3/search?license=cc0&downloadable=true`, no token). Findings:

- **CC0 on Sketchfab is almost all museum and heritage scans** (Smithsonian, Cleveland Museum of Art, Mia, Wirtualne Muzea Małopolski, Scottish Maritime Museum, ffish.asia): 50k–2M faces. That is great for a single hero prop (a decimated chair, chest or stove), but not a kit.
- **Game-ready PSX and low-poly content there is almost always CC-BY 4.0**, which is usable with attribution. The best CC-BY finds:
  - Elbolilloduro's own uploads (Trailer Park, Diner, Gas station, Metro, Buildings, Objects Interior, ~800–1300 likes). The same packs are **CC0 on itch.io**, so take them from itch.
  - vanillao03's "Low-Poly PSX Style … Doors Pack" series (wooden interior, worn, front and industrial metal doors), plus rugs, cork board and wall clocks.
  - McPato's "House Interior | PS1 Asset Pack" (26k faces) and full PS1 scenes (Barranco Bar, Tambo Minimarket, Haunted Parish).
  - Tomitos_ "PSX Industrial Pack" (8.6k faces).
  - wersaus33's PS1 props (vending machine 74 faces, van, trees).
  - Drillimpact "PSX Storage Shelves & Cardboard Boxes".
  - visualdiscette "90s Desktop PC – PSX".
  - xylvnking "Dirty Locker (256x256 Retro)".
- CC0 game assets turned up only from small uploaders: Avramania "Low Poly Medieval, CC0" props (≈15 items, 70–2.4k faces, glb), and kadoassets "Free Low Poly" walls and chairs. A recent uploader, noobozkurt, posts many CC0 "modular" shelves and sci-fi panels, all ~30k faces each: suspiciously uniform and likely auto-generated, so not low-poly.
- Every result offers glb/gltf downloads, which import into Godot directly. The download API needs the token; the search API doesn't.

---

## 4. Poly Haven and ambientCG for a stylised look (brief)

- **Licence:** Poly Haven: "Our assets are all licensed as CC0." ambientCG: "All ambientCG assets are provided under the Creative Commons CC0 1.0 Universal License." Both are already wired into `wander asset`.
- **Poly Haven models** (522 as of today): props 176, nature 110, industrial 98, furniture 85, decorative 76, tools 70, containers 68, plants 57, rocks 37, seating 34, electronics 32, lighting 30, structures 26, trees 20, buildings 13, office 12. Themed collections work as mini-kits: `the_shed` (69), `hidden_alley` (39), `smugglers_cove` (33), `pine_forest` (16), `verdant_trail` (25), `project_lighthouse` (112).
  - They are photoreal, mid-poly, with 1k–4k PBR textures. In a PS1 style they jar unless you swap in 128 px nearest-filtered albedo and drop the normal and ORM maps. That swap does cut per-pixel cost (fewer texture fetches).
  - Poly Haven has no architectural modular kits. Buildings are single pieces.
- **Poly Haven textures** (875): floor 273, wall 246, plaster-concrete 138, wood 138, brick 109, etc.
- **ambientCG** (≈2,047 materials, plus ≈2,943 "3DModel" entries, mostly scanned rocks and plants).
  - Both libraries suit a PS1 look when you take only the albedo, downscale to 128 or 64 px (Lanczos, then optionally posterise or palette-quantise), and set `texture_filter = nearest` with mipmaps on or off to taste.
  - Photo albedo usually has baked-in AO and lighting removed, so retro textures made this way read flat. Raise contrast or multiply in some grime.
  - This is a quick way to get a consistent retro set in the same physical scale the triplanar materials already use.

---

## 5. Godot 4 shaders and add-ons (permissive licences)

Licence quotes are from the page. On godotshaders.com each post shows "The shader code and all code snippets in this post are under {CC0|MIT} license". The site's licence page lists four options: "CC0 (public domain)", "MIT", "GNU GPL v.3", and "Shadertoy port". It names no site-wide default, so check each post.

### 5a. Engine features first (free, no add-on)

| Feature | Where | What it does | GPU cost |
|---|---|---|---|
| **Per-vertex shading** | `BaseMaterial3D.shading_mode = SHADING_MODE_PER_VERTEX`, `render_mode vertex_lighting` in shaders, or project setting `rendering/shading/overrides/force_vertex_shading`. Docs (4.7): "forces vertex shading for all rendering. This can increase performance a lot, but also reduces quality immensely." Re-added in 4.4 (GH-83360), whose release notes say it is "used primarily to achieve an early PSX style". | lights evaluated per vertex, interpolated (Gouraud) | **The biggest lever** against the per-pixel lighting cost measured in Wander. Needs tessellated geometry (big quads light poorly), and light limits or shadow behaviour per vertex are undocumented. Measure with `perf --sweep`. |
| **Low-res render + nearest upscale** | `SubViewportContainer` (`stretch = true`, `stretch_shrink = 3–4`, `texture_filter = nearest`) holding a `SubViewport`. Godot 4.7's `scaling_3d_mode` offers only bilinear, FSR, FSR2 and MetalFX; there is **no nearest mode**, hence the SubViewport. | authentic chunky pixels (e.g. 400×225 from 1600×900) | Cuts shaded pixels ~9–16× against native (Wander already renders at 0.6 scale, i.e. 0.36× the pixels). Fog and SSAO also get cheaper. Probably the largest single frame-time win. |
| **Depth fog (linear start/end)** | `Environment.fog_mode = FOG_MODE_DEPTH` ("simple fog model defined by start and end positions and a custom curve"), plus `fog_height` and `fog_height_density` for height fog, plus `fog_sky_affect` | classic PS1 draw-distance fog, ground mist | ≈free (per-pixel math in the scene shader); much cheaper than volumetric fog |
| `ProceduralSkyMaterial` / `PanoramaSkyMaterial` | built-in | gradient sky / painted sky texture | cheap; the sky is drawn only where visible and the radiance map updates only on change |
| Flat (faceted) shading | in a spatial shader, `NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));` (standard trick; check the sign in Godot's view space), or export split normals from Blender | low-poly faceted look | ~free |

### 5b. PS1 / retro shader packs

| Name / URL | Licence (quoted) | Godot 4? | What it does | Cost |
|---|---|---|---|---|
| [MenacingMecha/godot-psx-style-demo](https://github.com/MenacingMecha/godot-psx-style-demo) (745★) | LICENSE: "MIT License … Copyright (c) 2020 MenacingMecha" | **Yes**: "This version is for Godot 4.x only. Please refer to the v1.x branch for Godot 3.x support." | vertex snapping, affine texture mapping, "Hardware dithering to hide color banding", limited colour depth, fog to limit draw distance; a SubViewport low-res setup | low (vertex math + one full-screen pass) |
| [Zorochase: Ultimate Retro Shader Collection for Godot 4](https://godotshaders.com/shader/ultimate-retro-shader-collection-for-godot-4/) (also [itch](https://zorochase.itch.io/ultimate-retro-shader-collection-for-godot), [Asset Lib 2989](https://godotengine.org/asset-library/asset/2989)) | "The shader code and all code snippets in this post are under MIT license" | Yes; "Compatibility with all Godot rendering backends" | PS1/Saturn vertex snap and affine mapping, **N64 three-point filtering**, per-vertex distance texture LOD and fog, metallic/shiny materials, sprite shaders, **SM64-style scrolling sky**, screen dither and fade, macros for custom shaders | low |
| [scolastico/psx_visuals_gd4](https://github.com/scolastico/psx_visuals_gd4) ([Asset Lib 4687](https://godotengine.org/asset-library/asset/4687)) | README: "all changes, Godot 4 porting work, and new code provided in this version are licensed under the MIT License" (the original fork has no explicit licence; the Asset Lib says MIT) | Yes (4.1+) | snapping, affine, distance fog, screen dither through **global shader uniforms**; an Auto-Apply autoload swaps `StandardMaterial3D` for PSX shaders at runtime; per-branch overrides | low; easy to retrofit to existing scenes |
| [AnalogFeelings/godot-psx](https://github.com/AnalogFeelings/godot-psx) | "licensed under the MIT License" (lit and unlit shaders based on Mighty Duke's CC0 work) | Yes ("PS1 look in Godot 4.x") | lit and unlit PSX shaders, DuckStation-style dither, fade with quantisation. **Archived 2025-07-24**; an earlier README noted Gouraud shading broken in 4.x | low |
| [PSX Look Free](https://godotengine.org/asset-library/asset/5493) ([GitHub](https://github.com/Spyridon-Pikoulas/godot-psx-look-free)) | Asset Lib: **CC BY 4.0** (attribution required) | Yes, **4.3–4.7** | snapping, affine with a blend slider, `PSXScreen` (240/480-line nearest upscale), lit per-vertex material, `PSX.convert` to convert an imported level's materials, demo courtyard | low; the closest to drop-in for 4.7 |
| [GEG-fairbear8974: PSX-Style Camera Shader](https://github.com/GEG-fairbear8974/PSX-Style-Camera-Shader) ([godotshaders](https://godotshaders.com/shader/psx-style-camera-shader/)) | "License: MIT, use however you'd like." | 4.3+ | full-screen quad on the camera: distance fog + noise, colour limiter, dithering. Transparent objects need render priority > 0 | one full-screen pass reading depth: low |
| [degradka: PSX Shader with Vertex Lighting](https://godotshaders.com/shader/psx-shader-with-vertex-lighting/) | "…under CC0 license" | 4.0; uses `specular_phong`, which was **removed in 4.1** (a commenter posts a fix with `specular_schlick_ggx`) | snap, affine, 4×4 brightness dither, UV scroll; `render_mode vertex_lighting` | low |
| [Grau: PS1/PSX Model](https://godotshaders.com/shader/ps1-psx-model/) + [PS1/PSX PostProcessing](https://godotshaders.com/shader/ps1-psx-postprocessing/) | "…under CC0 license" (both) | "written for Godot 4" | model: affine toggle, jitter, alpha scissor, per-vertex lighting, no shadows. Post: 4×4 ordered dither, colours per channel 1–16, via SubViewport | low |
| godotshaders [psx tag](https://godotshaders.com/shader-tag/psx/) | per post | – | 29 more (affine-only, bit-depth posterise, CRT/VHS, 3D pixelation…) | – |
| snotbane/psx_visuals | Asset Lib lists Unlicense (unverified on repo) | 4 | similar | – |

### 5c. Toon / cel / flat

| Name / URL | Licence (quoted) | Godot 4? | What | Cost |
|---|---|---|---|---|
| [Flexible Toon Shader (Godot 4)](https://godotshaders.com/shader/flexible-toon-shader-godot-4/) (port of CaptainProton42) | "…under MIT license and can be used freely." | Yes (4.3 per comments) | bands, steepness, wrap, ramp texture, rim, specular, multiple lights, shadows; hatching variant | custom `light()` runs per light per pixel: **costlier than standard materials under many lights**. Better as an unshaded or vertex-lit look |
| [eldskald: Complete Cel Shader for Godot 4](https://godotshaders.com/shader/complete-cel-shader-for-godot-4/) ([GitHub](https://github.com/eldskald/godot4-cel-shader)) | "…under MIT license" | Yes | multi-light cel, outlines, normal maps, AO, refraction | moderate to high (outline pass + `light()`) |

### 5d. Sky

| Name / URL | Licence (quoted) | Godot 4? | What | Cost |
|---|---|---|---|---|
| [Simple Sky with Noise Clouds](https://godotshaders.com/?p=4934) (absentSpaghetti) | "…under CC0 license" | sky shader, 4.x syntax | Rayleigh/Mie gradient, noise-texture clouds, sun disk | low |
| Zorochase SM64 scrolling sky (in the collection above) | MIT | Yes | scrolling texture sky | very low |
| [Stylized Sky](https://godotshaders.com/shader/stylized-sky) ([gdquest-demos/godot-4-stylized-sky](https://github.com/gdquest-demos/godot-4-stylized-sky)) | "…under MIT license" | 4.x | **ray-marched volumetric clouds** (half-res pass), stars, shooting stars, sun and moon | **medium to high**; probably too heavy on UHD 630 unless the sky is static and baked to a panorama |
| [Stylized SkyShader](https://godotshaders.com/shader/stylized-skyshader/) (MinionsArt-based) | unverified | 4 | day/night gradient by light direction | low |

### 5e. Water

| Name / URL | Licence (quoted) | Godot 4? | What | Cost |
|---|---|---|---|---|
| [Low poly water](https://godotshaders.com/shader/low-poly-water/) (Verssales) | "…under CC0 license" | 4.2; on 4.3+ needs a `hint_depth_texture` uniform (per comments) | vertex-wave displacement, faceted normals from derivatives, beer-law depth tint | low; reads depth only when `beer_factor ≠ 0` (transparent pass) |
| [Toon Style 3D Water](https://godotshaders.com/?p=8360) (Megalithium) | "…under CC0 license" | 4.3 (one comment: works in 4.5.1) | procedural, no textures; toon foam; depth transparency | medium: depth **and screen texture** (screen copy) |
| [Stylized Water for Godot 4.x](https://godotshaders.com/shader/stylized-water-for-godot-4-x) | "…under MIT license" | 4.3 | shallow/deep colour, waves, foam, Fresnel, refraction | medium: depth + screen texture; foam broke in 4.3 (reverse-Z) per comments |

A cheaper route for PS1 water: an opaque or alpha-blended plane with a scrolling 64 px texture and vertex waves, with no depth or screen reads.

### 5f. Foliage / grass wind

| Name / URL | Licence (quoted) | Godot 4? | What | Cost |
|---|---|---|---|---|
| [Stylized MultiMesh Grass](https://godotshaders.com/shader/stylized-multimesh-grass-shader/) (Malido) | "…under CC0 license and can be used freely" | 4.x syntax (`instance uniform`) | FBM-noise wind, player push-away, two-tone, fake AO, MultiMesh | vertex-heavy but cheap per pixel; overdraw from culling disabled |
| [vertex-paint controlled wind sway](https://godotshaders.com/shader/vertex-paint-controlled-simple-wind-sway-shader/) | "…under MIT license" | 4 (`source_color`) | vertex-colour mask; 4 wind modes | low (vertex only) |
| [3D Tree Sway Wind v0.5](https://godotshaders.com/shader/3d-tree-sway-wind-shader-v0-5/) | "…under MIT license" | 4 (inferred) | speed, strength, direction, bendiness | low |
| Godot docs "[Making trees](https://docs.godotengine.org/en/stable/tutorials/shaders/making_trees.html)" | Godot docs licence (unverified here; docs are CC BY 3.0) | 4.x | vertex-colour-weighted sine sway in world space | low |
| [godotshaders wind tag](https://godotshaders.com/shader-tag/wind/) | per post | – | 17 spatial wind/grass shaders | – |

### 5g. Fog tricks (cheap)
- Use `Environment` **depth fog** (`FOG_MODE_DEPTH`, begin/end/curve) plus **height fog** (`fog_height`, `fog_height_density`) instead of volumetric fog for the PS1 look. It is ≈free per pixel and also hides the far plane, so `Camera3D.far` can come down for fewer draws.
- Volumetric fog is Forward+-only and has a finite range. Its cost scales with the froxel grid, not the screen. Keep it only where light shafts matter.
- The PSX packs above (MenacingMecha, Zorochase, scolastico, GEG camera shader) each include a distance fog. Zorochase's is per-vertex.

---

## Top recommendations

1. **Render path for UHD 630:** a SubViewport at ~1/3–1/4 resolution with nearest upscale, plus per-vertex shading (`force_vertex_shading` or per material). Together they attack exactly the per-pixel lighting cost Wander measures. Check it with `wander perf --sweep` before committing to it.
2. **Shader base:** MenacingMecha's godot-psx-style-demo (MIT, Godot 4) or PSX Look Free (CC BY 4.0, explicitly 4.3–4.7, includes a level material converter). Zorochase's MIT collection adds N64 three-point filtering and a cheap SM64 sky.
3. **Textures:** Screaming Brain Tiny Texture Packs 1–3 + Horror + Tile Floors (CC0, ~700 unique textures at 128 px), plus Aquilarius or Foxtex for Quake/Doom flavour, plus ambientCG/Poly Haven albedo downscaled to 128 px.
4. **Kits:**
   - Elegant Crow Retro Modular House + House Pack (CC0, ambientCG textures, clean).
   - valsekamerplant Urban Stacked + Office (CC0, GLB, stated grid).
   - Elbolilloduro House, Metro and Gas Station (CC0 on itch, CC-BY on Sketchfab; ⚠TX texture caveat).
   - Fertile Soil Modular House on OGA (CC0, 1 m grid, flat colour; verified).
   - chilly_durango Medieval kit (true 16-colour PS1, .blend only).
5. **Nature:** Elegant Crow PSX Tree and Nature packs (~52-tri trees, CC0).
