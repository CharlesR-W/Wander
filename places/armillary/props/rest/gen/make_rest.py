"""Builds every rest/coffee/kitchen scene, or those named: from the repo root
uv run --with numba --with numpy --with pillow places/armillary/props/rest/gen/make_rest.py [name ...]"""
import sys
import beds
ALL = list(beds.BEDS)
try: import coffee; ALL += coffee.COFFEE
except ModuleNotFoundError: pass
try: import kitchen; ALL += kitchen.KITCHEN
except ModuleNotFoundError: pass
for f in ALL:
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
