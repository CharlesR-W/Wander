# Rock forms: caves, arches, stacks, overhangs, slot canyons

Rock shapes a height map can't make. Scripts are in `core/kit/rock/`, prefabs in
`assets/shared/prefabs/rock/`, and the showroom is `places/rock-show` (`./wander shots rock-show`).
Every piece is built from its exports when it loads.
- It is a displaced grid mesh with world-space noise: lumps, ridges, vertical joints, and bedding ledges that follow the world.
- Its vertex colour carries cavity and depth darkening.
- It has trimesh collision, and its material is re-skinnable through `material`.
- The default skin is `assets/shared/prefabs/rock/materials/rock_grey.tres` (Rock013, triplanar). The warm bedded variant is `rock_layered.tres` (Poly Haven cliff_side). Any triplanar rock `.tres` works; the vertex colour multiplies it.

Two pieces share a seam when they share an end ring, because the noise is in world space. No CC0
scan fitted these forms: Poly Haven and ambientCG have boulders and cliff chunks, but no arches,
tunnels or stacks that can be walked through or reshaped.

## Pieces

| prefab (`[[prop]] scene = …`) | script | what |
|---|---|---|
| `rock_arch_walk` | `RockArch` | 8 m opening, 7 m clearance, ~16 × 5 × 11 m. Span along X; walk along Z |
| `rock_arch_great` | `RockArch` | sea arch for distance: 26 m span, 20 m clearance, a fin over a thick lintel |
| `rock_stack_table` | `RockStack` | 26 m tabular stack with a flat top for a monument (`metadata/top_y`, `top_y()`), a wave notch, and a wet band at sea level |
| `rock_stack_tall` | `RockStack` | 34 m jointed, tapering stack |
| `rock_pillar` | `RockStack` | 12 m dry pillar with a waist (hoodoo-like) |
| `rock_overhang` | `RockOverhang` | 22 m ledge, 2.8 m headroom, walkable top at 4.8 m (`shelf_top()`). Faces −Z, back into a slope |
| `cave_mouth` | `RockTunnel` | opening and rock face at the origin, 14 m of passage along −Z |
| `cave_straight` | `RockTunnel` | 12 m passage, open both ends |
| `cave_bend` | `RockTunnel` | 45° left: exit at (−4.93, 0, −11.9), heading yaw +45 |
| `cave_chamber` | `RockTunnel` | 26 m with an ~11 × 7.5 m chamber and a skylight chimney |
| (no prefab) | `SlotCanyon` | walls lining a slot trench: give it `points` |

Exports a builder actually turns:
- **`RockArch`:** `span`, `height` (clearance), `leg`, `crown` (lintel thickness), `depth`, `fin`, `shoulder`, `skew`, `seed`.
- **`RockStack`:** `height`, `radius`, `aspect`, `top_radius`, `waist`, `flat_top`, `notch`/`notch_y`, `wet_line` (−100 = dry), `lean`, `facets`, `seed`.
- **`RockOverhang`:** `width`, `under_h`, `undercut`, `overhang`, `shelf`, `wall_above`, `end_taper`, `bow`, `walk_top`.
- **`SlotCanyon`:** `points`, `width` (floor gap), `widths`, `swell`, `drift`, `flutes`, `joints`, `strata`, `end_returns`, `flare_start`/`flare_end`.
- **`RockTunnel`:**
  - shape: `points` (local; y = floor), `width`, `height`, `sizes` (per-point width and height multipliers);
  - ends: `mouth_start`/`mouth_end`, `cap_start`/`cap_end`, `mouth_dressed` (a carved round-headed doorway with upright jambs, for a place with a past);
  - roof and light: `skylights` (x, z, radius), `lid_width`, `inside_energy`, `depth_shade`, `skylight_energy`, `shaft`.
- **All pieces:** `strata` and `strata_h` (bed depth and thickness), `roughness`, `material`, and `cell` (mesh spacing; larger is cheaper).

## Small pieces: one layout line

```toml
[[prop]]
scene = "rock_arch_walk"
at = [40, -132]          # stands on the height map; sink buries the feet
yaw = 70
set = { seed = 4, height = 6.0 }   # any export; re-skin (`material`) in a sub-scene such as extras.tscn

[[prop]]
scene = "rock_stack_table"
pos = [-40, 0, -190]     # stacks: pos with y = sea level, so the wet band sits on the water
```

To put a monument on a table stack, place it at the stack position + `metadata/top_y` (26 m).
No pad is made under them (they `sink` into uneven ground); `pad = [w, d]` flattens one if wanted.

## A cave through a hillside (the trench-and-lid method)

The Terrain is a height field, so it can't have a hole that goes sideways. So:
1. The landform **cuts a trench** through the hill along the cave's centreline. The trench floor is 0.3 m under the cave floor; its half width is at least the cave's half width + 1 m, more at a chamber; its walls are steep.
2. `RockTunnel` builds the passage in the trench and **roofs it with a lid**, a rock slab from lip to lip. The lid samples the Terrain (it finds the `snowfield` group by itself, or uses `ground`) and tucks 0.6 m under the ground on both sides.
3. At each mouth, a **rock face is lofted** from the opening up to the lid's edge and leans back `mouth_lean` m. That face hides the cut where the trench meets the slope.

Underground stays dark through four things:
- exterior ReflectionProbes with a dim ambient colour, every ~10 m;
- the lid and face are on a layer the probes don't capture, so no daylight leaks in;
- vertex darkening with depth (`depth_shade`, `depth_fade`);
- a fade from the mouth over `mouth_fade` m.

A skylight lifts the roof into a funnel chimney, opens a hole in the lid, and adds an unshadowed
SpotLight3D pool on the floor. `shaft` > 0 adds a volumetric prism.

The `trench()` helper for `terrain/landform.py` is copied from `places/rock-show/terrain/landform.py`,
together with its `along()`:

```python
TUN = [(0, 92), (0, 66), (0, 56), (6, 46), (12, 34), (8, 22), (2, 12), (0, 2)]   # (x, z); start outside the mouth
h, k_tun = trench(h, TUN, [MEADOW - 0.3] * len(TUN), [3.2, 3.2, 3.2, 4.5, 7.5, 4.5, 3.2, 3.2], wall=2.0)
worn = k_tun * 0.9                     # the trench floor in front of the mouth reads as a worn path
cover *= 1 - k_tun                     # no grass in it
rock = np.maximum(rock, (1 - smooth(9, 16, dist_to_tunnel)) * rise)   # paint rock round the lid
```

In the place's `extras.tscn` (a `[[prop]] scene = "./extras.tscn"` at the origin), the same points
with the floor y:

```
[node name="Cave" type="Node3D" parent="."]
script = ExtResource("tunnel")            # res://core/kit/rock/rock_tunnel.gd
points = PackedVector3Array(0, 8, 66, 0, 8, 56, 6, 8, 46, 12, 8, 34, 8, 8, 22, 2, 8, 12, 0, 8, 2)
sizes = PackedVector2Array(1, 1, 1, 1, 1.5, 1.3, 3.1, 2.3, 1.5, 1.3, 1, 1, 1, 1)
skylights = PackedVector3Array(13, 33, 2.0)
lid_width = 20.0
```

**Chaining prefabs** instead of writing points: each piece's exit is the next one's origin and yaw.
`cave_mouth` at P runs to P + (0, 0, −14), so put `cave_bend` there. Its exit is at
+(−4.93, 0, −11.9), so put the next piece at that position with `rotation_degrees.y = 45`. Finish a
dead end with `cap_end = true`. The showroom's Cave2 chain is mouth (60, 8, 66) → bend (60, 8, 52) →
straight (55.07, 8, 40.1), yaw 45, `cap_end`. Its trench follows the same centreline (the `CAVE2`
list). Place cave prefabs with `pos = [x, floor_y, z]`, not `at`: `at` would stand them on the
trench floor, 0.3 m too low.

## Slot canyon

Cut the trench with `trench()`:
- the floor at the slot's floor heights;
- a half width ≥ the slot's widest half gap + 1 m (`width/2 + swell + drift`, ~4 m);
- steep walls.

Then give `SlotCanyon` the same points, with y = floor. The floor is the terrain: paint it `worn`. The
walls rise to the ground beside the trench and roll over onto it. End the slot **8 m or more inside the
plateau**: the trench's own cut then makes the notch in the cliff, and `end_returns` swings the wall
ends back into the rock round the opening. Ending a slot at the cliff line leaves its walls hanging
like curtains. A `RockTunnel` mouth can open straight into a slot: set the slot's first point at the
mouth and `end_returns` covers the join. Re-skin it with `material = rock_layered.tres` or a desert
sandstone. Keep the walking band clear: the walls never come within 0.55 m of the centre below
3.5 m, so the player always fits.

## Walk and shots

- `walk` waypoints inside a cave need an explicit `[x, y, z]` with y = floor + 0.05, because the height map under the cave is the trench floor.
- In a slot, `at = [x, z]` is fine.
- Shots inside are dark on purpose. Judge them against a view out of the mouth, not on their own.

## Costs and what's weak

- The showroom (two caves, a slot, five big rocks) runs inside the 35 ms Intel budget; see its `brief.md`.
- Big pieces generate LODs (`cell` sets their density).
- Each cave probe is cheap, but keep `skylight_energy` lights to a few per view.
- The lid shows from above as a strip of rock: paint rock round it, or keep the player off the hill top.
- A trench's straight walls can show in front of a mouth: curve the first trench point in, or plant the slope.
- Stacks under ~6 m radius read as columns. For a sea stack, give it `aspect` ≥ 1.3 and `lobes`.
