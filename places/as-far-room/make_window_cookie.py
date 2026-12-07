#!/usr/bin/env python3
"""Far room: projector cookie for the storm light through a south window.

The window light is an UNSHADOWED SpotLight3D outside each window (cheap) whose `light_projector` is this
texture: the window opening, frame, mullion and transom as seen from the light, ray-traced here once and
blurred, so the patch on the floor has soft blizzard edges instead of a shadow map's hard bars.
Writes places/arctic-station/materials/fr_window_cookie.png (needs ImageMagick `magick`); v2 also writes the
east three-light window's cookie:  make_window_cookie.py --width 2.5 --lights 3 --angle 24 --out fr_window_cookie_e.png
Keep LIGHT_* and the window numbers in step with far_room_scene.py (StormSun*). Godot maps the texture over
the cone's square (perspective with half-angle = spot_angle); FLIP_V picks the vertical sense.
"""
import argparse
import math
import subprocess
from pathlib import Path

N = 256
LIGHT_Y, LIGHT_Z, PITCH, SPOT_ANGLE = 5.0, 1.0, -64.0, 15.0
WIN_W, SILL, HEAD, TRANSOM = 1.5, 0.6, 3.1, 2.38
GLASS_Z, FR, MULL, TR_T = -0.1, 0.05, 0.04, 0.045
WALL_Z0, WALL_Z1 = 0.0, -0.3           # outer and inner faces of the 0.3 m wall
FLIP_V = True
BLUR = "0x8"                            # gaussian sigma in texels: the softness of the bars

ap = argparse.ArgumentParser()
ap.add_argument("--width", type=float, default=WIN_W)
ap.add_argument("--lights", type=int, default=2)
ap.add_argument("--angle", type=float, default=SPOT_ANGLE)
ap.add_argument("--out", default="fr_window_cookie.png")
args = ap.parse_args()
WIN_W, SPOT_ANGLE, LIGHTS = args.width, args.angle, args.lights
MULLS = [-WIN_W / 2 + WIN_W * k / LIGHTS for k in range(1, LIGHTS)]
OUT = Path(__file__).resolve().parents[1] / "arctic-station/materials" / args.out

p = math.radians(PITCH)
fwd = (0.0, math.sin(p), -math.cos(p))      # -Z rotated about X by PITCH
up = (0.0, math.cos(p), math.sin(p))
right = (1.0, 0.0, 0.0)
tan_a = math.tan(math.radians(SPOT_ANGLE))


def at_z(d, z):
    lam = (z - LIGHT_Z) / d[2]
    return LIGHT_Y + lam * d[1], lam * d[0]       # (y, x) where the ray crosses plane z


def passes(d):
    hw = WIN_W / 2
    for z in (WALL_Z0, WALL_Z1):                  # the opening through the wall
        y, x = at_z(d, z)
        if not (-hw <= x <= hw and SILL <= y <= HEAD):
            return False
    y, x = at_z(d, GLASS_Z)                       # the frame in the glass plane
    if not (-hw + FR <= x <= hw - FR and SILL + FR <= y <= HEAD - FR):
        return False
    if any(abs(x - m) < MULL / 2 for m in MULLS) or abs(y - TRANSOM) < TR_T / 2:
        return False
    return True


rows = []
for j in range(N):
    b = (2 * (j + 0.5) / N - 1) * tan_a
    if FLIP_V:
        b = -b
    row = bytearray()
    for i in range(N):
        a = (2 * (i + 0.5) / N - 1) * tan_a
        d = tuple(fwd[k] + a * right[k] + b * up[k] for k in range(3))
        row.append(255 if d[2] < 0 and passes(d) else 0)
    rows.append(bytes(row))

pgm = OUT.with_suffix(".pgm")
pgm.write_bytes(b"P5 %d %d 255\n" % (N, N) + b"".join(rows))
subprocess.run(["magick", str(pgm), "-blur", BLUR, "-colorspace", "sRGB", "-type", "TrueColor", str(OUT)], check=True)
pgm.unlink()
cov = sum(r.count(255) for r in rows) / (N * N)
print(f"wrote {OUT} (window covers {cov:.0%} of the cone square)")
