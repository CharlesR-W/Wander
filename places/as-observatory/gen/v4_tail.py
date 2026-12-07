
# ---------------------------------------------------------------- indoors + sound (boxes reach ~0.3 m into walls)
def indoors(name, pos, size, sky, day, rot=0.0, extra=()):
    p = [f"position = {v(*pos)}", 'script = ExtResource("indoors")', f"size = {v(*size)}",
         f"sky_visible = {'true' if sky else 'false'}", f"daylight = {day}"]
    if rot: p.append(f"rotation_degrees = Vector3(0, {rot}, 0)")
    if sky: p += ["base_ambient = Color(0.66, 0.7, 0.76, 1)", "base_ambient_energy = 0.22"]
    if not sky: p += ["base_ambient = Color(0.62, 0.62, 0.64, 1)", f"base_ambient_energy = {0.12 if name == 'TunnelIndoors' else 0.3}"]
    node(name, ".", "Node3D", props=p + list(extra))
indoors("TunnelIndoors", (0, -6, 40.8), (3.0, 3.1, 71.6), False, 0.0)
indoors("AlcoveIndoors", (2.3, -6, 41.0), (2.2, 2.7, 3.0), False, 0.0)
indoors("LobbyIndoors", (0, -6, 2), (6.6, 3.2, 6.6), False, 0.0)
# drum: concealed until you look up through the hatch
indoors("DrumIndoors", (0, -3, 2), (3.4, TER + 3.0, 3.4), False, 0.0,
        extra=[f"portals = Array[AABB]([AABB(-1.5, {TER + 3.0 - 0.3:.3f}, -1.5, 3, 0.6, 3)])"])
# dome: stacked octagons (two rotated boxes each) following the sphere, from the snow bowl up; seams at +2.9 and +4.4
# stay clear of eye height on the deck (+2.50) and the mezzanine (+4.27)
YS = [-1.0, 2.9, 4.4, 5.9, 7.3, 8.6, 9.8, 10.9, DC[1] + RG + 0.2]
for j, (y0, y1) in enumerate(zip(YS, YS[1:])):
    half = math.sqrt(max(0.5, RG * RG - (max(y1 if j else 2.9, DC[1]) - DC[1]) ** 2)) + (0.15 if j == 0 else -0.05)
    for i, rot in enumerate([0.0, 45.0]):
        indoors(f"DomeIndoors{j}{i}", (DC[0], y0, DC[2]), (2 * half, y1 - y0, 2 * half), True, 0.55, rot=rot,
                extra=["storm_cast = 0.3", "exposure = 0.92", "contrast = 1.12", "saturation = 1.08"])
indoors("PorchIndoors", (0.65, RING, -4.2), (3.5, 2.6, 3.5), True, 0.55)
# ---------------------------------------------------------------- sound (docs/arctic-prep/SOUND_PLAN.md: effective level = -23 LUFS + volume_db)
E("AudioStream", "res://assets/shared/audio/ambience/arctic_plant_thrum.ogg", "thrum")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_glass_hall.ogg", "glasshall")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_glass_ticks.ogg", "ticks")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_glass_ticks_b.ogg", "ticksb")
def zone(name, pos, stream, vol, shapes):
    """shapes: list of (id, kind 'box'|'cyl', size or (r, h), local offset)."""
    node(name, ".", "Area3D", props=[f"position = {v(*pos)}", 'script = ExtResource("ambient")', f'stream = ExtResource("{stream}")', f"volume_db = {vol}"])
    for k, (sid, kind, size, off) in enumerate(shapes):
        if kind == "box": S(f'[sub_resource type="BoxShape3D" id="{sid}"]\nsize = {v(*size)}')
        else: S(f'[sub_resource type="CylinderShape3D" id="{sid}"]\nheight = {size[1]}\nradius = {size[0]}')
        node(f"Shape{k}" if k else "Shape", name, "CollisionShape3D", props=[f"position = {v(*off)}", f'shape = SubResource("{sid}")'])
# tunnel: plant thrum (eff -47), also over the halfway alcove
zone("TunnelTone", (0, -4.6, 40.8), "thrum", -24.0, [("TunnelTone_box", "box", (2.4, 2.8, 71.0), (0, 0, 0)), ("TunnelTone_alcove", "box", (2.2, 2.7, 3.0), (2.3, -0.05, 0.2))])
# lobby: soft ventilation (eff -45), also over the helix foot up to wing y -1 where the dome zone starts
zone("LobbyTone", (0, -4.5, 2), "hvac", -22.0, [("LobbyTone_box", "box", (6, 3, 6), (0, 0, 0)), ("LobbyTone_helix", "box", (3.4, 2.0, 3.4), (0, 2.5, 0))])
# dome: glass hall tone (eff -45) and wind on the glass (eff -41). One cylinder r 13 about the dome centre, y -1..12: inside the
# glass at walking height (shell r 13.1 at +2.5, 12.4 at the mezzanine eye), clear of the docked car (z -4.5 at x 1.2; car end -6.05);
# plus the porch box (as PorchIndoors), which overlaps the cylinder, so walking out to the dock never leaves the zone.
DZ = (DC[0], 5.5, DC[2]); POFF = (0.65 - DC[0], RING + 1.3 - 5.5, -4.2 - DC[2])
zone("DomeTone", DZ, "glasshall", -22.0, [("DomeTone_cyl", "cyl", (13.0, 13.0), (0, 0, 0)), ("DomeTone_porch", "box", (3.5, 2.6, 3.5), POFF)])
zone("DomeWind", DZ, "windmuff", -18.0, [("DomeWind_cyl", "cyl", (13.0, 13.0), (0, 0, 0)), ("DomeWind_porch", "box", (3.5, 2.6, 3.5), POFF)])
# two thermal ticks in the glazing, different variants and pitches so they never run in step
for name, p, st, pitch in [("DomeTicks0", (17.6, 6.0, 6.2), "ticks", 1.0), ("DomeTicks1", (2.6, 7.5, 13.2), "ticksb", 0.93)]:
    node(name, ".", "AudioStreamPlayer3D", props=[f"position = {v(*p)}", f'stream = ExtResource("{st}")', "volume_db = -10.0", "unit_size = 3.0",
         "max_distance = 20.0", f"pitch_scale = {pitch}", "autoplay = true"])

# ---------------------------------------------------------------- markers (wing frame)
EYE = 1.62
marker("ObsShotTunnelSouth", (0.3, -4.38, 75.6), aim=(0, -4.6, 5), note="tunnel mouth from the spine: the long plain tunnel, lobby light at the end")
marker("ObsShotAlcove", (-0.7, -4.38, 43.3), aim=(3.6, -4.8, 40.7), note="halfway alcove: bench and the glazed panel onto raw ice")
marker("ObsShotTunnelNorth", (0.2, -4.38, 12.0), aim=(0, -4.7, 0), note="end of the tunnel: the lobby and the helix foot")
marker("ObsShotLobby", (2.5, -4.38, 4.5), aim=(-0.3, -4.0, 1.0), note="lobby: helix standing free under the round opening")
marker("ObsShotDrumUp", (-0.62, -2.3, 2.58), aim=(0.6, 1.6, 1.3), note="on the helix in the concrete drum, looking up to the hatch")
marker("ObsShotEmerge", (-0.87, TER - 2 * SH + EYE, 2.25), aim=(10.0, RING + 1.2, 4.0), note="on the helix, head coming up through the hatch: mezzanine, the maze, the glass")
marker("ObsShotArrive", (1.4, TER + EYE, 3.3), aim=(12.0, RING + 0.4, 4.0), note="stepping off the helix: down over the maze to the glass and the snow")
marker("ObsShotTerraceDown", (2.3, TER + EYE, 1.0), aim=(11.0, RING, 6.0), note="at the balustrade, looking down on the maze")
marker("ObsShotTerraceDownN", (2.2, TER + EYE, 3.6), aim=(11.0, RING, -2.0), note="at the balustrade, looking down on the maze's north half and the crevasse side")
marker("ObsShotTerrace", (1.6, TER + EYE, -0.7), aim=(-1.4, TER + 0.6, 7.0), note="the mezzanine from its north end: hatch, sitting room, kitchenette")
marker("ObsShotKitchen", (1.7, TER + EYE, 3.9), aim=(-2.9, TER + 0.9, 6.6), note="the kitchenette against the west glass")
marker("ObsShotFromTerrace", (0.2, TER + 1.15, 5.8), aim=(14.0, RING + 1.0, 2.0), note="seated in the armchairs: over the maze to the glass and the landscape")
marker("ObsShotToCar", (1.6, TER + EYE, -0.9), aim=(0.0, RING + 1.6, -11.0), note="from the north chair: the car's box outside, past the porch")
marker("ObsShotMazeAxis", (6.0, RING + EYE, 2.9), aim=(20.0, RING + 1.1, 3.2), note="at the stair foot: down the axis through the reading room to the east glass")
marker("ObsShotMazeRow", (7.4, RING + EYE, 1.3), aim=(7.6, RING + 0.6, -7.0), note="in the north-west desk bay: over the desk to the north glass")
marker("ObsShotMazeBack", (12.6, RING + EYE, 2.6), aim=(0.0, TER + 1.2, 3.2), note="from the east column back to the mezzanine over the walls")
marker("ObsShotGlassFloor", (16.4, RING + EYE, -3.2), aim=(17.6, 0.0, 1.0), note="on the rim: snow and the deck's frame under your feet")
marker("ObsShotGlassClearing", (11.2, RING + EYE, 2.4), aim=(6.8, RING + 0.5, 6.4), note="the reading room: the big table under its pendants")
marker("ObsShotDesk", (10.1, RING + 1.2, 0.5), aim=(10.1, RING + 0.9, -9.0), note="seated at the north-east desk: out over the rim to the crevasse")
marker("ObsShotDoor", (4.4, RING + EYE, -2.6), aim=(0.2, RING + 1.1, -3.8), note="the forecourt: the door to the car at the north-west skin")
marker("ObsShotLounge", (3.6, RING + EYE, 8.4), aim=(0.0, RING + 0.6, 11.4), note="the lounge bay below the mezzanine's south end")
marker("ObsShotAlongFace", (4.1, RING + EYE, -0.9), aim=(4.1, RING + 1.0, 6.6), note="the west column along the mezzanine's book-lined face to the stair nook")
marker("ObsShotStairUp", (7.0, RING + EYE, 2.7), aim=(2.6, TER + 1.0, 2.7), note="at the stair foot, looking up to the mezzanine")
marker("ObsShotTerraceSeats", (2.2, TER + EYE, 1.0), aim=(-0.6, TER + 0.5, 7.0), note="on the mezzanine: the armchairs, the kitchenette, the window seat")
marker("ObsShotUnderDeck", (8.6, RING + EYE, 11.4), aim=(8.6, RING + 0.6, 17.5), note="the work table at the south glass")
marker("ObsShotRim", (19.2, RING + EYE, 9.4), aim=(12.0, RING + 1.0, 17.0), note="walking the rim: the bench, the glass, the snow below")
marker("ObsShotPorch", (0.9, RING + EYE, -4.9), aim=(0.0, RING + 1.2, -7.0), note="inside the porch: landing A")
marker("ObsShotOutside", (34, 1.7, 25), aim=(8.6, 3.5, 6.2), note="the dome from the snow")
marker("ObsShotFromNorth", (1.5, 2.5, -57), aim=(8.6, 3.5, 6.2), note="the dome from the far room's side (57 m north)")
bf = (B0 - 30) % 360
wps = [(901, (0, -6, 74.5), "tunnel mouth"), (902, (2.4, -6, 41.0), "alcove"), (903, (0, -6, 8.0), "tunnel north end"),
       (904, (2.2, -6, 2.5), "lobby east of the helix"), (905, bearing(1.9, bf, -6), "foot of the helix"),
       (906, bearing(0.95, B0 + 22 * DTH, yn(B0 + 22 * DTH, 0) - 0.03), "half way up the helix"),
       (907, bearing(1.0, B0 + 45 * DTH, yn(B0 + 45 * DTH, 0) - 0.03), "near the top of the helix"),
       (908, (1.8, TER, 3.3), "out of the hatch onto the mezzanine"), (909, (1.5, TER, 4.4), "sitting room"),
       (910, (-1.6, TER, 5.6), "kitchenette"), (911, (1.9, TER, -0.2), "by the north chair"),
       (912, (6.2, RING, 3.2), "down the stair"), (913, (8.6, RING, 3.0), "the reading room"),
       (914, (19.4, RING, 5.4), "east end of the axis"), (915, (16.5, RING, -3.0), "north-east rim"),
       (916, (10.1, RING, 0.9), "north-east desk bay"), (917, (7.1, RING, 0.9), "north-west desk bay"),
       (918, (2.0, RING, -2.6), "forecourt"), (919, (0.4, RING, -5.0), "through the door into the porch"),
       (920, (4.1, RING, 5.4), "the nook by the stair"), (921, (2.6, RING, 8.5), "the lounge bay"), (922, (8.6, RING, 9.2), "south row"),
       (923, (11.6, RING, 14.0), "the south work table"),
       (1301, (6.2, RING, 3.4), "back at the foot of the stair"), (1302, (1.8, TER, 3.3), "back up on the mezzanine"),
       (1303, (-2.1, -6, 0.3), "back down in the lobby"),
       (1304, (0, -6, 75.5), "back at the tunnel mouth")]
for o, p, n in wps:
    marker(f"ObsWp{o}", p, kind="waypoint", order=o, note=n)

# perf experiments only (unset in normal builds): OBS_PERF_ONLY=Arrive,MazeAxis keeps those shot markers; OBS_VAR toggles parts
import os, re as _re
_only = [x for x in os.environ.get("OBS_PERF_ONLY", "").split(",") if x]
_var = set(x for x in os.environ.get("OBS_VAR", "").split(",") if x)
def _keep(t):
    m = _re.match(r'\[node name="([^"]+)"(?: type="[^"]+")? parent="([^"]+)"', t)
    if not m: return True
    nm, par = m.group(1), m.group(2)
    top = nm if par == "." else par.split("/")[0]
    if _only and top.startswith("ObsShot") and top[7:] not in _only: return False
    if "nodrift" in _var and 'ExtResource("drift")' in t: return False
    if "noglassfloor" in _var and top == "DeckGlass": return False
    if "noshelves" in _var and ('ExtResource("shelf")' in t or top == "MazeFrame"): return False
    if "nostorm" in _var and nm == "SnowStormLight": return False
    if "nounder" in _var and nm.startswith("UnderGlow"): return False
    if "nodomeglass" in _var and top == "DomeGlass": return False
    if "noframe" in _var and top in ("DomeFrame", "DeckFrame"): return False
    return True
nodes = [t for t in nodes if _keep(t)]
if "noshadow" in _var: nodes = [t.replace("shadows = true", "shadows = false") for t in nodes]
if "unshadedfloor" in _var: ext = [(t, p.replace("obs_glass_floor.tres", "obs_glass_floor_unshaded.tres"), i) for (t, p, i) in ext]
with open(OUT, "w") as f:
    f.write(f"[gd_scene format=3]\n\n")
    for t, p, i in ext:
        f.write(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n')
    f.write("\n")
    for s in subs: f.write(s + "\n\n")
    f.write("\n\n".join(nodes) + "\n")
    for e in EDITABLE: f.write(f'\n[editable path="{e}"]\n')
print("wrote", OUT, len(nodes), "nodes")
