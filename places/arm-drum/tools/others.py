"""Pictures of the three drums the bench does not hold (Long room, Listening room, Lens room) with their ways to the cars:
swaps them into place.tscn, shoots, and puts the bench back. Run from the repo root."""
import json, math, pathlib, subprocess
H = pathlib.Path("places/arm-drum"); S = H / "place.tscn"; keep = S.read_text()
M = json.load(open(H / "tools/measure.json")); T = json.load(open("places/armillary/parts/drum/stops.json"))
PL = {"long": (0, 6), "listen": (40, 2), "lens": (-50, 2)}
V = lambda p: "Vector3(%s)" % ", ".join("%g" % round(c, 3) for c in p)
head = keep[:keep.index("\n[node name=")]; out = []; names = []
for d in PL: head += f'\n[ext_resource type="PackedScene" path="res://places/armillary/parts/drum/drum_{d}.tscn" id="o_{d}"]'
i = keep.index("\n[node name="); j = keep.index('\n[node name="Spawn"'); out.append(keep[i:j])
out.append('\n[node name="Spawn" type="Marker3D" parent="."]\nposition = Vector3(0, 6, -2)\nscript = ExtResource("marker")\nkind = "spawn"\n')
def shot(n, d, a, b, fov=65):
    (x, y) = PL[d]; w = lambda p: (x + p[0], y + p[1], -p[2]); names.append(n)
    out.append(f'\n[node name="{n}" type="Marker3D" parent="."]\nposition = {V(w(a))}\nscript = ExtResource("marker")\naim = true\naim_at = {V(w(b))}\nfov = {float(fov)}\n')
for d, (x, y) in PL.items():
    out.append(f'\n[node name="{d}" parent="." instance=ExtResource("o_{d}")]\nposition = {V((x, y, 0))}\nrotation_degrees = Vector3(0, 0, 0)\n')
    for k, f in enumerate(M[d]["floors"]):
        for n, p in enumerate(f["lamps"]): out.append(f'\n[node name="L{d}{k}{n}" parent="." instance=ExtResource("pendant")]\nposition = {V((x + p[0], y + p[1], p[2]))}\ndrop = 0.5\nenergy = 2.8\nlight_range = 8.0\n')
def floor(d, k): f = M[d]["floors"][k]; return f["y"], f["run"]
for d, n in (("long", 2), ("listen", 0)):
    y, (u0, u1) = floor(d, n); dr = T[f"{d}/{'inner' if d == 'long' else 'middle'}"]; s = 1 if dr["door"]["side"] == "E" else -1; at = dr["door"]["at"]
    shot(d + "Room", d, (-1.5 * s, y + 1.62, u0 + .8), (1.0 * s, y + 1.2, u1)); shot(d + "Gallery", d, (5.25 * s, y + 1.62, at), (5.3 * s, y + 1.3, at + (6 if d == "long" else -6)))
    shot(d + "Out", d, (20 * s, y + 5, at + (14 if d == "long" else -14)), (3 * s, y, at), 55)
y, r = floor("long", 0); shot("longEntry", "long", (.3, y + 1.62, r[0] + .8), (0, y + 2, 20)); y, r = floor("listen", 4); shot("listenGlass", "listen", (1, y + 1.62, r[0] + .8), (-.5, y + 1.8, r[1] + 3))
for k in (0, 7): y, r = floor("lens", k); shot(f"lensFloor{k + 1}", "lens", (-1.2, y + 1.62, r[0] + .7), (1, y + 1.1, r[1]))
for ring in ("inner", "middle"):
    f = T[f"lens/{ring}"]["flight"]; a, b = f["a"], f["b"]; l = math.dist(a, b); q = [(b[i] - a[i]) / l for i in (0, 1)]
    shot(f"lens_{ring}_up", "lens", (a[0] - q[0] * .7, f["level"] + 1.62, a[1] - q[1] * .7), (b[0], f["top"] + .6, b[1]), 70); shot(f"lens_{ring}_down", "lens", (b[0] + q[0] * .5, f["top"] + 1.62, b[1] + q[1] * .5), (a[0], f["level"] + 1.2, a[1]), 70)
    shot(f"lens_{ring}_out", "lens", (a[0] + 16, f["level"] + 7, a[1] - 14), ((a[0] + b[0]) / 2, f["level"] + 2, (a[1] + b[1]) / 2), 60)
try:
    S.write_text(head + "\n" + "".join(out))
    subprocess.run(["./wander", "shots", "arm-drum", "--only", ",".join(names)])
finally: S.write_text(keep)
