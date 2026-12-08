"""Stand every Props/Views/Events child that has metadata/snap (= height above ground) on the island
top under it: runs tools/probe.tscn with PROBE_SNAP=1 and rewrites the y of their positions.
Run from the repo root: python3 places/adv-isles/tools/snap.py"""
import os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
G = os.path.expanduser("~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64")
out = subprocess.run([G, "--headless", "--path", ROOT, "res://places/adv-isles/tools/probe.tscn"],
                     env=dict(os.environ, PROBE_SNAP="1"), capture_output=True, text=True).stdout
P = os.path.join(ROOT, "places/adv-isles/place.tscn")
s = open(P).read()
n = 0
for line in out.splitlines():
    if not line.startswith("SNAP "):
        continue
    _, grp, name, g = line.split()
    m = re.search(r'\[node name="%s"[^\]]*parent="%s"[^\]]*\]\n((?:[^\[\n].*\n)*)' % (re.escape(name), grp), s)
    if not m:
        print("missing", grp, name); continue
    body = m.group(1)
    off = float(re.search(r'metadata/snap = ([-\d.]+)', body).group(1))
    pm = re.search(r'position = Vector3\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)', body)
    nb = body.replace(pm.group(0), "position = Vector3(%s, %.2f, %s)" % (pm.group(1), float(g) + off, pm.group(3)))
    s = s[:m.start(1)] + nb + s[m.end(1):]
    n += 1
open(P, "w").write(s)
print("snapped", n)
