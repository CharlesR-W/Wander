"""Decimated copies of the Poly Haven desert scans (assets/library/models/<id>/, CC0) for the desert kit:
gltfpack (meshoptimizer, `npx gltfpack`) simplifies each to a ratio of its triangles, keeps named nodes
(variant sets stay hideable with [editable path]) and materials, and the glTF's image URIs are pointed
back at the library's own textures (no copies). Output: ../mesh/<name>.gltf + .bin.

Run: python3 -I decimate_models.py [names]   (needs node/npx; the library models must be fetched first:
`./wander asset get polyhaven:<id>`)
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "mesh"
ROOT = HERE.parents[4]
LIB = ROOT / "assets/library/models"

# name: (library id, triangle ratio, extra gltfpack flags)
JOBS = {
    "boulder_03_lo": ("namaqualand_boulder_03", 0.1, []),
    "boulder_04_lo": ("namaqualand_boulder_04", 0.1, []),
    "boulder_05_lo": ("namaqualand_boulder_05", 0.07, []),
    "boulder_06_lo": ("namaqualand_boulder_06", 0.04, ["-se", "0.03"]),
    "quiver_01_lo": ("quiver_tree_01", 0.06, []),
    "quiver_02_lo": ("quiver_tree_02", 0.09, []),
    "dead_trunk_lo": ("dead_tree_trunk", 0.04, []),
    "dead_trunk_02_lo": ("dead_tree_trunk_02", 0.05, []),
    "dead_quiver_lo": ("dead_quiver_trunk", 0.2, []),
    "bark_debris_lo": ("bark_debris_01", 0.022, ["-se", "0.05"]),
    "searsia_lucida_lo": ("searsia_lucida", 0.08, ["-sp"]),
}


def run(name):
    ident, ratio, extra = JOBS[name]
    src = LIB / ident / f"{ident}.gltf"
    dst = OUT / f"{name}.gltf"
    cmd = ["npx", "-y", "gltfpack", "-i", str(src), "-o", str(dst), "-noq", "-kn", "-km", "-tr", "-si", str(ratio)] + extra
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"{name}: gltfpack failed\n{r.stderr}")
    g = json.loads(dst.read_text())
    rel = Path("../../../../library/models") / ident
    for im in g.get("images", []):
        if "uri" in im and not im["uri"].startswith("../"):
            im["uri"] = (rel / im["uri"]).as_posix()
    dst.write_text(json.dumps(g, indent=1))
    acc = g["accessors"]
    tris = {m.get("name", f"mesh{i}"): sum(acc[p["indices"]]["count"] // 3 for p in m["primitives"]) for i, m in enumerate(g["meshes"])}
    print(f"{name}: {sum(tris.values())} tris  {tris}")


if __name__ == "__main__":
    for n in (sys.argv[1:] or JOBS):
        run(n)
