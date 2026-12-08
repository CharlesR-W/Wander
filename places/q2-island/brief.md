# q2-island
Idea: Myst-like foggy island. Arrive on a jetty, climb a path to a keeper's cottage (study with books + brass armillary), climb a round tower to look over the fog.
Env: foggy_island, Look: source. Terrain island, treeline far shore.
Modules/joins: yard (origin) <- slope (N to yard.S) <- jetty (S to slope.S); porch (S yard.N) -> study (S porch.N) -> tower (S study.E). Facade on study.
Route: jetty end -> slope -> yard -> porch -> study -> tower top.
Touches: facade sign "KEEPER'S HOUSE" with wood siding + chimney; hand-placed note on the desk; sea ambience + gulls/wind AudioStreamPlayer3D; fog buoy at the jetty.
Sound: env_sea at jetty, env_birds_wind over the island.

## Result
Built: jetty -> yard -> stone slope up -> porch -> study (books, armillary, readable keeper's note) with
the round tower beside the yard (spiral stair, deck over the fog), buoys, sea and wind sound.
Render runs: 14 (5 walk + 5 draft shots + ... walk x7, shots draft x5, full shots x1, perf x1).
Quality bar: 1 pass; 2 pass; 3 pass (ramps/terrain ok); 4 pass; 5 pass (fog, far shore, sea);
6 pass (jetty spawn, cottage, study desk, tower deck sea view); 7 pass (walk all ok, 7/7).
Caveat: jetty sits on grass with sea only at the sides (weak arrival).
Another hour: carve the shore so the jetty enters the sea, retext the fingerpost, add a lit window in the facade.
