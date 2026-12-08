# q2-motel
Idea: roadside motel at night, light rain; office, covered walkway, one guest room (bed, lamp, CRT static).
Environment: night_rain, Asphalt lot. Modules: road_walkway (origin), road_office (Door1), road_room (Door2).
Route: lot -> office -> walkway -> room. Touches: tall MOTEL/VACANCY sign with red/green glow lights, trash can,
wet-floor sign, shrubs at the dark edge, a rain loop, a gentle ramp from the lot onto the walkway.
Built: as above; 5 render runs (walk x3 incl. fixes, shots draft, shots x2, perf x1 = see reply).
Quality bar: 1 pass, 2 pass, 3 pass, 4 pass (walkway side wall plain but lit), 5 pass (dark fog/edge), 6 pass, 7 pass.
Perf: 00_spawn 27.7 ms, Shot_office_Window 32.6 ms median (<= 40).
Another hour: puddles/reflections, a parked car, a readable note on the bed, humming sign audio.

## Polish pass (7 render runs: shots draft, shots x3, walk, perf; shots x1 more)
Fixed: curtains flush/overlapping, bed (dark wood base, overhang, sheet strip, pillows), green blob, notice moved, carpet scale/darker, office register/ring tent/keys/lamp energy, lot (lane lines, bays, car with tail lights, streetlight, sign spill, far poles, shrubs), chair+ashtray replace crate. Perf: spawn 25.6 ms, Bed 29.7 ms.
Another hour: real car model, folded curtains, ceiling fixtures, wet puddle reflections.
