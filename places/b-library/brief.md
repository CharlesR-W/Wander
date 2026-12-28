# b-library: wing brief (shell stage)

The full wing brief for this place is in the B-trial task (library wing of the polar station). The shell follows it, with
these stage decisions: shelves are `shelf_run` (walnut); the arms are one scene (`modules/arm.tscn`) instanced twice
inside `modules/b_library.tscn`; the tunnel alcove is a tiny module (`modules/alcove.tscn`); the set pieces are left out
(`furnish_notes.md` gives every zone and clear spot). The stub is turned 180° so the library sits unrotated
(library origin = place (54.6, 0, 5.65); N = −Z). Terrain is a flat snow field at +3.4, with holes over the stub, the stairwell and the library.
The scene text was written by a throwaway generator outside the repo; edit the .tscn files directly.

## Status log
- 2026-12-28: shell built (tunnel 8× stn_corridor + stair + alcove; 144 m two-arm glass-vault library with galleries, pauses, back aisles, sunken crossing, mezzanine, stairs A/B, canopy, fixtures; kitchen bases reused). 1 picture run, 3 walk runs; final walk 25/25 ok (stair B's lower flight is not used by the walker: it goes round by stair A).
- 2026-12-28: furnished from assets/gen/arctic-b via placement.toml + tools/quick/place.py (37 pieces; furniture.tscn hand-instanced in place.tscn), plus a bed screen and north-arm shelves by hand; seat/sofa/bed/stove lights moved to the pieces; Wp08, Wp25 and the S7 camera moved off furniture. 2 picture runs, 3 walk runs (25/25 ok). Stair B's 0.8 m approach left as is (the walker still returns by stair A); quote cards, whiteboards and gallery tables left out.
