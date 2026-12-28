import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import concepts
OUT = Path(os.environ["GEN3D_OUT"]) / "_concepts"
items = json.load(open(Path(os.environ["GEN3D_OUT"]) / "items.json"))
def job(it):
    p = OUT / f"{it['name']}.png"
    if p.exists(): return
    try: concepts.single(it["prompt"], p); print("OK", it["name"], flush=True)
    except Exception as e: print("FAIL", it["name"], repr(e)[:200], flush=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(job, items))
