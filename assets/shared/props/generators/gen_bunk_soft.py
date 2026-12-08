"""Soft furnishings for the station bunk room (stn_bunkroom): mattress, pillow, blanket, pleated privacy curtains.

One OBJ per piece in assets/shared/props/furniture/mesh/ (single material slot; the module sets the surface
material). Centred on their own origin, metric. Curtains: origin at the rod (x = the curtain plane, y = top edge,
z = centre of the span), pleats run along Z, the visible face looks +X (toward the aisle).
Run: python3 -I assets/shared/props/generators/gen_bunk_soft.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_furniture as gf  # noqa: E402
import gen_room_furniture as grf  # noqa: E402


def save(name, m):
    os.makedirs(grf.MESHDIR, exist_ok=True)
    m.write_obj(os.path.join(grf.MESHDIR, f"{name}.obj"), name)
    print(name, m.tris(), "tris")


def soft(name, parts):
    f = gf.Mesh()
    for center, size, r, sag in parts:
        f.rbox("m", center, size, r, seg=4, sag=sag)
    m = grf.Out()
    m.take(f)
    save(name, m)


def curtain(name, span, height, seed, fullness=2.0):
    m = grf.Out()
    grf.curtain_panel(m, "m", -span / 2, span / 2, 0.0, height, 0.0, fullness=fullness, pleat=0.12, seed=seed,
                      flare=0.0, header=0.05)
    # rotate: (x, y, z) -> (-z, y, x): pleat axis X -> Z, face -Z -> +X; a proper rotation
    for mat in m.order:
        out = []
        for P, UV, N, F in m.parts[mat]:
            P2 = np.stack([-P[:, 2], P[:, 1], P[:, 0]], 1)
            N2 = np.stack([-N[:, 2], N[:, 1], N[:, 0]], 1)
            out.append((P2, UV, N2, F))
        m.parts[mat] = out
    save(name, m)


if __name__ == "__main__":
    soft("bunk_mattress", [((0, 0, 0), (0.92, 0.11, 1.98), 0.04, 0.012)])
    soft("bunk_pillow", [((0, 0, 0), (0.5, 0.1, 0.32), 0.045, 0.03)])
    soft("bunk_blanket", [((0, 0, 0), (0.95, 0.075, 1.2), 0.035, 0.012),
                          ((0, 0.03, -0.54), (0.95, 0.05, 0.14), 0.022, 0.0)])
    curtain("bunk_curtain_lower", 1.1, 0.8, 5)
    curtain("bunk_curtain_lower_short", 0.64, 0.8, 9)
    curtain("bunk_curtain_upper", 1.04, 0.72, 13)
