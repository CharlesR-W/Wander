# Gaps (q-motel)
- No rain: no precipitation/rain-streak or window-drip part for a non-snow level; used the hail-on-glass loop as a stand-in. A "rain" kit node (particles + puddle sheen) is the big miss.
- No bed, nightstand lamp, dresser, TV or reception-counter prefabs; the library bed model is a multi-variant set with a 2 m offset, so I built them from CSG boxes (~10 min).
- Fixture has no TV-glow/screen-light kind; used a bare OmniLight3D. A static-screen TV prop (the CRT is small and its texture is not obviously static) was missing.
- No neon/sign prop; sign is emissive boxes with no text. A text-to-emissive-sign helper would help.
- No pre-made emissive/flickering material for signs.
- First scene failed to load twice because sub_resource vs ext_resource ids are easy to mix up by hand (~3 min); `check` error only gave a line number.
- Exterior walls inherit the interior material (office is red-orange plaster outside); Room has no separate outer material.
- Lot/ground needed a manual slab sitting 1 cm under the floors (0.25 m step broke the navmesh; ~4 min).
- Wood087 material tiles with strong stripes on CSG counters/bed; no UV-scale control per box.
- Perf is flat ~33 ms everywhere (volumetric fog suspected); not investigated.

## Improvement pass
- No exterior wall material on Room: office outside still plaster tinted by the sign; no "soffit/roof/fascia" part (built Roof/Fascia/Soffit from CSG boxes).
- Rain still missing as a part: hand-wrote GPUParticles3D + ParticleProcessMaterial + QuadMesh sub-resources (~10 min); streaks near the camera look chunky. A `Rain` kit node following the player, with puddle sheen, is the real fix.
- No car, streetlight, parking-bay, puddle, key-board or sign-with-text prefabs; all CSG/Label3D by hand (~15 min).
- `lamp` Fixture draws a big shade even with source_glow 0; used `bulb` for soffit light. A "no visible source" kind would help.
- Dissected: crt.tscn scaled 1.8 shows a floating tilted keyboard slab (that was the "shelf" in the review); replaced with CSG TV. Library models (side table, nightstand, cabinet, pillow) are multi-variant sets or have wildly wrong scale (arctic_pillow is 80 m), so unusable quickly.
- Door slabs are centred, not hinged, and block the nav if placed in an opening; open-door placement by hand cost one walk run.
- Local materials made in places/q-motel/materials: brick_small (scale 0.75), carpet_dim, wallpaper, laminate, puddle, raindrop, lines. Material UV scale/tint should be an override on Room.
- Treeline (core/kit/treeline.gd) and distant streetlights are not visible from any shot; the lot still fades to black. Perf unchanged: ~31-36 ms median (GPU-bound, volumetric fog + SSIL suspected; not investigated).
- No new downloads.

## Review-fix pass 2
- The big black slab at spawn was a glossy-black puddle CSG reflecting the empty sky, not the car; a puddle part (or a sky/reflection probe) would avoid that trap (~6 min lost).
- Fixture `lamp` kind always draws a shade: replaced bedside, TV-glow and sign lights with bare OmniLight3D. Still wanted: a "no visible source" kind.
- Still no exterior skin on Room: faked with a thin CSG siding box plus subtracted holes (and had to cut the return wall's door hole after a walk showed no_nav_path).
- Rain has no near-camera cull; used distance_fade on the raindrop material (works). A Rain kit node is still the proper fix.
- Treeline still not visible: no horizon glow or sky behind it, so silhouettes need a lighter backdrop. Skipped.
- No downloads. WoodSiding009 (already in library) used for the office exterior.
