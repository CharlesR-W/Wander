# GAPS: q3-house-opus
- home_living's `Tv` is a computer terminal (`crt.tscn`: blue screen + keyboard), not a television; swapped in `tv_old_on_table` in a module copy. The module could ship the old TV.
- stair_half uses terrazzo/concrete/steel (reads institutional in a house); re-materialed a copy to oak/cream/walnut. A `home_stair` variant (and a stair that climbs a full storey with a home finish) would help: 1.4 m makes the "attic" a half-storey wing, not an upper floor.
- Hall + kitchen + living don't share a flush north wall, so one facade around them leaves the living-room window recessed; used three facade groups (cross gables). Works, but a facade that follows an L/stepped footprint would be cleaner.
- The stair+attic facade is a long blank box from outside; added fake windows by hand. The scaffold could add fake windows to long blank facade walls.
- cur_attic N socket sits on its window wall (known): a capped door beside the window; I removed the facade door cut there so no door hangs 1.4 m up outside.
- DaylightWindow sun patch at a 7° dusk sun lands high on the far wall as a crisp rectangle; hard to aim it onto a chosen object (I turned the place's `sun_azimuth` to -25 to bring it across the armchair/TV corner). A "sun patch target" option would help.
- An open moving box in the living room narrowed the stair-door approach to 0.4 m and broke `walk` (no_nav_path at stair/attic); ~3 min to spot. A walk warning naming the narrowing prop would help.
- `table_setting_one` placed with yaw 180 near the table edge put the cup off the cloth; needed one re-shoot.
- Hall look-out view (`ShotJoin_hall-S_porch`) median 41.7 ms (target 40); a shorter `sun_shadow_distance` (20) didn't help in a noisy re-run, so I reverted it.
- Minutes lost: ~8. Downloads: 0. Generated art: 1 (`art/sale_sign.png`).

## Polish pass (REVIEW.md), 2026-12-07
- Blown-out windows came from DaylightWindow's default `day_exposure = 2.0` plus `day_veil = 0.35`: the room's exposure doubles, so the view out turns white. Setting `day_exposure = 1.0`, `day_veil = 0.05` and raising `sun_strength`/`sky_strength` fixed it. The module's dusk defaults (or the guide) should say this.
- The sun patch edges are fixed in `daylight_window.gd` (spot_angle_attenuation 4, shadow_blur 1.5), and the weather has no sun-elevation control. At a 7° dusk sun the patch always lands high on the far wall as a hard rectangle, never "long and low across the floor". A per-window `patch_softness` and a per-place sun elevation would help.
- `assets/shared/props/home/*` wall frames face −Z (gen_home.py convention), so on a west wall the yaw is −90, not +90. I lost one draft to this. `places/q3-house/modules/stair_wood.tscn` uses +90 on a −X wall and may have the same bug.
- dining_table.gltf's cloth mesh has smeared normals/UVs (moiré band in sun). Overriding its material made it worse. I hid it via `[editable]` and built a CSG cloth that uses the gingham region of the model's own texture. A `tablecloth` prop would help.
- No sheeted wardrobe, garden shed or washing-line prop; I built the washing line from CSG.
- stair_half has no width option: I narrowed it with two solid CSG wall fills and a second `Stairs` node as the runner.
- Minutes lost: ~5. Downloads: 0.
