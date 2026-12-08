"""Room furniture for the modules: pleated curtains, motel bed / dresser / wardrobe, a ceramic lamp base.

Written so the modules stop reading as CSG boxes at 2 m (2026-12-07 module polish). Everything is one OBJ per
prop in assets/shared/props/furniture/mesh/ and a wrapper scene in assets/shared/props/furniture/<name>.tscn
(StaticBody3D root + MeshInstance3D + BoxShape3D = the mesh bounds; curtains and the lamp base: Node3D, curtains
get a thin collider). Conventions as the other props: metric, origin at base centre, front faces -Z; wall pieces
(curtains, headboards) have their back on the wall plane z = +back. Materials are the module palettes
(world-triplanar), set as surface overrides, so a generated mesh needs no UV care.

Timber: gen_furniture.Mesh.cbox (chamfered boxes whose edges catch a highlight) and .rbox (rounded, sagging
cushions). Cloth: gen_cloth.drape (the numpy cloth sim) for the bedspread and runner; curtains are analytic
(sine pleats whose depth follows the fabric fullness, so gathered parts fold deeper), two skins and a hem.

Run:  python3 assets/shared/props/generators/gen_room_furniture.py [name ...]   (no names = all; ~40 s)
Then: ./wander check mod-road (or any place using them).
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import gen_cloth as gc  # noqa: E402
import gen_furniture as gf  # noqa: E402
from tscn import Scene  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
FURN = os.path.join(ROOT, "assets", "shared", "props", "furniture")
MESHDIR = os.path.join(FURN, "mesh")
RES = "res://assets/shared/props/furniture"
MOD = "res://assets/shared/modules/source/materials"

MATS = {
    "wood": f"{MOD}/road_wood_panel.tres",
    "wooddark": f"{MOD}/road_wood_dark.tres",
    "brass": f"{MOD}/road_brass.tres",
    "black": f"{MOD}/road_black.tres",
    "spread": f"{MOD}/road_bedspread.tres",
    "runner": f"{RES}/materials/motel_runner.tres",
    "pillow": f"{MOD}/home_bedding.tres",
    "vinyl": f"{RES}/materials/motel_headboard_vinyl.tres",
    "curtain_motel": f"{MOD}/road_curtain.tres",
    "curtain_mustard": f"{MOD}/home_curtain_mustard.tres",
    "curtain_blue": f"{MOD}/home_curtain_blue.tres",
    "rail_brass": f"{MOD}/road_brass.tres",
    "rail_dark": f"{MOD}/home_frame_dark.tres",
    "ceramic": f"{RES}/materials/lamp_ceramic_glaze.tres",
    "plate": f"{MOD}/road_enamel_cream.tres",
    "strap": f"{RES}/materials/motel_strap.tres",
    "case": f"{RES}/materials/suitcase_vinyl.tres",
    "case_trim": f"{MOD}/road_wood_dark.tres",
    "mirror": f"{MOD}/road_mirror.tres",
    "enamel": f"{MOD}/road_steel_white.tres",
    "chrome": f"{MOD}/road_chrome.tres",
    "glass_dark": f"{RES}/materials/porthole_glass.tres",
    "drum_lit": f"{MOD}/road_drum_lit.tres",
    "juke_red": f"{MOD}/road_vinyl_red.tres",
    "juke_tube": f"{RES}/materials/jukebox_tube.tres",
    "juke_card": f"{RES}/materials/jukebox_cards.tres",
}


# ================================================================ mesh helpers

class Out(gc.Mesh):
    """gen_cloth's indexed mesh, plus import of gen_furniture's chamfered-box triangles."""

    def take(self, f):
        for mat in f.order:
            tris = f.groups[mat]
            if not tris:
                continue
            P = np.array([v[0] for t in tris for v in t], float)
            N = np.array([v[1] for t in tris for v in t], float)
            UV = np.array([v[2] for t in tris for v in t], float)
            F = np.arange(len(P)).reshape(-1, 3)
            self.add(mat, P, UV, F, N)


def thick_sheet(m, mat, X, UV, F, nr, nc, t=0.008):
    """A simulated sheet with a back skin offset by t and an edge strip joining them (reads as cloth, not paper)."""
    Nv = gc.vertex_normals(X, F)
    X2 = X - Nv * t
    m.add(mat, X, UV, F, Nv)
    m.add(mat, X2, UV, F[:, [0, 2, 1]], -Nv)
    ring = list(range(nc)) + [i * nc + nc - 1 for i in range(1, nr)] + \
        [(nr - 1) * nc + j for j in range(nc - 2, -1, -1)] + [i * nc for i in range(nr - 2, 0, -1)]
    ring.append(ring[0])
    k = len(ring)
    Ps = np.concatenate([X[ring], X2[ring]])
    Fs = np.array([(a, a + 1, k + a + 1) for a in range(k - 1)] + [(a, k + a + 1, k + a) for a in range(k - 1)])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X[ring], axis=0), axis=1))])
    UVs = np.concatenate([np.stack([s, np.zeros(k)], 1), np.stack([s, np.full(k, t)], 1)])
    # orient the strip outward: compare with the direction away from the sheet centre
    c = X.mean(0)
    fn = np.cross(Ps[Fs[:, 1]] - Ps[Fs[:, 0]], Ps[Fs[:, 2]] - Ps[Fs[:, 0]])
    out = Ps[Fs].mean(1) - c
    flip = (fn * out).sum(1) < 0
    Fs[flip] = Fs[flip][:, [0, 2, 1]]
    m.add(mat, Ps, UVs, Fs)


def write_scene(name, root_name, m, summary, collider=True, extra=None, coll_pad=(0, 0, 0), coll_override=None):
    os.makedirs(MESHDIR, exist_ok=True)
    m.write_obj(os.path.join(MESHDIR, f"{name}.obj"), name)
    with open(os.path.join(MESHDIR, f"{name}.obj"), "r+") as fh:  # name the right generator in the header
        txt = fh.read().replace("gen_cloth.py", "gen_room_furniture.py", 1)
        fh.seek(0); fh.write(txt); fh.truncate()
    lo, hi = m.bounds()
    size = hi - lo
    s = Scene()
    msh = s.ext_res("ArrayMesh", f"{RES}/mesh/{name}.obj", "mesh")
    mats = {k: s.ext_res("Material", MATS[k], k) for k in m.order}
    props = {f"surface_material_override/{i}": mats[k] for i, k in enumerate(m.order)}
    dims = f"{size[0]:.2f}x{size[2]:.2f}x{size[1]:.2f} m"
    full = f"{summary}, {dims}, gen_room_furniture.py, {'box collider' if collider else 'no collider'}"
    s.node(root_name, "StaticBody3D" if collider else "Node3D", None, metadata__summary=f'"{full}"')
    s.node("Mesh", "MeshInstance3D", ".", mesh=msh, **props)
    if collider:
        if coll_override:
            c, sz = coll_override
        else:
            c = tuple(round(float(v), 4) for v in (lo + hi) / 2)
            sz = tuple(round(float(v) + p, 3) for v, p in zip(size, coll_pad))
        s.node("Collision", "CollisionShape3D", ".", position=c, shape=s.shape_box(sz))
    for fn in extra or []:
        fn(s)
    with open(os.path.join(FURN, f"{name}.tscn"), "w") as fh:
        fh.write(s.text())
    print(f"{name}: {m.tris()} tris, {dims} (w x d x h)")


def write_material(path_res, body):
    path = os.path.join(ROOT, path_res.replace("res://", ""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(body.strip() + "\n")


def fabric_material(res_path, color, scale=1.2, tex="Fabric034"):
    write_material(res_path, f"""
[gd_resource type="StandardMaterial3D" load_steps=4 format=3]

[ext_resource type="Texture2D" path="res://assets/library/textures/{tex}/{tex}_1K-JPG_Color.jpg" id="albedo"]
[ext_resource type="Texture2D" path="res://assets/library/textures/{tex}/{tex}_1K-JPG_NormalGL.jpg" id="normal"]
[ext_resource type="Texture2D" path="res://assets/library/textures/{tex}/{tex}_1K-JPG_Roughness.jpg" id="roughness"]

[resource]
albedo_color = Color({color[0]}, {color[1]}, {color[2]}, 1)
texture_filter = 5
uv1_triplanar = true
uv1_world_triplanar = true
uv1_triplanar_sharpness = 4.0
uv1_scale = Vector3({scale}, {scale}, {scale})
albedo_texture = ExtResource("albedo")
normal_enabled = true
normal_texture = ExtResource("normal")
roughness_texture = ExtResource("roughness")
roughness_texture_channel = 0
""")


def materials():
    write_material(MATS["juke_tube"], """
[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(1, 0.55, 0.2, 1)
emission_enabled = true
emission = Color(1, 0.5, 0.18, 1)
emission_energy_multiplier = 1.1
""")
    write_material(MATS["juke_card"], """
[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.9, 0.85, 0.7, 1)
emission_enabled = true
emission = Color(0.95, 0.85, 0.6, 1)
emission_energy_multiplier = 0.35
""")
    write_material(MATS["glass_dark"], """
[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.05, 0.06, 0.07, 1)
roughness = 0.06
metallic_specular = 1.0
""")
    write_material(MATS["strap"], """
[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.42, 0.3, 0.16, 1)
roughness = 0.75
""")
    write_material(MATS["case"], """
[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.45, 0.25, 0.14, 1)
roughness = 0.5
""")
    fabric_material(MATS["runner"], (0.62, 0.45, 0.16), 1.6)
    write_material(MATS["vinyl"], """
[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.36, 0.2, 0.13, 1)
roughness = 0.42
""")
    write_material(MATS["ceramic"], """
[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.55, 0.42, 0.24, 1)
roughness = 0.22
metallic_specular = 0.6
""")


# ================================================================ curtains

def curtain_panel(m, mat, x0, x1, top, height, z, fullness=2.2, pleat=0.12, seed=1, flare=0.08,
                  header=0.07, t=0.007, gather=None, hem=0.0):
    """One pleated panel hung from a rail between x0 and x1 (its top edge at y=top), hanging `height`, centred
    on depth z (front -Z). Pleat depth follows the fullness: a = (lambda/pi) sqrt(cloth/span - 1).
    gather = (y_tie, frac, side): tie-back at height y_tie gathering the span to frac toward side (-1 left,
    +1 right): the panel hourglasses and folds deepen there."""
    rng = np.random.default_rng(seed)
    span0 = x1 - x0
    cloth = span0 * fullness
    npl = max(2, int(round(span0 / pleat)))
    cols = npl * 10 + 1
    vs = np.concatenate([np.linspace(0, header, 4)[:-1], np.linspace(header, height, max(8, int(height / 0.045)))])
    rows = len(vs)
    amp_k = rng.uniform(0.75, 1.2, npl + 2)          # per-pleat depth variation
    ph_k = rng.normal(0, 0.25, npl + 2)
    sway = [(rng.uniform(1.5, 3.5), rng.uniform(0, 6.3), rng.uniform(0.004, 0.01)) for _ in range(3)]
    P = np.zeros((rows, cols, 3))
    s = np.linspace(0, 1, cols)
    for i, v in enumerate(vs):
        f = v / height
        span = span0 * (1 + flare * f * f)
        cx = (x0 + x1) / 2
        if gather:
            yt, frac, side = gather
            d = abs((top - v) - yt)
            g = frac + (1 - frac) * min(1.0, (d / 0.55) ** 1.3)
            if (top - v) < yt:   # below the tie it flares out again a little
                g = frac + (1 - frac) * min(0.55, (d / 0.6) ** 1.2)
            span = span0 * g
            edge = x0 if side < 0 else x1
            cx = edge - side * span / 2
        lam = span / npl
        full = max(cloth / span, 1.02)
        a = lam / math.pi * math.sqrt(full - 1)
        if v < header:
            a *= 0.45 + 0.55 * (v / header)      # pinch-pleated heading
        xs = cx - span / 2 + s * span
        th = s * npl * 2 * math.pi
        kidx = np.minimum((s * npl).astype(int), npl)
        ak = amp_k[kidx] * (0.8 + 0.4 * f)
        wave = np.sin(th + ph_k[kidx] * f) + 0.18 * np.sin(2 * th)
        zz = z + a * ak * wave
        for fr, phs, am in sway:
            zz += am * f * f * np.sin(fr * (xs - x0) * 6 + phs)
        yy = np.full(cols, top - v)
        if i == rows - 1:  # the hem's lower edge rises and falls with the folds
            yy += 0.012 * np.sin(th + 1.2)
        P[i, :, 0], P[i, :, 1], P[i, :, 2] = xs, yy, zz
    # UVs: arc length across, height down
    X = P.reshape(-1, 3)
    ua = np.concatenate([np.zeros((rows, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
    UV = np.stack([ua.ravel(), np.repeat(vs, cols)], 1)
    F = gc.grid_faces(rows, cols)
    # face toward -Z (room side): first row centre normal z should be negative
    Nv = gc.vertex_normals(X, F)
    if Nv[:, 2].mean() > 0:
        F = F[:, [0, 2, 1]]
    thick_sheet(m, mat, X, UV, F, rows, cols, t)
    # a weighted hem: a soft tube along the bottom edge, following it
    bot = P[-1, ::2]
    if hem:
        path = [tuple(p + np.array([0, 0.008, 0.004])) for p in bot]
        Pt, UVt, Ft = gc.sweep(path, [0.009] * len(path), sides=6)
        m.add(mat, Pt, UVt, Ft)


def rail(m, mat, x0, x1, y, z, wall_z, r=0.014, bracket=True):
    P, UV, F = gc.sweep([(x0, y, z), (x1, y, z)], [r, r], sides=10)
    m.add(mat, P, UV, F)
    for x, sgn in ((x0, -1), (x1, 1)):  # turned finials
        prof = [(r * 1.1, 0), (r * 1.9, 0.012), (r * 2.2, 0.03), (r * 1.4, 0.05), (0.0, 0.055)]
        Pl, UVl, Fl = gc.lathe(prof, 10)
        Pl = np.stack([x + sgn * Pl[:, 1], y + Pl[:, 0], z + Pl[:, 2]], 1)
        # lathe axis was +Y; rotate so it points along +-X
        m.add(mat, Pl, UVl, Fl[:, [0, 2, 1]] if sgn > 0 else Fl)
    if bracket:
        for x in (x0 + 0.08, x1 - 0.08):
            P, UV, F = gc.sweep([(x, y, wall_z), (x, y, z)], [0.007, 0.007], sides=6)
            m.add(mat, P, UV, F)
            P, UV, F = gc.rounded_box_mesh((x, y, wall_z - 0.004), (0.04, 0.07, 0.008), 0.003, seg=1)
            m.add(mat, P, UV, F)


def curtains(name, root, mat, rail_mat, rail_w, top, height, panels, z=-0.09, rail_y=None, note="", seed=3,
             fullness=2.2, pleat=0.12, gather=None):
    """panels: list of (x0, x1). Origin: wall plane (z = 0) at the rail's centre x, floor y = 0; front -Z."""
    m = Out()
    for k, (a, b) in enumerate(panels):
        g = None
        if gather:
            g = (gather[0], gather[1], -1 if (a + b) / 2 < 0 else 1)
        curtain_panel(m, mat, a, b, top, height, z, fullness=fullness, pleat=pleat, seed=seed + 7 * k, gather=g)
    ry = rail_y if rail_y is not None else top + 0.025
    rail(m, rail_mat, -rail_w / 2, rail_w / 2, ry, z, 0.0)
    lo, hi = m.bounds()
    c = (0.0, round(float(lo[1] + hi[1]) / 2, 3), round(float(lo[2]) / 2, 3))
    sz = (round(float(hi[0] - lo[0]), 3), round(float(hi[1] - lo[1]), 3), round(float(-lo[2]), 3))
    write_scene(name, root, m, note, collider=True, coll_override=(c, sz))


def curtains_all():
    # motel: heavy rust drapes drawn across a 1.0 m window on a 1.6 m rail, a hand's-width gap off centre,
    # stopping just above a wall heater (bottom at 0.60 when the rail is at 2.2)
    curtains("curtains_motel_drawn", "CurtainsMotelDrawn", "curtain_motel", "rail_brass", 1.66, 2.18, 1.58,
             [(-0.8, -0.04), (0.07, 0.8)], z=-0.085, fullness=2.0, pleat=0.13, seed=3,
             note="Motel drapes drawn on a brass rail (1.6 m), heavy rust fabric with deep pleats and a weighted hem, "
                  "a 0.11 m gap just right of centre; origin = wall plane under the rail centre, rail at 2.2 m, hem at 0.6 m")
    # home living room: mustard pair stacked back each side of a 1.5 m window, 2.3 m rail, sill-plus length
    curtains("curtains_home_living", "CurtainsHomeLiving", "curtain_mustard", "rail_dark", 2.3, 2.18, 1.5,
             [(-1.13, -0.74), (0.74, 1.13)], z=-0.11, fullness=2.6, pleat=0.1, seed=11,
             note="Pair of mustard curtains drawn back each side of a 1.5 m window, dark wood rail 2.3 m; origin = wall "
                  "plane under the rail centre, rail at 2.2 m, hem at 0.68 m")
    # home bedroom: blue floor-length pair each side of a 1.2 m window on a 1.9 m rail, tied back
    curtains("curtains_home_bedroom", "CurtainsHomeBedroom", "curtain_blue", "rail_dark", 1.9, 2.13, 2.0,
             [(-0.93, -0.58), (0.58, 0.93)], z=-0.11, fullness=2.6, pleat=0.1, seed=19, gather=(1.05, 0.55),
             note="Pair of blue floor-length curtains tied back each side of a 1.2 m window, dark wood rail 1.9 m; "
                  "origin = wall plane under the rail centre, rail at 2.15 m")


# ================================================================ motel bed

def bed_motel():
    """Queen motel bed: divan base on a recessed plinth, wall-hung vinyl channel headboard, mattress under a
    simulated quilted bedspread hanging to 0.2 m, a mustard runner across the foot, two soft pillows.
    Prop frame: head at +Z (wall plane at z = +1.035), foot toward -Z."""
    W, L = 1.52, 2.0
    zw = 1.035                      # wall plane (headboard back)
    zh = zw - 0.07                  # mattress head end
    zc = zh - L / 2                 # mattress centre z
    m = Out()
    f = gf.Mesh()
    # plinth and divan base
    f.cbox("wooddark", (0, 0.04, zc), (W - 0.14, 0.08, L - 0.14), ch=0.004)
    f.cbox("wooddark", (0, 0.08 + 0.13, zc), (W, 0.26, L), ch=0.012)
    # headboard: dark frame with three padded vinyl channels
    hb_w, hb_h, hb_y = W + 0.16, 0.78, 0.86
    f.cbox("wooddark", (0, hb_y, zw - 0.022), (hb_w, hb_h, 0.044), ch=0.008)
    f.cbox("wooddark", (0, hb_y + hb_h / 2 + 0.015, zw - 0.03), (hb_w + 0.03, 0.03, 0.06), ch=0.006)
    n = 3
    pw = (hb_w - 0.1) / n
    for i in range(n):
        x = -hb_w / 2 + 0.05 + pw * (i + 0.5)
        f.rbox("vinyl", (x, hb_y + 0.01, zw - 0.058), (pw - 0.035, hb_h - 0.13, 0.05), 0.022, seg=3, sag=-0.006)
    m.take(f)
    # mattress (mostly hidden) and pillows
    top = 0.34 + 0.25
    P, UV, F = gc.rounded_box_mesh((0, 0.34 + 0.125, zc), (W - 0.03, 0.25, L - 0.02), 0.06, seg=2)
    m.add("pillow", P, UV, F)
    # bedspread: drop a 2.2 x 2.38 m sheet over divan + mattress; it hangs to ~0.2 m at sides and foot
    prox = gc.union([gc.rbox((0, 0.21, zc), (W, 0.26, L), 0.012),
                     gc.rbox((0, 0.34 + 0.125, zc), (W - 0.03, 0.25, L - 0.02), 0.06)])
    sw, sd = W + 2 * 0.37, L + 0.37
    X, UVs, Fs, nr, nc = gc.drape(prox, sw, sd, spacing=0.04, start=(0, top + 0.06, zh - sd / 2 + 0.02), sag=0.06,
                                  bend=0.06, thick=0.012, seed=21, steps=650, ruck=0.012, press=0.0, body_mu=0.8,
                                  smooth=2, pins=lambda u, v: v > sd / 2 - 0.03 and abs(u) < W / 2 - 0.05)
    X[:, 2] = np.minimum(X[:, 2], zw - 0.075)   # nothing through the headboard
    thick_sheet(m, "spread", X, UVs, Fs, nr, nc, 0.01)
    # runner across the foot, dropped onto the same shapes grown by the spread's thickness
    prox2 = gc.union([gc.rbox((0, 0.21, zc), (W + 0.05, 0.27, L + 0.05), 0.03),
                      gc.rbox((0, 0.34 + 0.125, zc), (W + 0.02, 0.28, L + 0.03), 0.075)])
    X2, UV2, F2, nr2, nc2 = gc.drape(prox2, W + 2 * 0.3, 0.5, spacing=0.035, start=(0, top + 0.08, zc - L / 2 + 0.42),
                                      sag=0.04, bend=0.06, thick=0.008, seed=22, steps=500, ruck=0.01, press=0.0,
                                      body_mu=0.85, smooth=2)
    thick_sheet(m, "runner", X2, UV2, F2, nr2, nc2, 0.008)
    # two soft pillows resting on the spread, leaning a little on the headboard
    for k, x in enumerate((-0.36, 0.36)):
        p = gf.Mesh()
        p.rbox("pillow", (0, 0, 0), (0.64, 0.15, 0.42), 0.065, seg=4, sag=-0.025)
        pm = Out(); pm.take(p)
        Pp, UVp, Fp, Np = pm.parts["pillow"][0][0], pm.parts["pillow"][0][1], pm.parts["pillow"][0][3], pm.parts["pillow"][0][2]
        # squash the ends (a stuffed pillow is thinner at the edges) and tilt toward the headboard
        ex = np.clip(np.abs(Pp[:, 0]) / 0.32, 0, 1)
        Pp[:, 1] *= 1 - 0.45 * ex ** 2
        a = math.radians(-14 + 3 * k)
        y = Pp[:, 1] * math.cos(a) - Pp[:, 2] * math.sin(a)
        z = Pp[:, 1] * math.sin(a) + Pp[:, 2] * math.cos(a)
        yaw = math.radians((-3, 4)[k])
        xr = Pp[:, 0] * math.cos(yaw) + z * math.sin(yaw)
        zr = -Pp[:, 0] * math.sin(yaw) + z * math.cos(yaw)
        Pp = np.stack([xr + x, y + top + 0.085, zr + zh - 0.27], 1)
        m.add("pillow", Pp, UVp, Fp)
    write_scene("bed_motel", "BedMotel", m,
                "Motel queen bed: divan on a plinth, wall-hung padded vinyl headboard (back on the wall plane z=+1.035), "
                "simulated teal bedspread hanging to 0.2 m, mustard runner, two soft pillows; foot toward -Z",
                coll_override=((0, 0.31, zc), (W + 0.06, 0.62, L + 0.04)))


# ================================================================ motel dresser and wardrobe

def _pull(f, x, y, z, w=0.11, vertical=False):
    """Brass bar pull with two standoffs, its front at z (front faces -Z)."""
    if vertical:
        f.cbox("brass", (x, y, z + 0.006), (0.011, w, 0.011), ch=0.003)
        for dy in (-w / 2 + 0.012, w / 2 - 0.012):
            f.cbox("brass", (x, y + dy, z + 0.018), (0.008, 0.008, 0.022), ch=0.002)
    else:
        f.cbox("brass", (x, y, z + 0.006), (w, 0.011, 0.011), ch=0.003)
        for dx in (-w / 2 + 0.012, w / 2 - 0.012):
            f.cbox("brass", (x + dx, y, z + 0.018), (0.008, 0.008, 0.022), ch=0.002)


def dresser_motel():
    """Long low motel dresser: six drawers in two columns, proud fronts with shadow gaps, brass bar pulls,
    a chamfered top overhanging 1.5 cm, a recessed plinth. 1.36 x 0.5, top at 0.84 (a TV stands on it)."""
    W, D, H = 1.36, 0.5, 0.84
    f = gf.Mesh()
    pl = 0.07
    f.cbox("wooddark", (0, pl / 2, 0.02), (W - 0.06, pl, D - 0.06), ch=0.003)
    body_h = H - pl - 0.032
    f.cbox("wood", (0, pl + body_h / 2, 0), (W, body_h, D), ch=0.004)
    f.cbox("wooddark", (0, H - 0.016, -0.006), (W + 0.03, 0.032, D + 0.022), ch=0.008)
    # drawer fronts: 2 x 3, 4 mm gaps, 18 mm thick, proud of the carcass face by 6 mm
    zf = -D / 2 - 0.006
    gap, side = 0.004, 0.022
    cw = (W - 2 * side - gap) / 2
    y0, y1 = pl + 0.018, H - 0.032 - 0.018
    hs = [0.36, 0.33, 0.31]  # bottom drawer deepest
    tot = sum(hs)
    hs = [h / tot * (y1 - y0 - 2 * gap) for h in hs]
    y = y0
    for h in hs:
        for c in (-1, 1):
            x = c * (gap / 2 + cw / 2)
            f.cbox("wood", (x, y + h / 2, zf + 0.009), (cw, h, 0.018), ch=0.004)
            _pull(f, x, y + h * 0.55, zf - 0.006)
        y += h + gap
    m = Out(); m.take(f)
    write_scene("dresser_motel", "DresserMotel", m,
                "Motel dresser: six drawers with proud fronts and shadow gaps, brass bar pulls, chamfered dark top, "
                "recessed plinth; front -Z, top at 0.84 m")


def wardrobe_motel():
    """Motel wardrobe: two frame-and-panel doors (stiles, rails, chamfered raised panels), vertical brass pulls,
    stepped cornice, recessed plinth. 1.0 x 0.56 x 1.9."""
    W, D, H = 1.0, 0.56, 1.9
    f = gf.Mesh()
    pl = 0.08
    f.cbox("wooddark", (0, pl / 2, 0.02), (W - 0.05, pl, D - 0.05), ch=0.003)
    body_h = H - pl - 0.07
    f.cbox("wood", (0, pl + body_h / 2, 0), (W, body_h, D), ch=0.004)
    f.cbox("wooddark", (0, H - 0.05, -0.004), (W + 0.025, 0.03, D + 0.012), ch=0.004)
    f.cbox("wooddark", (0, H - 0.018, -0.008), (W + 0.05, 0.036, D + 0.026), ch=0.008)
    zf = -D / 2 - 0.003
    gap = 0.004
    dw = (W - 0.03 - gap) / 2
    dh = body_h - 0.03
    yb = pl + 0.015
    st = 0.075   # stile / rail width
    for c in (-1, 1):
        xc = c * (gap / 2 + dw / 2)
        zd = zf - 0.011
        # stiles and rails (proud frame)
        f.cbox("wood", (xc - dw / 2 + st / 2, yb + dh / 2, zd), (st, dh, 0.022), ch=0.004, grain=1)
        f.cbox("wood", (xc + dw / 2 - st / 2, yb + dh / 2, zd), (st, dh, 0.022), ch=0.004, grain=1)
        mid = yb + dh * 0.36
        for yy, hh in ((yb + st / 2, st), (yb + dh - st / 2, st), (mid, st * 0.8)):
            f.cbox("wood", (xc, yy, zd + 0.0015), (dw - 2 * st + 0.002, hh, 0.019), ch=0.004, grain=0)
        # raised panels set 5 mm behind the frame face, big chamfer = fielded panel
        pw = dw - 2 * st
        lo_h = mid - st * 0.4 - (yb + st)
        hi_h = (yb + dh - st) - (mid + st * 0.4)
        f.cbox("wood", (xc, yb + st + lo_h / 2, zd + 0.006), (pw - 0.006, lo_h - 0.006, 0.014), ch=0.012)
        f.cbox("wood", (xc, mid + st * 0.4 + hi_h / 2, zd + 0.006), (pw - 0.006, hi_h - 0.006, 0.014), ch=0.012)
        _pull(f, xc - c * (dw / 2 - 0.035), 1.02, zd - 0.011, w=0.16, vertical=True)
    m = Out(); m.take(f)
    write_scene("wardrobe_motel", "WardrobeMotel", m,
                "Motel wardrobe: two frame-and-panel doors with fielded panels, vertical brass pulls, stepped cornice, "
                "recessed plinth; front -Z")


def lamp_base_jar():
    """Ceramic ginger-jar lamp base with a brass collar and neck (no shade: pair it with a Fixture lamp whose
    shade centre sits 0.30 m above this origin). 0.17 wide, 0.18 tall."""
    m = Out()
    prof = [(0.0, 0.0), (0.05, 0.0), (0.06, 0.012), (0.08, 0.05), (0.086, 0.085), (0.078, 0.12), (0.05, 0.15),
            (0.032, 0.158), (0.0, 0.16)]
    P, UV, F = gc.lathe(prof, 20)
    m.add("ceramic", P, UV, F)
    P, UV, F = gc.lathe([(0.03, 0.155), (0.034, 0.165), (0.02, 0.175), (0.009, 0.18), (0.0, 0.18)], 14)
    m.add("brass", P, UV, F)
    P, UV, F = gc.lathe([(0.0, 0.0), (0.06, 0.0), (0.062, 0.006), (0.055, 0.01), (0.0, 0.01)], 20)
    m.add("wooddark", P, UV, F)
    write_scene("lamp_base_jar", "LampBaseJar", m,
                "Ceramic ginger-jar lamp base (amber glaze) on a dark wood foot, brass collar and neck; put a Fixture "
                "lamp's centre 0.30 m above its origin", collider=False)


# ================================================================ small wall details (no collider; back on the wall plane z=0, front -Z)

def wall_bits():
    """Switch plate (rocker), duplex outlet, round dial thermostat: the small things that stop a wall reading bare."""
    # switch plate 7 x 11.5 cm with a rocker; hang its origin at y 1.2 (it is centred on the origin)
    f = gf.Mesh()
    f.cbox("plate", (0, 0, -0.004), (0.07, 0.115, 0.008), ch=0.0025)
    f.cbox("plate", (0, 0.004, -0.011), (0.022, 0.04, 0.008), ch=0.002)
    for y in (-0.045, 0.045):
        f.cbox("black", (0, y, -0.0085), (0.004, 0.004, 0.002), ch=0.0)
    m = Out(); m.take(f)
    write_scene("wall_switch", "WallSwitch", m, "Light switch: cream plate with a rocker, origin = plate centre on the wall "
                "plane (hang at y 1.2)", collider=False)
    # duplex outlet: plate with two receptacles (each a rounded face with two slots and a ground hole)
    f = gf.Mesh()
    f.cbox("plate", (0, 0, -0.004), (0.07, 0.115, 0.008), ch=0.0025)
    for y in (-0.024, 0.024):
        f.rbox("plate", (0, y, -0.0095), (0.034, 0.036, 0.006), 0.006, seg=2)
        for x in (-0.0065, 0.0065):
            f.cbox("black", (x, y + 0.004, -0.0124), (0.0022, 0.009, 0.001), ch=0.0)
        f.cbox("black", (0, y - 0.009, -0.0124), (0.004, 0.004, 0.001), ch=0.0)
    f.cbox("black", (0, 0, -0.0085), (0.004, 0.004, 0.002), ch=0.0)
    m = Out(); m.take(f)
    write_scene("wall_outlet", "WallOutlet", m, "Duplex power outlet on a cream plate, origin = plate centre on the wall "
                "plane (hang at y 0.3)", collider=False)
    # round thermostat: cream disc with a brass ring dial and a small black window
    m = Out()
    P, UV, F = gc.lathe([(0.0, 0.0), (0.04, 0.0), (0.041, 0.012), (0.036, 0.024), (0.0, 0.026)], 24)
    m.add("plate", np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1), UV, F)
    P, UV, F = gc.lathe([(0.03, 0.022), (0.034, 0.027), (0.03, 0.032), (0.0, 0.033)], 24)
    m.add("brass", np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1), UV, F)
    f = gf.Mesh()
    f.cbox("black", (0, 0.012, -0.0335), (0.022, 0.008, 0.002), ch=0.0)
    m.take(f)
    write_scene("wall_thermostat", "WallThermostat", m, "Round dial thermostat (cream, brass dial), origin = centre on "
                "the wall plane (hang at y 1.5)", collider=False)


def suitcase_stand():
    """Motel luggage rack (chamfered legs, two rails, three webbing straps) with a vintage hard suitcase on it:
    rounded shell, a raised band at the lid seam, corner caps, two clasps and a leather handle. Front -Z."""
    f = gf.Mesh()
    W, D, H = 0.66, 0.44, 0.44
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.cbox("wooddark", (sx * (W / 2 - 0.02), H / 2, sz * (D / 2 - 0.02)), (0.032, H, 0.032), ch=0.004)
        f.cbox("wooddark", (sx * (W / 2 - 0.02), H - 0.02, 0), (0.036, 0.04, D), ch=0.004)
        f.cbox("wooddark", (sx * (W / 2 - 0.02), 0.09, 0), (0.024, 0.024, D - 0.04), ch=0.003)
    for z in (-0.13, 0.0, 0.13):
        f.cbox("strap", (0, H - 0.006, z), (W - 0.03, 0.006, 0.05), ch=0.001)
        for sx in (-1, 1):
            f.cbox("strap", (sx * (W / 2 - 0.045), H - 0.03, z), (0.006, 0.05, 0.05), ch=0.001)
    # suitcase: 0.7 x 0.44, 0.19 tall, lying on the straps, front (handle) toward -Z
    sw, sd, sh = 0.7, 0.44, 0.19
    y0 = H
    f.rbox("case", (0, y0 + sh / 2, 0), (sw, sh, sd), 0.03, seg=2)
    f.cbox("case_trim", (0, y0 + sh * 0.62, 0), (sw + 0.006, 0.014, sd + 0.006), ch=0.004)
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.rbox("brass", (sx * (sw / 2 - 0.015), y0 + sh - 0.02, sz * (sd / 2 - 0.015)), (0.04, 0.045, 0.04), 0.012, seg=1)
            f.rbox("brass", (sx * (sw / 2 - 0.015), y0 + 0.02, sz * (sd / 2 - 0.015)), (0.04, 0.045, 0.04), 0.012, seg=1)
        f.cbox("brass", (sx * 0.17, y0 + sh * 0.62, -sd / 2 - 0.006), (0.045, 0.035, 0.01), ch=0.003)
    # handle: two lugs and a padded grip
    for sx in (-1, 1):
        f.cbox("brass", (sx * 0.06, y0 + sh * 0.62, -sd / 2 - 0.008), (0.018, 0.018, 0.014), ch=0.003)
    f.rbox("strap", (0, y0 + sh * 0.62, -sd / 2 - 0.022), (0.13, 0.024, 0.022), 0.01, seg=2)
    m = Out(); m.take(f)
    write_scene("suitcase_stand", "SuitcaseStand", m,
                "Motel luggage rack with webbing straps and a vintage hard suitcase on it (brass clasps and corners, "
                "leather handle facing -Z)")


def mirror_motel():
    """Wall mirror, 0.98 x 0.78 overall: a dark wood moulded frame (chamfered rails with an inner step) around
    a glass quad. Origin on the wall plane at the centre, front -Z."""
    f = gf.Mesh()
    W, H, b = 0.98, 0.78, 0.06
    for y in (-H / 2 + b / 2, H / 2 - b / 2):
        f.cbox("wooddark", (0, y, -0.016), (W, b, 0.032), ch=0.008, grain=0)
        f.cbox("wooddark", (0, y - math.copysign(b / 2 + 0.006, y), -0.01), (W - 2 * b + 0.012, 0.014, 0.02), ch=0.003, grain=0)
    for x in (-W / 2 + b / 2, W / 2 - b / 2):
        f.cbox("wooddark", (x, 0, -0.0155), (b, H - 2 * b + 0.002, 0.031), ch=0.008, grain=1)
        f.cbox("wooddark", (x - math.copysign(b / 2 + 0.006, x), 0, -0.01), (0.014, H - 2 * b - 0.016, 0.02), ch=0.003, grain=1)
    m = Out(); m.take(f)
    gw, gh = W - 2 * b, H - 2 * b
    P = np.array([(-gw / 2, -gh / 2, -0.006), (gw / 2, -gh / 2, -0.006), (gw / 2, gh / 2, -0.006), (-gw / 2, gh / 2, -0.006)])
    m.add("mirror", P, np.array([(0, 0), (1, 0), (1, 1), (0, 1)]), np.array([(0, 2, 1), (0, 3, 2)]))
    write_scene("mirror_motel", "MirrorMotel", m, "Wall mirror in a moulded dark wood frame, origin = centre on the wall plane, front -Z",
                collider=False)


def _porthole(m, cx, cy, zf, r_out, r_glass, glass_mat):
    """Front-loader door on the plane z = zf (front -Z): a chrome torus-ish bezel, a domed glass, a dark drum
    behind it, a hinge block and a handle lip."""
    def lathe_z(prof, sides, mat):
        P, UV, F = gc.lathe(prof, sides)
        # lathe axis +Y -> axis -Z (toward the viewer): (x, y, z) -> (x, z, -y), a proper rotation
        m.add(mat, np.stack([P[:, 0] + cx, P[:, 2] + cy, zf - P[:, 1]], 1), UV, F)
    lathe_z([(r_glass, 0.0), (r_out - 0.01, 0.004), (r_out, 0.018), (r_out - 0.012, 0.036), (r_glass + 0.004, 0.03),
             (r_glass, 0.024)], 32, "chrome")
    lathe_z([(r_glass, 0.024), (r_glass * 0.8, 0.034), (r_glass * 0.45, 0.04), (0.0, 0.042)], 32, glass_mat)
    lathe_z([(r_glass * 0.95, -0.002), (r_glass * 0.9, -0.05), (0.0, -0.05)], 24, "black")
    f = gf.Mesh()
    f.cbox("chrome", (cx - r_out - 0.01, cy, zf - 0.012), (0.03, 0.12, 0.024), ch=0.005)
    f.cbox("black", (cx + r_out - 0.004, cy, zf - 0.03), (0.022, 0.09, 0.02), ch=0.006)
    m.take(f)


def washer_front_load():
    """Coin-op front-loading washer: 0.75 x 0.70 x 0.92 enamel cabinet with rounded vertical edges, black lid,
    a raised rear console (coin slide, dial, label strip), a porthole door, a recessed kick plinth. Front -Z.
    Writes washer_front_load (dark glass) and washer_front_load_running (lit drum)."""
    for name, glass in (("washer_front_load", "glass_dark"), ("washer_front_load_running", "drum_lit")):
        W, D, H = 0.75, 0.70, 0.92
        m = Out()
        f = gf.Mesh()
        f.cbox("black", (0, 0.035, 0.02), (W - 0.05, 0.07, D - 0.06), ch=0.004)
        f.cbox("enamel", (0, 0.07 + (H - 0.1) / 2, 0), (W, H - 0.1, D), ch=0.022)
        f.cbox("black", (0, H - 0.015, -0.005), (W + 0.01, 0.03, D + 0.01), ch=0.008)
        # rear console
        f.cbox("enamel", (0, H + 0.075, D / 2 - 0.07), (W, 0.15, 0.12), ch=0.012)
        f.cbox("black", (0, H + 0.08, D / 2 - 0.131), (W - 0.12, 0.08, 0.004), ch=0.0)
        f.cbox("chrome", (0.2, H + 0.08, D / 2 - 0.145), (0.16, 0.05, 0.03), ch=0.006)
        for i in range(4):
            f.cbox("black", (0.15 + i * 0.033, H + 0.08, D / 2 - 0.162), (0.02, 0.008, 0.004), ch=0.0)
        f.cbox("chrome", (-0.22, H + 0.08, D / 2 - 0.14), (0.05, 0.05, 0.02), ch=0.008)
        # detergent drawer line on the front top
        f.cbox("black", (-0.2, H - 0.085, -D / 2 - 0.001), (0.22, 0.004, 0.003), ch=0.0)
        f.cbox("black", (-0.2, H - 0.045, -D / 2 - 0.001), (0.22, 0.004, 0.003), ch=0.0)
        m.take(f)
        _porthole(m, 0, 0.45, -D / 2, 0.25, 0.19, glass)
        write_scene(name, "WasherFrontLoad", m,
                    "Coin-op front-loading washer: enamel cabinet, black lid, rear console with coin slide, chrome-bezel "
                    "porthole (" + ("lit, running" if glass == "drum_lit" else "dark") + "), kick plinth; front -Z",
                    coll_override=((0, 0.53, 0), (W, 1.06, D)))


def dryer_coin():
    """Coin-op tumble dryer, stackable: 0.75 x 0.70 x 0.92 enamel cabinet, a black control band at the top
    (coin slot, timer window), a large porthole door, a lint-screen slot. Front -Z."""
    W, D, H = 0.75, 0.70, 0.92
    m = Out()
    f = gf.Mesh()
    f.cbox("enamel", (0, H / 2, 0), (W, H - 0.004, D), ch=0.018)
    f.cbox("black", (0, H - 0.08, -D / 2 - 0.004), (W - 0.06, 0.1, 0.012), ch=0.004)
    f.cbox("chrome", (0.22, H - 0.08, -D / 2 - 0.014), (0.12, 0.045, 0.012), ch=0.004)
    f.cbox("glass_dark", (-0.15, H - 0.08, -D / 2 - 0.012), (0.14, 0.04, 0.006), ch=0.002)
    f.cbox("black", (0, 0.06, -D / 2 - 0.002), (0.3, 0.012, 0.006), ch=0.0)
    f.cbox("black", (0, 0.006, 0), (W - 0.02, 0.012, D - 0.02), ch=0.0)
    m.take(f)
    _porthole(m, 0, 0.41, -D / 2, 0.255, 0.2, "glass_dark")
    write_scene("dryer_coin", "DryerCoin", m,
                "Coin-op tumble dryer, stackable (put the upper one at y 0.92): enamel cabinet, black control band with "
                "coin slot and timer window, chrome-bezel porthole; front -Z", coll_override=((0, H / 2, 0), (W, H, D)))


def jukebox():
    """1950s-style jukebox: red cabinet with chrome pilasters, an arched top edged by a glowing amber tube, a dark
    glass dome window over a lit row of selection cards, a chrome-barred speaker grille, a plinth. 0.8 x 0.5 x
    1.45, front -Z. No light of its own (glow is emissive)."""
    W, D = 0.8, 0.5
    hb = 0.95                       # top of the box part; the arch (radius W/2) sits on it
    m = Out()
    f = gf.Mesh()
    f.cbox("black", (0, 0.04, 0.01), (W - 0.04, 0.08, D - 0.04), ch=0.004)
    f.cbox("juke_red", (0, 0.08 + (hb - 0.08) / 2, 0), (W, hb - 0.08, D), ch=0.015)
    for sx in (-1, 1):
        f.cbox("chrome", (sx * (W / 2 - 0.03), 0.08 + (hb - 0.08) / 2, -D / 2 - 0.008), (0.05, hb - 0.1, 0.02), ch=0.006)
    # speaker grille with chrome bars
    f.cbox("black", (0, 0.42, -D / 2 - 0.004), (W - 0.2, 0.42, 0.01), ch=0.003)
    for i in range(7):
        f.cbox("chrome", (0, 0.24 + i * 0.06, -D / 2 - 0.012), (W - 0.22, 0.012, 0.012), ch=0.003)
    # selection strip: lit cards behind dark glass, chrome frame
    f.cbox("chrome", (0, 0.78, -D / 2 - 0.006), (W - 0.16, 0.16, 0.014), ch=0.004)
    f.cbox("juke_card", (0, 0.78, -D / 2 - 0.014), (W - 0.2, 0.12, 0.004), ch=0.0)
    for i in range(10):
        f.cbox("black", (-0.27 + i * 0.06, 0.78, -D / 2 - 0.0165), (0.004, 0.12, 0.002), ch=0.0)
    f.cbox("chrome", (0, hb - 0.02, -D / 2 - 0.006), (W, 0.03, 0.02), ch=0.005)
    m.take(f)
    # arched top: a half-cylinder shell (axis along Z), its front face a half disc
    r, n = W / 2, 24
    ang = np.linspace(0, math.pi, n + 1)
    front, back = -D / 2, D / 2
    rows = [[(r * math.cos(a), hb + r * math.sin(a), z) for a in ang] for z in (front, back)]
    m.add("juke_red", np.array(rows).reshape(-1, 3), np.zeros(((n + 1) * 2, 2)), gc.grid_faces(2, n + 1)[:, [0, 2, 1]])
    for z, flip in ((front, False), (back, True)):
        P = np.array([(0, hb, z)] + [(r * math.cos(a), hb + r * math.sin(a), z) for a in ang])
        F = np.array([(0, k + 2, k + 1) for k in range(n)])
        m.add("juke_red", P, P[:, :2], F[:, [0, 2, 1]] if flip else F)
    # dark glass dome window inside the arch front, and the glowing tube around the arch
    gw = np.linspace(0.12, math.pi - 0.12, 20)
    P = np.array([(0, hb + 0.02, front - 0.004)] + [(0.3 * math.cos(a), hb + 0.02 + 0.3 * math.sin(a), front - 0.004) for a in gw])
    m.add("glass_dark", P, P[:, :2], np.array([(0, k + 2, k + 1) for k in range(len(gw) - 1)]))
    path = [(0.36 * math.cos(a), hb + 0.36 * math.sin(a), front - 0.018) for a in np.linspace(0, math.pi, 28)]
    Pt, UVt, Ft = gc.sweep(path, [0.022] * len(path), sides=8)
    m.add("juke_tube", Pt, UVt, Ft)
    for sx in (-1, 1):  # the tube runs down the sides too
        Pt, UVt, Ft = gc.sweep([(sx * 0.36, hb, front - 0.018), (sx * 0.36, 0.2, front - 0.018)], [0.022, 0.022], sides=8)
        m.add("juke_tube", Pt, UVt, Ft)
    write_scene("jukebox", "Jukebox", m,
                "1950s jukebox: red cabinet, chrome pilasters and grille bars, arched top edged by a glowing amber tube, "
                "dark glass dome over lit selection cards (emissive only, no light); front -Z",
                coll_override=((0, 0.68, 0), (W, 1.36, D)))


PROPS = {f.__name__: f for f in (jukebox, washer_front_load, dryer_coin, suitcase_stand, mirror_motel, curtains_all, bed_motel, dresser_motel, wardrobe_motel, lamp_base_jar, wall_bits)}

if __name__ == "__main__":
    materials()
    for n in (sys.argv[1:] or PROPS):
        PROPS[n]()
