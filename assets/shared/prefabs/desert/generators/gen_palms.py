"""Generated date palms and reed / grass card clumps for the desert kit (assets/shared/prefabs/desert/).

Built with the nature set's tree machinery (assets/shared/prefabs/nature/generators/gen_trees.py, imported,
its outputs redirected here): the same near mesh / trimmed crossed impostor / opaque shadow proxy / dither
LOD layout, the same shaders (nature_bark, nature_foliage), so palms mix with the nature trees. Each palm:

  mesh/<name>.obj          bark trunk (surface 0) + fronds (surface 1): each frond is a curved rachis with its
                           two leaflet halves as ribbons in a shallow V (6 segments), from textures/palm_fronds.png
                           (1x4 atlas: 3 green fronds and a dead brown one, key_desert_art.py)
  mesh/<name>_far.obj      trimmed crossed impostor, textures/<name>_far.png baked from the near mesh
  mesh/<name>_shadow.obj   opaque shadow proxy: the trunk plus a narrow solid ribbon per frond (a star-shaped
                           shadow, not blobs)
  <name>.tscn              Near / Far (dithered crossfade at NEAR_END), Shadow, trunk collider, metadata

Run: python3 -I gen_palms.py [names]. Edit PALMS / COVER and re-run; never edit the outputs.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DES = HERE.parent
ROOT = DES.parents[3]
sys.path.insert(0, str(ROOT / "assets/shared/prefabs/nature/generators"))
import gen_trees as gt   # noqa: E402
from gen_trees import Tree, v, unit, rot, write_obj   # noqa: E402

gt.NAT = DES   # file outputs (impostor png/obj, shadow obj, bark .tres) land in the desert kit
RESD = "res://assets/shared/prefabs/desert"
NEAR_END, MARGIN = gt.NEAR_END, gt.MARGIN

PALM_BARK = tuple(f"res://assets/library/textures/palm_bark/palm_bark_{k}_2k.jpg" for k in ("diff", "nor_gl", "rough"))
# Poly Haven palm_bark (CC0): fibrous horizontal leaf-base rings, 1.86 m per repeat
gt.BARK["palm"] = (PALM_BARK, dict(tint_low=(1.45, 1.3, 1.1), tint_high=(1.6, 1.4, 1.15), tint_from=0.0, tint_to=1.0, uv=(0.6, 0.6)))
gt.FOLIAGE["palm"] = ("palm_fronds", (0.0, 0.5), 1.0)
gt.TRANSLUCENCY["palm"] = 0.6
ROWS = 4           # palm_fronds.png: 1 x 4 atlas, rows 0-2 green, row 3 dead
FROND_ASPECT = 0.25  # full frond width / length in the atlas cells (key_desert_art.py prints ~0.24-0.27)


def frond(t, rnd, base, az, elev0, L, droop, row, vee, centre, nseg=6, width_k=0.85, twist=0.0, shadow=None):
    """One frond: rachis in the vertical plane of azimuth az, leaving at elev0 (rad) and bending down by droop
    (rad) toward the tip (more near the tip); leaflet halves as two ribbons tilted up from the frond plane by
    vee (rad). Card UVs: u 0 at the stem base .. 1 at the tip, rachis on the row's centre line."""
    out = v(math.cos(az), 0, math.sin(az))
    S0 = v(-math.sin(az), 0, math.cos(az))
    pts, tans = [np.asarray(base, float)], []
    step = L / nseg
    for i in range(nseg + 1):
        s = i / nseg
        a = elev0 - droop * s ** 1.6
        d = out * math.cos(a) + v(0, 1, 0) * math.sin(a)
        tans.append(d)
        if i < nseg:
            pts.append(pts[-1] + d * step)
    W = L * FROND_ASPECT * width_k / 2
    v0, v1 = row / ROWS, (row + 1) / ROWS
    rings = []
    for i in range(nseg + 1):
        s = i / nseg
        T = tans[i]
        S = rot(T, twist * s, S0)
        N = unit(np.cross(S, T))
        L_ = unit(S * math.cos(vee) + N * math.sin(vee))
        R_ = unit(-S * math.cos(vee) + N * math.sin(vee))
        p = pts[i]
        nrm = unit(unit(p - centre) + N * 0.6)
        rings.append((p, p + L_ * W, p + R_ * W, nrm, s))
    for i in range(nseg):
        (pa, la, ra, na, sa), (pb, lb, rb, nb, sb) = rings[i], rings[i + 1]
        vm = (v0 + v1) / 2
        # left half: image top (v0) .. rachis (vm)
        A, B, C, D = (pa, na, (sa, vm)), (pb, nb, (sb, vm)), (lb, nb, (sb, v0)), (la, na, (sa, v0))
        t.P["leaf"] += [(A, B, C), (A, C, D)]
        A, B, C, D = (pa, na, (sa, vm)), (ra, na, (sa, v1)), (rb, nb, (sb, v1)), (pb, nb, (sb, vm))
        t.P["leaf"] += [(A, B, C), (A, C, D)]
    if shadow is not None:   # narrow solid ribbon, every other ring: the leaflets cover about half the card
        for i in range(0, nseg, 2):
            j = min(i + 2, nseg)
            (pa, la, ra, na, _), (pb, lb, rb, nb, _) = rings[i], rings[j]
            k = 0.5
            ql, qr = pa + (la - pa) * k, pa + (ra - pa) * k
            pl, pr = pb + (lb - pb) * k, pb + (rb - pb) * k
            up = v(0, 1, 0)
            shadow += [((ql, up, (0, 0)), (qr, up, (0, 0)), (pr, up, (0, 0))), ((ql, up, (0, 0)), (pr, up, (0, 0)), (pl, up, (0, 0)))]


def date_palm(seed, H, n_green=46, n_dead=9, bend=0.8, Lmax=4.6, trunk_r=0.27, crown_k=1.0):
    """Date palm: rough trunk (gently curved by `bend` m at the top), a dense crown of long arching fronds
    from steep young ones at the top to drooping old ones, and a few dead brown fronds hanging below."""
    rnd = random.Random(seed)
    t = Tree()
    shadow = []
    baz = rnd.uniform(0, 6.28)
    bdir = v(math.cos(baz), 0, math.sin(baz))
    n = 14
    trunk, radii = [], []
    for i in range(n):
        f = i / (n - 1)
        h = -0.3 + (H + 0.3) * f
        off = bdir * bend * f ** 2 + v(rnd.uniform(-0.03, 0.03), 0, rnd.uniform(-0.03, 0.03)) * (0 < i < n - 1)
        trunk.append(v(0, h, 0) + off)
        r = trunk_r * (1.0 + 0.55 * max(0.0, 1 - h / 0.9) ** 2)        # root flare
        r *= 1.0 + 0.25 * max(0.0, (h - (H - 1.4)) / 1.4)                # head of old leaf bases
        radii.append(r)
    t.tube(trunk, radii, sides=9)
    top = trunk[-1]
    t.tube([top, top + v(0, 0.55, 0)], [radii[-1], 0.06], sides=9)   # the head: a cone of leaf bases into the crown
    centre = top + v(0, -0.6 * crown_k, 0)
    for i in range(n_green):
        f = i / (n_green - 1)                       # 0 = youngest (top, steep) .. 1 = oldest (low, drooping)
        az = i * 2.39996 + rnd.uniform(-0.15, 0.15)
        elev0 = math.radians(80 - 100 * f ** 0.85 + rnd.uniform(-7, 7))
        droop = math.radians(22 + 68 * f + rnd.uniform(-8, 8))
        L = Lmax * crown_k * (0.68 + 0.32 * min(1.0, f * 2.2)) * rnd.uniform(0.9, 1.06)
        b = top + v(math.cos(az), 0, math.sin(az)) * (0.12 + 0.12 * f) + v(0, 0.35 - 0.9 * f * crown_k, 0)
        frond(t, rnd, b, az, elev0, L, droop, rnd.randrange(3), math.radians(rnd.uniform(18, 30)), centre,
              twist=rnd.uniform(-0.5, 0.5), shadow=shadow)
    for j in range(4):                            # the unopened spear leaves at the very top (close the crown seen from below)
        az = rnd.uniform(0, 6.28)
        frond(t, rnd, top + v(0, 0.3, 0), az, math.radians(rnd.uniform(80, 88)), Lmax * crown_k * rnd.uniform(0.35, 0.5),
              math.radians(10), rnd.randrange(3), math.radians(8), centre, nseg=3, width_k=0.6)
    for j in range(n_dead):                       # dead fronds hanging close round the head
        az = rnd.uniform(0, 6.28)
        b = top + v(math.cos(az), 0, math.sin(az)) * 0.22 + v(0, -0.6 - rnd.uniform(0, 0.7) * crown_k, 0)
        elev0 = math.radians(rnd.uniform(-82, -62))
        L = min(Lmax * crown_k * rnd.uniform(0.62, 0.8), (b[1] - 0.25) / abs(math.sin(elev0)))   # stay above the ground
        frond(t, rnd, b, az, elev0, L, math.radians(rnd.uniform(-6, 6)), 3, math.radians(rnd.uniform(4, 14)), centre,
              nseg=4, width_k=0.7, twist=rnd.uniform(-1.0, 1.0), shadow=shadow)
    rad = v(3.6 * crown_k, 2.6 * crown_k, 3.6 * crown_k)
    return t, centre, rad, max(radii[2], trunk_r * 1.1), shadow


PALMS = {
    # name: (seed, trunk height m, kwargs, foliage tint (linear multiplier), sway m, summary)
    "palm_date_a": (3, 10.5, dict(bend=0.7), (0.74, 0.84, 0.44), 0.10,
                    "Date palm (Phoenix dactylifera), mature: straight rough trunk, dense crown of long arching fronds, dead fronds hanging under it"),
    "palm_date_b": (8, 13.5, dict(bend=1.6, n_green=42, n_dead=6, Lmax=4.4, trunk_r=0.25), (0.72, 0.82, 0.42), 0.12,
                    "Date palm, tall and gently curved: rough trunk, a slightly smaller crown high up"),
    "palm_date_c": (13, 2.6, dict(bend=0.25, n_green=36, n_dead=7, Lmax=4.0, trunk_r=0.3, crown_k=0.9), (0.76, 0.86, 0.46), 0.05,
                    "Young date palm: short thick trunk, crown of arching fronds from head height to 6 m"),
}


def build_palm(name):
    seed, H, kw, tint, sway, desc = PALMS[name]
    t, centre, rad, trunk_r, shadow = date_palm(seed, H, **kw)
    write_obj(DES / f"mesh/{name}.obj", [("bark",) + t.arrays("bark"), ("leaf",) + t.arrays("leaf")])
    (tw, th), (Wm, Hm) = gt.bake_impostor(name, t, centre, rad, "palm", "palm", tint, gt.AO_MIN, H)
    far_tris = sum(1 for l in open(DES / f"mesh/{name}_far.obj") if l.startswith("f "))
    S = Tree()
    S.P["bark"] = list(t.P["bark"]) + shadow
    p, n_, uv = S.arrays("bark")
    write_obj(DES / f"mesh/{name}_shadow.obj", [("shadow", p, n_, uv)])
    shadow_tris = S.tris()
    sway_h = H + 3
    gt.mat_bark(name, "palm", H)
    mp = DES / f"materials/{name}_bark.tres"
    mp.write_text(mp.read_text().replace("{SWAY}", str(sway * 0.5)).replace("{SWAYH}", str(sway_h)))
    gt.mat_foliage(DES / f"materials/{name}_leaf.tres", f"{RESD}/textures/palm_fronds.png", tint, centre, rad,
                   gt.AO_MIN, gt.NORMAL_UP, sway, sway_h, transl=gt.TRANSLUCENCY["palm"], lod=1)
    gt.mat_foliage(DES / f"materials/{name}_far.tres", f"{RESD}/textures/{name}_far.png", (1, 1, 1), centre, rad,
                   1.0, gt.NORMAL_UP, sway, sway_h, alpha_cut=0.5, boost=0.6, transl=gt.TRANSLUCENCY["palm"], edge=0.3,
                   lod=2, view_normal=True)
    near_tris = t.tris()
    lp = t.arrays("leaf")[0]
    area = float(sum(0.5 * np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) for q in lp))
    allp = np.concatenate([t.arrays(m)[0].reshape(-1, 3) for m in ("bark", "leaf")])
    w = allp[:, 0].max() - allp[:, 0].min()
    d = allp[:, 2].max() - allp[:, 2].min()
    top = allp[:, 1].max()
    radius = round(0.3 * max(w, d), 2)
    summary = (f"{desc}. Crown {w:.1f} x {d:.1f} m, {top:.1f} m tall (generated, gen_palms.py; bark Poly Haven palm_bark, "
               f"fronds GPT-image art). Near {near_tris} tris ({area:.0f} m2 of frond cards) to {NEAR_END:g} m (dithered crossfade +-{MARGIN:g} m), "
               f"then a {far_tris}-tri trimmed crossed impostor; shadows from an opaque {shadow_tris}-tri proxy; trunk collider")
    (DES / f"{name}.tscn").write_text(f"""[gd_scene format=3]

[ext_resource type="ArrayMesh" path="{RESD}/mesh/{name}.obj" id="mesh"]
[ext_resource type="ArrayMesh" path="{RESD}/mesh/{name}_far.obj" id="far"]
[ext_resource type="ArrayMesh" path="{RESD}/mesh/{name}_shadow.obj" id="shadow"]
[ext_resource type="Material" path="{RESD}/materials/{name}_bark.tres" id="bark"]
[ext_resource type="Material" path="{RESD}/materials/{name}_leaf.tres" id="leaf"]
[ext_resource type="Material" path="{RESD}/materials/{name}_far.tres" id="farmat"]

[sub_resource type="CylinderShape3D" id="trunk"]
radius = {trunk_r:.3f}
height = 3.0

[node name="{name}" type="Node3D"]
metadata/summary = "{summary}"
metadata/radius = {radius}
metadata/scatter = true
metadata/tris = {near_tris}
metadata/tris_far = {far_tris}
metadata/height = {top:.1f}

[node name="Near" type="MeshInstance3D" parent="."]
cast_shadow = 0
mesh = ExtResource("mesh")
surface_material_override/0 = ExtResource("bark")
surface_material_override/1 = ExtResource("leaf")
visibility_range_end = {NEAR_END + MARGIN + 4}

[node name="Far" type="MeshInstance3D" parent="."]
cast_shadow = 0
mesh = ExtResource("far")
surface_material_override/0 = ExtResource("farmat")
visibility_range_begin = {NEAR_END - MARGIN - 4}

[node name="Shadow" type="MeshInstance3D" parent="."]
cast_shadow = 3
mesh = ExtResource("shadow")
visibility_range_end = {NEAR_END + MARGIN + 4}

[node name="Body" type="StaticBody3D" parent="."]

[node name="Shape" type="CollisionShape3D" parent="Body"]
position = Vector3(0, 1.2, 0)
shape = SubResource("trunk")
""")
    print(f"{name}: near {near_tris} tris ({len(t.P['bark'])} bark, {len(t.P['leaf'])} leaf, {area:.0f} m2 cards), "
          f"{w:.1f}x{d:.1f}x{top:.1f} m, impostor {tw}x{th} {far_tris} tris, shadow {shadow_tris}")


# ------------------------------------------------------------------ crossed-card clumps (like nature COVER)
COVER = {
    # name: (texture, width m, height m, cards, alpha_cut, tint, sway, visible to m, summary)
    "reeds_plume": ("reeds_plume", 1.5, 2.3, 3, 0.4, (0.78, 0.8, 0.7), 0.12, 70.0,
                    "Common reed (Phragmites) clump: tall green stems and leaves under pale buff plume heads, for oasis and pond edges"),
    "reeds_green": ("reeds_green", 1.2, 1.25, 3, 0.4, (0.74, 0.78, 0.66), 0.08, 55.0,
                    "Rush / young reed clump: upright green blades, no flowers, for the shoreline under the tall reeds"),
    "shrub_desert_b": ("dry_shrub", 1.5, 0.95, 3, 0.45, (0.86, 0.8, 0.68), 0.02, 110.0,
                       "Desert saltbush mound: dense small grey-olive leaves on fine grey twigs, wider than tall"),
    "shrub_oasis": ("oasis_bush", 2.0, 1.9, 3, 0.45, (0.72, 0.78, 0.66), 0.04, 110.0,
                    "Lush oasis bush (oleander-like): dense dark green narrow leaves, a few pink flowers, for under the palms"),
    "grass_desert_tuft": ("oasis_grass", 1.1, 0.42, 2, 0.4, (0.85, 0.82, 0.72), 0.03, 35.0,
                          "Sparse wiry desert grass tuft, straw tips over green bases"),
}


def build_cover(name):
    tex, W, Hc, n, cut, tint, sway, vend, desc = COVER[name]
    t = Tree()
    for i in range(n):
        a = math.pi * i / n + 0.2
        d = v(math.cos(a), 0, math.sin(a))
        c = [(-d * W / 2 + v(0, -0.05, 0), (0.0, 1.0)), (d * W / 2 + v(0, -0.05, 0), (1.0, 1.0)),
             (d * W / 2 + v(0, Hc, 0), (1.0, 0.0)), (-d * W / 2 + v(0, Hc, 0), (0.0, 0.0))]
        up = v(0, 1, 0)
        q = [(p_, up, uv) for p_, uv in c]
        t.P["leaf"] += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    p_, n_, uv = t.arrays("leaf")
    write_obj(DES / f"mesh/{name}.obj", [("leaf", p_, n_, uv)])
    gt.mat_foliage(DES / f"materials/{name}.tres", f"{RESD}/textures/{tex}.png", tint, (0, Hc * 0.4, 0),
                   (W * 0.5, Hc * 0.6, W * 0.5), 0.6, 1.0, sway, Hc, alpha_cut=cut, transl=0.4)
    tris = t.tris()
    (DES / f"{name}.tscn").write_text(f"""[gd_scene format=3]

[ext_resource type="ArrayMesh" path="{RESD}/mesh/{name}.obj" id="mesh"]
[ext_resource type="Material" path="{RESD}/materials/{name}.tres" id="mat"]

[node name="{name}" type="Node3D"]
metadata/summary = "{desc}. {W:g} m across, {Hc:g} m tall: {n} crossed alpha cards (GPT-image art, key_desert_art.py), {tris} tris, fades out by {vend + 8:g} m; no collider, no shadow"
metadata/radius = {round(W * 0.4, 2)}
metadata/scatter = true
metadata/tris = {tris}

[node name="Near" type="MeshInstance3D" parent="."]
cast_shadow = 0
mesh = ExtResource("mesh")
surface_material_override/0 = ExtResource("mat")
visibility_range_end = {vend}
visibility_range_end_margin = 8.0
visibility_range_fade_mode = 1
""")
    print(f"{name}: {tris} tris")


if __name__ == "__main__":
    for nm in (sys.argv[1:] or list(PALMS) + list(COVER)):
        (build_cover if nm in COVER else build_palm)(nm)
