#!/usr/bin/env python3
"""Lighter copies of Poly Haven scans for the forest understory prefabs.

The library scans are 40k-225k triangles each, too heavy to scatter. This runs meshoptimizer's
gltfpack (`npx -y gltfpack`, needs node) on each and writes mesh/<out>.gltf + .bin here, keeping node
and material names and pointing the textures back at the library copy (nothing is duplicated).
Godot's importer still adds its own LODs on top.

    python3 -I assets/shared/prefabs/forest/understory/gen_meshes.py [out_name ...]
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]                      # assets/
LIB = ROOT / "library" / "models"
OUT = HERE / "mesh"

# out name: (library model, target ratio)
JOBS = {
    "root_cluster_01_lo": ("root_cluster_01", 0.06),   # 225k -> ~13k
    "pine_roots_lo": ("pine_roots", 0.06),             # 2 x 81k -> 2 x ~5k
    "tree_stump_01_lo": ("tree_stump_01", 0.22),       # 41k -> ~9k
    "tree_stump_02_lo": ("tree_stump_02", 0.16),       # 62k -> ~10k
}


def run(name: str) -> None:
    src, ratio = JOBS[name]
    out = OUT / f"{name}.gltf"
    subprocess.run(["npx", "-y", "gltfpack", "-i", str(LIB / src / f"{src}.gltf"), "-o", str(out),
                    "-noq", "-kn", "-km", "-tr", "-si", str(ratio), "-se", "0.05"], check=True,
                   capture_output=True)
    g = json.loads(out.read_text())
    for im in g.get("images", []):
        uri = im["uri"]
        if not uri.startswith("../"):
            im["uri"] = f"../../../../../library/models/{src}/{uri}"
    out.write_text(json.dumps(g, indent=1))
    tris = {n["name"]: sum(g["accessors"][p["indices"]]["count"] // 3 for p in g["meshes"][n["mesh"]]["primitives"])
            for n in g["nodes"] if "mesh" in n}
    print(name, tris)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for n in (sys.argv[1:] or JOBS):
        run(n)
