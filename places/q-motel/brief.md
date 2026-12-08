# Q Motel
Idea: roadside motel at night, light rain. Lonely warm pools of light; a place to stand and listen.
Spaces (interiors): Office 4x2.7x3.5 at origin; Walkway 10x2.6x2 (covered, open to the lot on +Z) east of office;
Room 12 4x2.6x4.5 north of walkway at x 7..11.
Route: spawn in lot (1.2,4) -> office door (S wall) -> office -> east door -> walkway -> Room 12 door -> bedside.
Light: red/green sign glow through office window, counter lamp, two bare bulbs on walkway, bedside lamp, TV blue flicker.
Materials: plaster walls, brown linoleum (office), Carpet004 (room), concrete walkway/lot, brick walkway walls, emissive sign.
Sound: room tone + fluoro hum in office, rain-on-glass + muffled wind on walkway, quiet room + hvac in room 12.

## Built
Office (counter, lamp, CRT, key board), covered brick walkway with two bulbs and open lot side, Room 12 (bed, bedside lamp, dresser, TV with blue glow). Neon MOTEL/VACANCY sign outside the office window throws red/green light in. Sound zones per space.
Render runs used: 6 (walk x3, shots draft, shots, perf). Perf ~33 ms median worst view.
With another hour: real rain, outside wall materials, parked car + puddles, door slab with key tag, readable sign text, a note on the counter, darker colour grade (office reads orange).

## Improvement pass
Added roof/fascia/lit soffit, blue-grey sky + fog, streetlights, treeline, road/curb, bay lines, puddles, rain particles, parked car, sign text, lower open rail, smaller brick, dimmer beige Room 12 with blue TV flicker, CSG nightstand/TV, throw and bigger pillows, key hooks/tags, bell, ledger, cold office tube, open door slabs, "12" plaque. Runs used: 6 (shots draft x2, walk x2, shots, perf). Perf median 31-36 ms (worst ShotBack 35.6, p95 40.6; ShotWalk 35.3, p95 39.4).
