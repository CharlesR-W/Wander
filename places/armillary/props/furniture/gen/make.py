"""uv run --with numpy --with numba python make.py [names...]: builds props/furniture/*.tscn and mesh/*.obj.
Run make_mats.py first if materials/ is empty; bench.py writes places/arm-props-furniture/place.tscn."""
import sys, importlib, json
import fkit
fs = []
for mod in ("seating", "desks", "library", "lamps", "displays", "home"):
    if (fkit.HERE / f"{mod}.py").exists(): fs += importlib.import_module(mod).ALL
want = sys.argv[1:]
for f in fs:
    if not want or f.__name__ in want: f()
J = fkit.HERE / "stats.json"; old = json.loads(J.read_text()) if J.exists() else {}; old.update(fkit.DONE); J.write_text(json.dumps(old, indent=0))
