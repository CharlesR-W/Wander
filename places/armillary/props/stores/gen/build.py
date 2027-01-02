"""Builds the props: uv run --with numpy --with pillow python build.py [name ...]"""
import sys, kit, stores
mods = [stores]
for n in ("gym", "helm"):
    try: mods.append(__import__(n))
    except ModuleNotFoundError as e:
        if e.name != n: raise
for f in [f for M in mods for f in M.ALL]:
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
if len(sys.argv) < 2:
    import json; json.dump([(n, list(map(float, s)), r, w, t) for n, s, r, w, t in kit.CATALOGUE], open(kit.HERE + "/catalogue.json", "w"))
