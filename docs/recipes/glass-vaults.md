## Glass vault kit (`core/kit/glass_vault.gd`, `core/kit/snow_bank.gd`; testbed `places/kit-vault/`)
- **GlassVault**: a glazed barrel-vaulted hall in one node. Vertical glass side walls to `wall_height`,
  a faceted vault of `vault_panels` facets rising `rise` (<= width/2), ribs every `rib_spacing` (down the
  walls only every `wall_rib_every`), purlins, transoms, eaves, sill, heavier columns every `column_every`,
  glazed/solid/open ends with `end_doors`, floor + footstep, collision (glass shell set back to the rib
  faces, floor box, column boxes). Origin = floor centre at mid-length; runs along Z ("n" = -Z end).
  Meshes are chunked every `chunk_length` m (1 frame mesh + 1 glass mesh per chunk, auto mesh LODs).
- **Crossings / junctions**: `crossings = [{"at": z, "side": "e"|"w"|"ew", "width":.., "wall_height":..,
  "rise":.., "panels":.., "groin": true}]` cuts this vault's glass/frame exactly along the intersection with a
  perpendicular vault and draws groin ribs. The other vault lists this one back with `"groin": false`
  (its floor then stops at our glass). Cross (+) and T junctions both tested (header has the T recipe and
  the rotation sign). The other vault's crown must not be above ours.
- **Snow against glass**: `snow_height` (2.5-3 m = buried above head height), `snow_sides`, `snow_ends`,
  `snow_relief` (0 = compacted snow pressed flat on the panes, 1 = loose sculpted drift), material
  `assets/shared/materials/snow_drift.tres`. For other straight glass use the `SnowBank` node
  (`assets/shared/props/snow_bank.tscn`): origin on the glass foot, +X pointing OUT of the building.
- **Uneven, enclosing snow line** (2026-12-06): `snow_peak` (e.g. 7.3 under a 7.8 m crown) adds long dunes
  (`snow_dune_len`, default 28 m) in which the drift climbs the vault glass toward the crown;
  `snow_windward = "e"|"w"` gets the full height, the lee side is scaled by `snow_lee` (0.7). Dunes fade
  out within ~16 m of ends and crossings, so junctions meet at about `snow_height`. Drift ends at crossings
  are capped (a flat snow face) and pressed flat for a few metres so the other wing's drift never pokes
  through. `snow_shadows = true` makes the drifts cast sun shadows (buried glass stops letting sunlight onto
  the floor; ~0-2 ms). SnowBank has `peak`/`dune_len` too.
- **Snow look** (`snow_drift.tres`, unshaded, 4 texture reads per pixel like before): cellular grain a few mm
  across, soft compaction strata with thin icy crusts that waver over metres, rare soft voids and a melt gap
  under the top edge, blue translucency near the top, grey and heavy lower down, sunlit crest. Knobs:
  `strata`, `crusts`, `voids`, `grain_strength`, `glow_energy`/`glow_falloff`, `sun_energy`, `daylight`,
  and `sun_dir` (world direction TO the sun: the DirectionalLight3D's basis z) for the crest highlight.
- **Glass**: `assets/shared/materials/glass_clear.tres`: one unshaded alpha layer, fresnel + fake sky
  reflection + faint pane-edge bands (from UVs GlassVault writes). ~0.3 ms for a full-screen vault.
  Panes seen from OUTSIDE (a neighbouring wing's wall seen edge-on through our glass at a junction) use
  `outside_reflect` (0.15) of the grazing reflection; at full strength they read as an opaque white wedge.
```
[ext_resource type="Script" path="res://core/kit/glass_vault.gd" id="vault"]
[node name="Library" type="Node3D" parent="."]
script = ExtResource("vault")
length = 150.0
width = 9.0
wall_height = 4.2
rise = 3.6
wall_rib_every = 2
crossings = [{"at": 0.0, "side": "ew"}]
end_doors = [{"end": "n", "at": 0.0, "w": 1.8, "h": 2.4}]
glass_material = ExtResource("glass")    # assets/shared/materials/glass_clear.tres
frame_material = ExtResource("steel")    # assets/shared/materials/white_steel.tres
floor_material = ExtResource("floor")
snow_height = 2.8
snow_peak = 7.3                          # optional: dunes up the vault (crown here is 7.8)
snow_windward = "e"
snow_shadows = true
snow_material = ExtResource("snow")      # assets/shared/materials/snow_drift.tres
```
- Gotchas: (1) the snow material is UNSHADED (cheaper; it is outside, lit by daylight): at night or in a
  storm use a local copy with lower `daylight` (0.1-0.3); likewise lower the glass's `reflect_energy` at
  night. (2) The look matters more than the kit: `fog_sky_affect` above ~0.2 turns the sky behind the glass
  the same grey as the white ribs and the vault disappears; keep the sky's `ground_bottom_color` darkish
  so rib undersides shade. (3) The harness navmesh fails ("Baking interrupted") if the scene holds a
  ground mesh much bigger than ~200 m. (4) Perf at medium on the UHD 630, long 150 m view: +11 ms over an
  empty sky view under an overcast look, +14 ms with a shadowed sun; most of that is SSAO on any filled
  screen (~3.6 ms) and lighting, not the kit (glass ~0.3 ms, snow ~1 ms, triangle count irrelevant).

