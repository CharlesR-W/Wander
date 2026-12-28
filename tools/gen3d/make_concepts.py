import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import concepts
OUT = Path("/data/tmp/wander-b-gen3d/out/_concepts")
items = json.load(open("testset.json"))
GRID = ["armchair", "kitchenette_island", "bookshelf", "radio_desk"]
def job(kind, arg):
    try:
        if kind == "single":
            p = OUT / f"{arg['name']}.png"
            if not p.exists(): concepts.single(arg["prompt"], p)
        else:
            p = OUT / "grid.png"
            byname = {i["name"]: i for i in items}
            if not p.exists(): concepts.grid([byname[n]["prompt"] for n in GRID], p)
            concepts.crop_grid(p, [OUT / f"{n}__grid.png" for n in GRID])
        print("OK", kind, p, flush=True)
    except Exception as e:
        print("FAIL", kind, e, flush=True)
jobs = [("grid", None)] + [("single", i) for i in items]
with ThreadPoolExecutor(4) as ex:
    list(ex.map(lambda j: job(*j), jobs))
