"""Motel reception counter body (road_office): panelled veneer front, recessed plinth, chamfered laminate top
with a chrome nosing, raised transaction ledge. Writes assets/shared/props/furniture/reception_counter_body.obj.
Surfaces in order: dark (carcass), black (plinth), panel (proud veneer panels), chrome (nosing), formica (top, ledge).
Origin = floor under the counter centre, customer side +Z. Run: python3 gen_reception_counter.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from gen_furniture import Mesh, MESHDIR

m = Mesh()
L = 2.5
m.cbox("black", (0, 0.045, 0.0), (L - 0.12, 0.09, 0.5), ch=0.004)               # recessed kick plinth
m.cbox("dark", (0, 0.49, 0.0), (L, 0.80, 0.58), ch=0.006)                        # carcass
n, gap, w = 6, 0.04, 0.0
w = (L - 0.2 - gap * (n - 1)) / n
for i in range(n):                                                                # proud veneer panels
    x = -(L - 0.2) / 2 + w / 2 + i * (w + gap)
    m.cbox("panel", (x, 0.49, 0.29 + 0.009), (w, 0.58, 0.018), ch=0.004, grain=1)
    m.cbox("dark", (x, 0.49, 0.29 + 0.019), (w - 0.1, 0.46, 0.006), ch=0.002)    # inset field
m.cbox("dark", (0, 0.905, 0.0), (L + 0.02, 0.03, 0.62), ch=0.004)               # top rail / apron
m.cbox("formica", (0, 0.93, 0.04), (L + 0.1, 0.04, 0.72), ch=0.012)             # laminate top, overhang, bullnose
m.cbox("chrome", (0, 0.93, 0.405), (L + 0.1, 0.034, 0.012), ch=0.003)           # front nosing strip
# raised transaction ledge near the right end (customer side)
for sx in (-1, 1):
    m.cbox("dark", (1.02 + sx * 0.2, 0.995, 0.24), (0.02, 0.09, 0.2), ch=0.003)
m.cbox("formica", (1.02, 1.045, 0.24), (0.46, 0.022, 0.22), ch=0.006)
m.write_obj(os.path.join(MESHDIR, "reception_counter_body.obj"), "reception_counter_body")
print("wrote reception_counter_body.obj", m.order)
