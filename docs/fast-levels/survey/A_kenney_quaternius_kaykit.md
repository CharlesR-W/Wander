# Free low-poly kits: Kenney, Quaternius, KayKit, Poly Pizza

Surveyed 2026-12-07. Sources were the live pages, file headers (sizes from `Content-Length` and `Content-Disposition`) and one sample pack I downloaded and measured: Kenney Modular Dungeon Kit. Anything marked **(memory, unverified)** was not confirmed on a page.

Wander aims at a Source-engine look: realistic PBR, pools of light. All three makers draw stylised toy art, either flat-colour or gradient-atlas. They are cheap to render: one texture and one material per pack, and typically 200–10k triangles per piece. They will not read as Source-realistic, though. Use them for a deliberately stylised place, for blockout, or as small props under a re-tint. The one partial exception is the Kenney **Retro Fantasy / Retro Urban** kits, which carry pixel-art textures and give a PS1-style look.

---

## 1. Kenney (kenney.nl)

### Facts checked across all packs
- **Licence.** Every asset page reads `CC0 License`. The `License.txt` in the sample pack quotes:
  > License: (Creative Commons Zero, CC0) http://creativecommons.org/publicdomain/zero/1.0/
  > You can use this content for personal, educational, and commercial purposes.
  > Support by crediting 'Kenney' or 'www.kenney.nl' (this is not a requirement)
- **Formats.** In the sample: `Models/FBX format`, `Models/OBJ format` (+ .mtl) and `Models/GLB format`, each with its own `Textures/` folder. Kenney's knowledge base says: "FBX and GLB (glTF) files are equal in features but GLB is smaller in size. The glTF file format is distributed as GLB in Kenney game assets." For Godot it says: "Godot supports OBJ, FBX and GLB (recommended) … To solve color issues select the texture(s) and on the 'Import' tab activate 'High Quality'."
- **Texturing (current versions).** One shared `colormap.png` palette atlas per pack: 512×512 gradient swatches, about 40–48 colours. Every piece in the sample uses a single material, `colormap`. Packs marked "🎨 Variation(s)" ship alternative atlases (`variation-a.png`, `variation-b.png`) that re-palette the whole pack when swapped. Pre-2.0 packs that were never updated (Furniture Kit 2018, Nature Kit 2020) may still use per-material flat colours rather than an atlas **(memory, unverified)**.
- **Collision.** None is shipped. The sample GLBs have no `-col` nodes and no colliders. Kenney's own Godot starter kits wrap each GLB in a `.tscn` holding a `StaticBody3D` with a hand-baked `ConcavePolygonShape3D` (checked in `Starter-Kit-FPS/objects/wall_high.tscn`). For Wander, use box colliders or Godot's import "Generate → Physics / trimesh".
- **Download.** Free and direct, but it can't be done with a plain URL. Each page carries `data-download-id` = hex(`assets/<slug>`). The steps:
  1. `GET https://kenney.nl/download-link/<hexid>` with a browser User-Agent, `Referer: https://kenney.nl/assets/<slug>` and `Accept: application/json`. This returns `{"url": "https://kenney.nl/download/<hexid>/<sig>?expires=…"}`.
  2. `GET` that URL with the same UA and Referer. **A HEAD request returns 404**; a GET works.

  Tested and scriptable; I used it to get every size below.
- **Scale varies by kit; there is no common unit.** Measured:
  - **Modular Dungeon Kit (sample):** 4 × 4 m floor and wall modules. Walls are 4.15 m tall, and the wall top with its trim reaches 4.23 m. Corridors are 4 m wide, wide corridors 8 m. Rooms are 12 × 12, 20 × 12 and 20 × 20 m. The gate is 4.4 × 4.4 m and contains an animated door with `open`, `close` and `open-and-close` animations. Stairs rise 8.55 m over 8.4 m in plan, which looks like two storeys of about 4.2 m each. Origin is at the centre of the base, y = 0 at the floor. Pieces run 170–9,800 triangles; a whole room is a single mesh. This is a heroic scale: about 1.6× a real 2.5 m ceiling, and doors far larger than 0.9 × 2.1 m.
  - **City Kit pieces** (from Starter-Kit-City-Builder): `road-straight` is 1 × 0.05 × 1 and `building-small-a` is 1 × 0.95 × 1. This is a 1-unit **miniature** grid, so a whole house is 1 m. To walk through it you would scale by about 8–10×.
  - **Starter-Kit-FPS `wall-high`:** 1.5 × 1.7 × 0.7, platformer scale.
- **Godot-ready.** Kenney is a Godot sponsor. The starter kits are MIT code with CC0 assets: FPS, 3D Platformer, City Builder, Racing, Basic Scene (which bundles the Mini Arena pack), and Match-3, all at github.com/KenneyNL/Starter-Kit-*. Each ships a `.tscn` wrapper with collision for the handful of models it uses, not for whole packs. Starter-Kit-FPS is the closest to a first-person controller reference.

### Kenney packs relevant to walkable levels

The licence for every row is "CC0 License" (page). Sizes are exact zip bytes; formats are FBX/OBJ/GLB unless noted.

| Pack | URL | Pieces (page) | Version / updated | Zip | What it is (from page tags + preview) | Notes |
|---|---|---|---|---|---|---|
| **Modular Dungeon Kit** | kenney.nl/assets/modular-dungeon-kit | 40 | 2.1, 24 Feb 2026 | 6.9 MB | Stone dungeon: corridors (normal and wide), rooms with columns, stairs, gates, animated door, portcullis, floor layers. Purple stone and orange dirt; 2 variation atlases | **Sampled.** 4 m grid, about 4.2 m walls; most first-person-ready kit Kenney has |
| **Modular Space Kit** | …/modular-space-kit | 40 | 1.0, 15 Feb 2026 | 7.0 MB | Sci-fi station rooms, corridors, stairs, doors (animated), in the same family as the dungeon kit (lilac walls, orange trim) | Likely the same 4 m system as the dungeon kit (memory, unverified) |
| **Modular Cave Kit** | …/modular-cave-kit | 40 | 1.0, 10 Jul 2026 | 7.0 MB | Cave tiles, modular | Same "Modular" series (unverified grid) |
| **Building Kit** | …/building-kit | 80 | 19 Jun 2024 | 1.6 MB | Interior and exterior walls with windows and doors, arches, floors, stairs, railings; grey and white with wood accents. Animated doors | Good interior blockout kit; scale unverified |
| **Space Station Kit** | …/space-station-kit | 90 | 10 Apr 2024 | 1.8 MB | Sci-fi **interior** walls, floors, doors, stairs and props, lilac and orange | Scale unverified |
| **Furniture Kit** | …/furniture-kit | 140 | 20 Oct 2018 | 5.1 MB | Home furniture: sofas, beds, tables, kitchen, bathroom, lamps, plus wall, door and window and stair segments; coloured | Old pack; probably per-material colours (unverified) |
| **Castle Kit** | …/castle-kit | 75 | 2.0, 27 Mar 2024 | 2.2 MB | Castle walls, towers, gates, siege weapons, trees, rocks; orange stone, blue roofs | Exterior, tabletop scale |
| **Fantasy Town Kit** | …/fantasy-town-kit | 160 | 2.0, 3 Aug 2025 | 3.9 MB | Medieval houses and walls, modular (tags: medieval, wall, town, building) | |
| **Retro Fantasy Kit** | …/retro-fantasy-kit | 100 | 2.0, 19 Feb 2025 | 2.0 MB | **Pixel-textured** (PS1-style) castle and town pieces: stone walls, wood floors, roofs, stairs, ladders, fences | The most "real-material" look of the three makers |
| **Retro Urban Kit** | …/retro-urban-kit | 120 | 2.0, 29 Jan 2025 | 2.2 MB | Pixel-textured urban buildings, city pieces | Same retro style |
| **Modular Buildings** | …/modular-buildings | 100 | 2.1, 8 Feb 2024 | 1.8 MB | Stackable building blocks and roofs, mostly exterior | |
| City Kit (Suburban / Commercial / Industrial / Roads) | …/city-kit-suburban, -commercial, -industrial, -roads | 40 / 50 / 40 / 90 | 2.0 (Apr 2025) / 2.1 (Jul 2025) / 2.0 (Aug 2026) / 2.2 (Oct 2026) | 3.0 / 4.1 / 5.0 / 2.9 MB | Whole houses, towers, factories, road tiles | **1-unit miniature tiles** (measured) |
| **Nature Kit** | …/nature-kit | 330 | 29 Apr 2020 | 10.5 MB | Trees, rocks, foliage, cliffs, paths, fences, tents, bridges | Largest Kenney nature set |
| Survival Kit | …/survival-kit | 80 | 2.0, 3 Apr 2024 | 1.9 MB | Camp props, tools, tents, barrels | |
| Graveyard Kit | …/graveyard-kit | 90 | 5.0, 17 Oct 2025 | 3.6 MB | Graves, fences, crypts, trees, characters (animated) | |
| Holiday Kit | …/holiday-kit | 100 | 2.0, 11 Dec 2024 | 4.5 MB | Christmas cabin, trees, presents | |
| Pirate Kit | …/pirate-kit | 70 | 2.1, 17 Feb 2026 | 3.2 MB | Ships, island tiles, palms, props, characters | |
| Factory Kit | …/factory-kit | 140 | 3.0, 1 May 2026 | 4.5 MB | Industrial and warehouse, conveyors (animated) | |
| Mini Dungeon / Mini Shop / Mini Arena / Mini Forest | …/mini-dungeon etc. | 30 / 30 / 20 / 20 | 2.0 Jul 2026 / 2.1 Nov 2026 / 1.1 Feb 2024 / 1.0 Jul 2026 | 1.8 / 3.7 / 0.7 / 1.1 MB | Tiny chunky tile sets with characters | Toy scale |
| Food Kit | …/food-kit | 200 | 2.0, 26 Jun 2024 | 4.6 MB | Food props (clutter for kitchens) | |
| Prototype Kit | …/prototype-kit | 145 | 28 Aug 2024 | 3.0 MB | Blockout walls and buildings, characters, vehicles | |
| Train Kit, Tower Defense Kit, Hexagon Kit, Platformer Kit, Space Kit, Brick Kit | | 100–330 | | 2.4–6.7 MB | Less relevant | |
| Characters: Mini Characters, Animated Characters (Protagonists/Retro/Survivors), Blocky Characters | | 10–40 | | 2–4 MB | Rigged and animated | |

There is no "Retro Medieval Kit" on the site today. The closest are Retro Fantasy Kit and Castle Kit.

---

## 2. Quaternius (quaternius.com, quaternius.itch.io)

- **Licence (pages).** Each pack page shows `License CC0`, linking to creativecommons.org/publicdomain/zero/1.0/. Newer kits say "Free to use in personal, educational and commercial projects. (CC0 License)". A **new Quaternius licence (QAL v1.0, 28 Aug 2026)** applies to just two packs, the character kits Bestiary and Characters – Fantasy Races. It quotes: "You can use these assets, free of charge, in personal, educational, and commercial games … with no credit required. You just can't resell or redistribute the assets themselves as assets." Every environment pack is still CC0. Check each page.
- **Texturing (FAQ).** "Most packs are textured using an Atlas Texture, where a single image with colored squares … Some packs may use individual materials instead." Older packs are flat colours per material. The 2024–26 MegaKits use **textured stylised materials** with a few shared texture sets; Fantasy Props uses "just 4 texture sets" for 200 models.
- **Tiers on the newer itch kits.** **Standard is free** (name-your-price, $0) and is "a portion of the kit". **Pro** ($9.99) is the full kit with no engine files. **Source** ($15–20) adds Unity, Unreal and **Godot projects with collisions and shaders** plus .blend files; it is the only Godot-ready tier.
- **Grid.** Not stated anywhere. MegaKits say only "Grid-Based Design" or "snap perfectly to a grid". **Measure with `wander info`.**
- **Download.**
  - **itch (13 newest kits):** scriptable. Steps: GET the page and take `csrf_token`; POST `/download_url`; read `data-upload_id` from the download page; POST `/file/<id>?source=game_download`; the reply is a signed R2 URL. Tested with headers only.
  - **Google Drive (71 older packs):** loose per-format folders, not zips. Anonymous file requests all returned "Too many users have viewed or downloaded this file recently" today. Download those by hand, or retry later with `gdown`.

| Pack | URL (quaternius.com/packs/…) | Licence | Free contents / count | Style | Formats | Host / free size | Date |
|---|---|---|---|---|---|---|---|
| **Medieval Village MegaKit** | medievalvillagemegakit.html | CC0 | **176 of 304 free**: timber-frame and stone walls (interior and exterior faces), roofs, floors, wood and stone stairs, doors, windows, balconies, fences | textured stylised | FBX, OBJ, glTF | itch, Std 153 MB | Jan 2025 |
| **Modular Sci-Fi MegaKit** | modularscifimegakit.html | CC0 | **190 of 277 free**: wall, floor and column modules, door frames, curved walls, stairs, railings, decals, 3 aliens | textured | FBX, OBJ, glTF | itch, Std 46 MB (48,559,316 B) | Sep 2024 |
| **Downtown City MegaKit** | downtowncitymegakit.html | CC0 | **153 of 315 free**: 3 brick buildings, facade, window, door and column modules, roads, sidewalks | textured, shared sets | FBX, glTF (+OBJ per itch) | itch, Std 223 MB | May 2026 |
| **Stylized Nature MegaKit** | stylizednaturemegakit.html | CC0 | **68 of 116 free**: about 20 trees, bushes, rocks, grass, flowers, mushrooms, path stones | textured ("Ghibli") | FBX, OBJ, glTF | itch, Std 99 MB | Jul 2024 |
| **Fantasy Props MegaKit** | fantasypropsmegakit.html | CC0 | **94 of 211 free**: beds, shelves, tables, chairs, barrels, chests, chandeliers, books, potions, stall, anvil | 4 texture sets | FBX, OBJ, glTF | itch, Std 143 MB | Jun 2025 |
| Sci-Fi Essentials Kit | scifiessentialskit.html | CC0 | 37 of 65: crates, shelves, desks, robots | textured | FBX, OBJ, glTF | itch, Std 159 MB | Nov 2024 |
| Ultimate Modular Sci-Fi | ultimatemodularscifi.html | CC0 | 46, all free: interior walls, details, columns, props | flat | FBX, OBJ, Blend | Drive | Feb 2021 |
| Modular Dungeons / Modular Dungeon (older) | modulardungeon.html / medievaldungeon.html | CC0 | 48 / 41: walls, arches, doors, torches, barrels | flat | FBX, OBJ, Blend | Drive | 2019 / 2018 |
| **Ultimate Modular Ruins** | ultimatemodularruins.html | CC0 | 90: gothic and round arches, columns, ruins and dungeon pieces, props | mostly flat | FBX, OBJ, Blend | Drive | Aug 2021 |
| Ultimate (Textured) Buildings | ultimatetexturedbuildings.html | CC0 | 76 modular building pieces, swappable atlas palettes | atlas | FBX, OBJ, Blend | Drive | Dec 2019 |
| Modular Medieval Buildings / Medieval Village Pack | modularmedievalbuildings.html / medievalvillage.html | CC0 | 30 / 44 | flat / textured | FBX, OBJ, Blend | Drive | 2017 / 2020 |
| **Ultimate House Interior** | ultimatehomeinterior.html | CC0 | 123: doors, windows, kitchen and bathroom furniture | flat | FBX, OBJ, Blend | Drive (also a Poly Pizza bundle, FBX/GLTF) | Jun 2020 |
| Ultimate Furniture / Furniture | ultimatefurniture.html / furniture.html | CC0 | 20 / 23 | flat | FBX, OBJ, Blend | Drive | 2019 / 2017 |
| Ultimate Nature / Ultimate Stylized Nature | ultimatenature.html / ultimatestylizednature.html | CC0 | 150 (flat) / 63 (seamless textures and normal maps, glTF) | flat / textured | FBX, OBJ, Blend (+glTF) | Drive | 2019 / 2022 |
| Modular Streets | modularstreets.html | CC0 | 25 road pieces and signs | flat | FBX, OBJ, Blend | Drive | Mar 2018 |
| Survival; Zombie Apocalypse, Pirate, Sushi, Cube World, Space, Cyberpunk game kits | various | CC0 | 53–108 each, with characters | flat / atlas | FBX, OBJ, Blend (+glTF on 2022+) | Drive | 2020–24 |
| Characters: Ultimate Modular Men/Women, Universal Base Characters | | CC0 | 10–26 rigged | flat / textured | FBX, glTF | Drive / itch 122 MB | 2022 / 2025 |
| Bestiary, Characters – Fantasy Races | | **QAL** | 7 / 12 rigged | textured | FBX, GLB | itch | 2026 |

No pack is named "Ultimate Houses" or "Ultimate Modular Streets". The closest are Ultimate (Textured) Buildings, Ultimate House Interior and Modular Streets.

---

## 3. KayKit (Kay Lousberg, kaylousberg.itch.io; github.com/KayKit-Game-Assets)

- **Licence.** Each itch page's metadata table: `Asset license: Creative Commons Zero v1.0 Universal`. Page text: "Free for personal and commercial use, no attribution required. (CC0 Licensed)". GitHub `LICENSE.txt`: "License: (Creative Commons Zero, CC0)". Legacy pages state CC0 in their text only.
- **Style.** Every page: "Textured using a single gradient atlas texture (1024x1024) that can be downsampled up to 128x128." There is one palette PNG per pack, and the toy look is bright and chunky. Board Game Bits is the exception.
- **Tiers.** Free, Extra ($4–10: more models and alternative atlases) and Source.
- **Formats.** FBX, FBX (Unity), glTF (+.bin) and OBJ. Legacy packs also include DAE.
- **Collision.** None, and no Godot scenes. The GitHub repos (v1.0) are laid out as Godot Asset Library addons with only raw models. A third-party Godot port, `Malcolmnixon/KayKitDungeon` (MIT code, CC0 assets), adds colliders, a MeshLibrary and a demo scene.
- **Grid.** Not stated anywhere. Tiny Treats pages say they share "the same technical specifications and sizing as KayKit", which implies a scale common to all packs. A third-party Godot demo places Dungeon walls on every other cell of a 2 m GridMap, i.e. **about 4 m modules (inferred, unverified)**.
- **Download.** Scriptable, with the same itch flow as Quaternius (tested, headers only). GitHub repos can also be fetched with `codeload.github.com/…/zip/refs/heads/main`, plain git, but they are older (e.g. Dungeon 1.0 vs itch 1.1).

| Pack | itch slug | Free contents / count | Free zip | Notes |
|---|---|---|---|---|
| **Dungeon Pack** (formerly Dungeon Remastered), 1.1 | kaykit-dungeon-pack | "200 … dungeon assets" (GitHub 1.0: 203): walls (plain, arched, doorway, window, half, corner, sloped), floors (tile, wood, dirt, grate), 6+ stairs including "less steep stairs", ceiling, pillars, plus props (tables, chairs, shelves, barrels, crates, candles, torches, banners, beds, chests) | 32.9 MB | Best KayKit walkable kit; v1.1 added modular stairs and ceiling |
| **Prototype Bits** 1.1 | prototype-bits | 64+ (GH 72): grey wall, half wall, doorway, window, floor, slopes, stairs, beams, pillars, plus textured variants and props | 5.0 MB | Blockout kit |
| **Furniture Bits** | furniture-bits | 50+ (GH 53) home furniture | 3.8 MB | |
| **Restaurant Bits** | restaurant-bits | 140+ (GH 144) kitchen and food props | 11.3 MB | |
| Space Base Bits | space-base-bits | 48+ (GH 57): exterior base modules, tunnels, terrain, cargo | 5.5 MB | Exterior, not walk-in |
| City Builder Bits | city-builder-bits | 32+ (GH 41) | 4.9 MB | Builder scale |
| Halloween Bits | halloween-bits | 60+ (GH 63) graveyard pieces | 5.6 MB | |
| Holiday Bits | holiday-bits | 55+ | 13.4 MB | |
| **Forest Nature Pack** | kaykit-forest | 100+ trees, rocks, bushes, grass (with an unshaded grass variant) | 6.4 MB | |
| Medieval Hexagon | kaykit-medieval-hexagon | 200+ (GH 221) hex tiles and buildings | 35.3 MB | Hex strategy scale |
| Platformer Pack | kaykit-platformer | 120+ floors, walls, ramps, platforms, railings | 23.8 MB | |
| Mixed Bag 1 / 2 | mixed-bag-1 / -2 | 16+ each: hydrant, wood stove, arcade machine, bicycle / lighthouse, haunted manor, mirror, frames, lava lamp | 5.7 / 5.7 MB | Odd useful props |
| Resource / RPG Tools / Fantasy Weapons / Block / Board Game Bits | | 25–75 each | 3.4–37 MB | Props |
| Characters: Adventurers 2.0, Skeletons 1.1, Character Animations 1.1 | | 5 / 4 characters, 161 animations | 13.0 / 8.2 / 14.9 MB | |
| Legacy (no longer updated): Dungeon 1.0, Medieval Builder, Mini-Game Variety, Spooktober | | | 7–31 MB | Superseded |

---

## 4. Poly Pizza (poly.pizza)

- An aggregator of individual models, "10,800+ free models … No login required", that also hosts the Google Poly archive. Every model is **either CC0 or CC-BY 3.0**. A model page shows e.g. "FBX /GLTF format • Public Domain (CC0)" or "… • Creative Commons Attribution".
- **Mixed licences, even within one creator.** Of 1,411 Quaternius models, 16 are listed as CC-BY 3.0. All 452 Kenney models are CC0. Check each model.
- **Bundles.** 115 bundles (about 4,074 models), mostly Quaternius, Kenney, J-Toastie and iPoly3D. Each has "Download FBX" and "Download GLTF" buttons.
- **API.** `https://api.poly.pizza/v1.1` (spec at poly.pizza/apispec/v1.1.yaml). It **needs a free account API key** in the `x-auth-token` header. Endpoints search by keyword and filter by `License` (1 = CC0), `Category` (Furniture & Decor, Clutter, Buildings, Nature…) and `Animated`. Results carry a GLB URL, triangle count, licence and a ready-made `Attribution` string.
- The terms forbid scraping and automated downloading outside the API (`Crawl-delay: 10`).
- **Use.** Good for one-off props by keyword and triangle budget. Pass `License=1` to stay CC0, or store the `Attribution` string for CC-BY models.

---

## 5. Mixing the three, and scale quirks

- **Palette approach.** All three use one palette or gradient atlas per pack, so every pack is one material. They do **not** share an atlas, so mixing packs means one material per maker-pack. That is still very cheap (a few draw-call groups).
  - Kenney is matte pastel with a vertical gradient per swatch (purple, orange and blue themes).
  - KayKit is more saturated and chunkier, with bevels.
  - Old Quaternius is flat untextured colour. The new MegaKits are textured and "Ghibli"-stylised, the closest of the three to real materials, and they mix least well with the other two.
  - To unify them, recolour the atlases or override the albedo with one shared toon or palette material.
- **Scale.**
  - Kenney uses **no common unit**. The Modular Dungeon Kit is a heroic 4 m grid with about 4.2 m walls (measured), the City kits are 1-unit miniatures (measured), and the platformer and FPS starter pieces are about 1.5 m. Run `wander info` on every pack and expect to scale the miniature kits by 8–10×.
  - KayKit is consistent across packs, with about 4 m dungeon modules (inferred).
  - Quaternius grid size is unpublished, so measure it.
  - All of them have chunky, oversized doors and furniture compared with the real-metre table in AGENTS.md. Scaling a whole kit down (e.g. 0.6–0.7× for the Kenney dungeon) gets closer to 2.5–3 m ceilings, but it also shrinks the props.
- **Collision.** None of the three ships collision in its free tier. The exceptions are the paid Quaternius Source tier, Kenney's starter kits (a few pieces each) and a third-party KayKit Dungeon Godot port. Add `StaticBody3D` boxes or use import-time trimesh generation.
- **Godot import.** GLB/glTF is the right choice everywhere. FBX imports natively in Godot 4.3+ (memory, unverified). Kenney recommends enabling "High Quality" on the palette texture import to avoid colour bleeding from compression.

## Sample checked
`sample-kenney-modular-dungeon-kit/` (scratch, not kept): Kenney Modular Dungeon Kit, 209 files: 39 models × FBX/OBJ/GLB, 512² `colormap.png` plus 2 variations, `License.txt`, previews. GLB measurements were taken with `glbinfo.py` in the survey folder.
