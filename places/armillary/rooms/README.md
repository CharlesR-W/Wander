# Furnished rooms

## Sun hall (`sun_hall.tscn`)

Furnishing only. Instance it at the origin, unrotated, beside `parts/centre/sun_hall.tscn`. Bench: `places/arm-room-sun`.

**Do not hand-edit the scene.** It is laid out by bearing and radius in `places/arm-room-sun/layout.py`, which writes
both this scene and the bench: `python3 places/arm-room-sun/layout.py` from the repo root.

- **Live survey map attaches at** `Work/Comparator/LiveMapDisplay`. Its markers `Optical` ("WHAT IS THERE") and `Magnetic`
  ("THE GHOST") lie on the two glasses, +Z out of the glass. The painted tubes stay until then.
- **Still point** (`Still`): nothing of iron within 1.3 m of the centre; the stand for pockets is at 1.95 m. Its lamp hangs from the crown.
- **Sound** (`Sound`): valve hum and relays come from the ranks and cut off at 7.6-8 m, so they are silent at the centre, 8.75 m
  away. Made by `rooms/audio/make_sun_sound.py`; levels set by number, not yet by ear.
- **Walk** needs `metadata/nav_partition = 2` on the place root, and the storm and exterior in group `nav_skip`.
- **Frame time** (ultra, 1920x1200, median, with storm and exterior): ShotBalcony 11.6 ms, ShotGallery 11.5, ShotAcross 11.0. Over the 10 ms budget.

### Shell lamps to turn down

The shell's own lamps wash out the pools. Put these overrides in the assembled place (`<shell>` is the shell's node path):

```
[node name="Corona" parent="<shell>/Lamps"]
light_energy = 2.3

[node name="CoronaGlobe0" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe1" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe2" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe3" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe4" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe5" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="Under0" parent="<shell>/Lamps"]
shadows = false
energy = 1.5

[node name="Under2" parent="<shell>/Lamps"]
shadows = false
energy = 1.5

[node name="Under4" parent="<shell>/Lamps"]
shadows = false
energy = 1.5

[node name="Under6" parent="<shell>/Lamps"]
shadows = false
energy = 1.5

[node name="Under1" parent="<shell>/Lamps"]
energy = 1.5

[node name="Under3" parent="<shell>/Lamps"]
energy = 1.5

[node name="Under5" parent="<shell>/Lamps"]
energy = 1.5

[node name="Under7" parent="<shell>/Lamps"]
energy = 1.5
```
