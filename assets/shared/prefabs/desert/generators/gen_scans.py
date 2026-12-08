"""Desert kit prefabs from Poly Haven scans (CC0): sandstone boulders, quiver trees, dead wood, dry shrubs and
succulents. Each prefab instances one glTF (the decimated copy in ../mesh/ from decimate_models.py, or the
library original when it is already light), shows one variant of a set, stands it with its footprint centre
on the origin and its base at y = 0, sets a visibility end, and adds a collider where the player should not
walk through: a convex hull (support points of the mesh in 42 directions), an upright cylinder or a box.

Run: python3 -I gen_scans.py [names]. Edit SCANS and re-run; never edit the outputs.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DES = HERE.parent
ROOT = DES.parents[3]
RESD = "res://assets/shared/prefabs/desert"

SANDSTONE_TINT = "Color(1.0, 0.9, 0.82, 1)"   # the Namaqualand granite scans pulled toward the canyon's red-orange sandstone

# name: dict(gltf (res path), node (visible variant; others hidden), scale, collider (convex|cyl|box|None),
#            vis (visibility end m), shadow (cast), tint (boulder material override from the scan's own maps), summary)
SCANS = {
    "boulder_sandstone_a": dict(sink=0.12, gltf=f"{RESD}/mesh/boulder_04_lo.gltf", node="boulder_04", scale=1.0, collider="convex", vis=320,
                                tint="namaqualand_boulder_04", summary="Large rounded sandstone boulder, weathered buff-orange (Poly Haven namaqualand_boulder_04, tinted)"),
    "boulder_sandstone_b": dict(sink=0.12, gltf=f"{RESD}/mesh/boulder_03_lo.gltf", node="boulder_03_LOD0", scale=1.0, collider="convex", vis=320,
                                tint="namaqualand_boulder_03", summary="Large blocky sandstone boulder, split faces (Poly Haven namaqualand_boulder_03, tinted)"),
    "boulder_sandstone_c": dict(sink=0.06, gltf=f"{RESD}/mesh/boulder_05_lo.gltf", node="namaqualand_boulder_05", scale=1.0, collider="convex", vis=160,
                                tint="namaqualand_boulder_05", summary="Low flat sandstone slab, knee height (Poly Haven namaqualand_boulder_05, tinted)"),
    "boulder_sandstone_d": dict(sink=0.06, gltf=f"{RESD}/mesh/boulder_06_lo.gltf", node="namaqualand_boulder_06", scale=1.0, collider="convex", vis=140,
                                tint="namaqualand_boulder_06", summary="Small sandstone rock (Poly Haven namaqualand_boulder_06, tinted)"),
    "tree_quiver_a": dict(gltf=f"{RESD}/mesh/quiver_01_lo.gltf", node="quiver_tree_01", scale=1.9, collider="cyl", vis=260,
                          summary="Quiver tree (aloe dichotoma): pale smooth trunk forking into a few branches, each topped by a rosette of grey-green succulent leaves (Poly Haven quiver_tree_01, scaled 1.9x)"),
    "tree_quiver_b": dict(gltf=f"{RESD}/mesh/quiver_02_lo.gltf", node="quiver_tree_02", scale=2.2, collider="cyl", vis=220,
                          summary="Young quiver tree / tree aloe: one stout trunk under a single big rosette (Poly Haven quiver_tree_02, scaled 2.2x)"),
    "deadwood_log": dict(sink=0.05, gltf=f"{RESD}/mesh/dead_trunk_lo.gltf", node="dead_tree_trunk", scale=1.0, collider="box", vis=90,
                         summary="Thin dead log lying on the ground, grey weathered wood (Poly Haven dead_tree_trunk)"),
    "deadwood_log_big": dict(sink=0.25, gltf=f"{RESD}/mesh/dead_trunk_02_lo.gltf", node="dead_tree_trunk_02", scale=1.0, collider="convex", vis=160,
                             summary="Big fallen dead trunk, split and decayed, about a metre thick (Poly Haven dead_tree_trunk_02)"),
    "deadwood_stump": dict(gltf=f"{RESD}/mesh/dead_quiver_lo.gltf", node="dead_quiver_trunk_LOD0", scale=1.4, collider="cyl", vis=140,
                           summary="Dead standing quiver-tree trunk, a pale fibrous post (Poly Haven dead_quiver_trunk, scaled 1.4x)"),
    "deadwood_debris": dict(gltf=f"{RESD}/mesh/bark_debris_lo.gltf", node=None, scale=1.0, collider=None, vis=40, shadow=False,
                            summary="A scatter of dry bark slabs and sticks on the ground (Poly Haven bark_debris_01)"),
    "shrub_desert_a": dict(gltf=f"{RESD}/mesh/searsia_lucida_lo.gltf", node="searsia_lucida_c_LOD0", scale=1.0, collider="cyl", vis=110,
                           summary="Dry-country shrub (Searsia lucida): open twiggy bush with sparse dull olive leaves (Poly Haven searsia_lucida c)"),
    "succulent_rosette": dict(gltf="res://assets/library/models/cheiridopsis_succulent/cheiridopsis_succulent.gltf", node="cheiridopsis_succulent_c_LOD0",
                              scale=1.7, collider=None, vis=40, shadow=False,
                              summary="Low clump of grey-green finger-leaved succulent (Poly Haven cheiridopsis_succulent c, scaled 1.7x)"),
    "succulent_shrub": dict(gltf="res://assets/library/models/othonna_cerarioides/othonna_cerarioides.gltf", node="othonna_cerarioides_e",
                            scale=1.0, collider=None, vis=70,
                            summary="Succulent shrub (Othonna cerarioides): fat grey stems with green leaf tufts, knee to waist high (Poly Haven othonna_cerarioides e)"),
}


def q2m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def node_mat(n):
    if "matrix" in n:
        return np.array(n["matrix"]).reshape(4, 4).T
    M = np.eye(4)
    M[:3, :3] = q2m(n.get("rotation", [0, 0, 0, 1])) @ np.diag(n.get("scale", [1, 1, 1]))
    M[:3, 3] = n.get("translation", [0, 0, 0])
    return M


def gltf_nodes(res):
    """{node name: (world points [N,3], tris)} for every mesh node of a glTF (float32 positions)."""
    p = ROOT / res.replace("res://", "")
    g = json.loads(p.read_text())
    bufs = [(p.parent / b["uri"]).read_bytes() for b in g["buffers"]]
    out, names = {}, []

    def walk(ni, P):
        n = g["nodes"][ni]
        M = P @ node_mat(n)
        if "mesh" in n:
            pts, tris = [], 0
            for pr in g["meshes"][n["mesh"]]["primitives"]:
                a = g["accessors"][pr["attributes"]["POSITION"]]
                bv = g["bufferViews"][a["bufferView"]]
                st = bv.get("byteStride", 12)
                off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
                xyz = np.ndarray(shape=(a["count"], 3), dtype="<f4", buffer=bufs[bv["buffer"]], offset=off, strides=(st, 4)).copy()
                pts.append(xyz)
                tris += g["accessors"][pr["indices"]]["count"] // 3
            X = np.concatenate(pts)
            out[n.get("name", f"node{ni}")] = ((M[:3, :3] @ X.T).T + M[:3, 3], tris)
            names.append(n.get("name", f"node{ni}"))
        for c in n.get("children", []):
            walk(c, M)
    for r in g["scenes"][g.get("scene", 0)]["nodes"]:
        walk(r, np.eye(4))
    return out, g


def directions(k=42):
    """Roughly even unit vectors (Fibonacci sphere)."""
    i = np.arange(k) + 0.5
    phi = np.arccos(1 - 2 * i / k)
    th = math.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)


def f5(x):
    return f"{x:.4f}"


def build(name):
    c = SCANS[name]
    nodes, g = gltf_nodes(c["gltf"])
    show = [c["node"]] if c["node"] else list(nodes)
    X = np.concatenate([nodes[s][0] for s in show])
    tris = sum(nodes[s][1] for s in show)
    sc = c["scale"]
    mn, mx = X.min(0), X.max(0)
    off = -np.array([(mn[0] + mx[0]) / 2, mn[1], (mn[2] + mx[2]) / 2]) * sc   # footprint centre to origin, base to y 0
    off[1] -= c.get("sink", 0.0)   # rocks and logs bed into the ground a little (no air under a lumpy base)
    P = X * sc + off
    size = P.max(0) - P.min(0)
    exts, subs, body = [f'[ext_resource type="PackedScene" path="{c["gltf"]}" id="m"]'], [], []
    mat_line = ""
    if c.get("tint"):
        stem = c["tint"]
        lib = f"res://assets/library/models/{stem}/textures/{stem}"
        mpath = DES / f"materials/{name}.tres"
        mpath.write_text(f"""[gd_resource type="StandardMaterial3D" load_steps=4 format=3]

[ext_resource type="Texture2D" path="{lib}_diff_1k.jpg" id="d"]
[ext_resource type="Texture2D" path="{lib}_nor_gl_1k.jpg" id="n"]
[ext_resource type="Texture2D" path="{lib}_arm_1k.jpg" id="r"]

[resource]
albedo_color = {SANDSTONE_TINT}
albedo_texture = ExtResource("d")
roughness_texture = ExtResource("r")
roughness_texture_channel = 1
normal_enabled = true
normal_texture = ExtResource("n")
""")
        exts.append(f'[ext_resource type="Material" path="{RESD}/materials/{name}.tres" id="mat"]')
        mat_line = 'material_override = ExtResource("mat")\n'
    col = c["collider"]
    if col == "convex":
        D = directions(42)
        idx = np.unique(np.argmax(P @ D.T, axis=0))
        pts = P[idx]
        subs.append(f'[sub_resource type="ConvexPolygonShape3D" id="col"]\npoints = PackedVector3Array({", ".join(f5(x) for x in pts.reshape(-1))})\n')
        body.append(("Vector3(0, 0, 0)", None))
    elif col == "cyl":   # trunk: the lowest 1.5 m of the mesh
        low = P[P[:, 1] < 1.5]
        cxz = (low[:, [0, 2]].min(0) + low[:, [0, 2]].max(0)) / 2
        r = float(np.percentile(np.linalg.norm(low[:, [0, 2]] - cxz, axis=1), 80))
        r = max(min(r, 0.6), 0.15)
        h = float(min(size[1], 2.0))
        subs.append(f'[sub_resource type="CylinderShape3D" id="col"]\nradius = {r:.3f}\nheight = {h:.2f}\n')
        body.append((f"Vector3({f5(cxz[0])}, {f5(h / 2)}, {f5(cxz[1])})", None))
    elif col == "box":
        ctr = (P.min(0) + P.max(0)) / 2
        subs.append(f'[sub_resource type="BoxShape3D" id="col"]\nsize = Vector3({f5(size[0])}, {f5(size[1])}, {f5(size[2])})\n')
        body.append((f"Vector3({f5(ctr[0])}, {f5(ctr[1])}, {f5(ctr[2])})", None))
    shadow = c.get("shadow", True)
    radius = round(0.45 * max(size[0], size[2]), 2)
    vis = c["vis"]
    colnote = {"convex": "convex collider", "cyl": "trunk collider", "box": "box collider", None: "no collider"}[col]
    summary = (f"{c['summary']}. {size[0]:.2f} x {size[2]:.2f} m, {size[1]:.2f} m tall; {tris} tris (decimated scan, auto-LOD); "
               f"visible to {vis} m; {colnote}" + ("" if shadow else "; no shadow"))
    lines = ["[gd_scene format=3]", "", *exts, ""]
    for s in subs:
        lines += [s]
    lines += [f'[node name="{name}" type="Node3D"]', f'metadata/summary = "{summary}"', f"metadata/radius = {radius}",
              "metadata/scatter = true", f"metadata/tris = {tris}", f"metadata/height = {size[1]:.2f}", "",
              '[node name="Model" parent="." instance=ExtResource("m")]',
              f"position = Vector3({f5(off[0])}, {f5(off[1])}, {f5(off[2])})",
              f"scale = Vector3({sc}, {sc}, {sc})", ""]
    for nm in nodes:
        if nm in show:
            lines += [f'[node name="{nm}" parent="Model"]', f"visibility_range_end = {vis}", f"visibility_range_end_margin = {vis * 0.1:.1f}",
                      "visibility_range_fade_mode = 1"] + ([] if shadow else ["cast_shadow = 0"]) + ([mat_line.strip()] if mat_line else []) + [""]
        else:
            lines += [f'[node name="{nm}" parent="Model"]', "visible = false", ""]
    if body:
        lines += ['[node name="Body" type="StaticBody3D" parent="."]', "",
                  '[node name="Shape" type="CollisionShape3D" parent="Body"]', f"position = {body[0][0]}", 'shape = SubResource("col")', ""]
    lines += ['[editable path="Model"]', ""]
    (DES / f"{name}.tscn").write_text("\n".join(lines))
    print(f"{name}: {tris} tris, {size[0]:.2f} x {size[2]:.2f} x {size[1]:.2f} m, radius {radius}, {colnote}")


if __name__ == "__main__":
    for n in (sys.argv[1:] or SCANS):
        build(n)
