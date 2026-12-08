"""`wander landform <slug>`: shape a landscape height map from a short Python script.

A place's land is authored in places/<slug>/terrain/landform.py (copy places/vista-pilot's). The script
gets `L` (a Land: the map's grid, `L.x` / `L.z` arrays in metres, centred on the Terrain node) and the
helpers below, composes a height array with numpy, and calls `L.save(h)`. That writes, next to the
script:
  height.r16   uint16 little-endian, row-major (row = z, column = x), L.n x L.n, pixel centres
  height.json  {"px", "size_m", "min", "max", "paint"}: Terrain (core/kit/terrain.gd, shape "map")
               reads it, so the scene only names the .r16
  paint.rgba8  8-bit R = ground layer B (worn path / peat / sand), G = layer C (rock), B = heather tint
               of layer A, A = ground-cover density (Terrain grass), same grid
and a preview to look at before rendering: places/<slug>/_shots/landform/preview.png (hill shade,
5 m / 25 m contours, sea, the walkable square, 50 m grid, paths in red, labelled spots) and
profiles.txt (each path's length and steepest grade; the player climbs up to ~45 degrees, the
walk navmesh 44, and paths read best under ~25%).

Helpers (numpy arrays over the grid; all distances in metres):
  L.noise(scale, seed, octaves=4)     smooth value noise in about [-1, 1], features ~`scale` m
  L.dist(points)                      distance to a polyline [(x, z), ...]
  L.side(points)                      signed distance to a polyline: + on the left of its direction of travel
  L.sdist(polygon)                    signed distance to a closed polygon, positive inside
  smooth(e0, e1, a)                   smoothstep
  L.blur(a, r)                        box-blur x3 (about gaussian, radius r m)
  L.path(h, points, width, paint=1.4) carve a walkable bench along a polyline, paint a worn track;
                                      returns the new heights. Call it last, after the shaping.
  L.scarp(h, points, height, ...)     a real escarpment along a polyline: steep (rock-painted) face, flat top,
                                      scree at its foot; the line wanders with noise. Returns the new heights.
  L.cover(base, edge, edge_m)         ground-cover density: thick along path edges, none on the track
  L.lake(h, centre, radii, level)     carve a lake basin (cut only); checks the rim; recorded for [[lake]]
  L.river(h, points, width, depth)    cut a river channel (cut only, after the paths); a river leaving a lake
                                      gets its 8 m outlet sill; recorded for [[river]] / [[fall]]
  L.sees(h, a, b)                     True if a straight sightline from a = (x, z, eye m) to b = (x, z, y m) clears the ground
  L.save(h, rock=, worn=, heather=, cover=)  write everything (masks 0..1, optional)
  L.mark(name, x, z)                  label a spot on the preview
Otherwise no stamp vocabulary on purpose: shapes are a few lines of arithmetic in the script. Worked
examples (a plain with an escarpment, an alpine valley, a river gorge) are in tools/wander/landforms/.
After the save, a place whose place.tscn has no hand edits is re-scaffolded (markers and landmarks follow
the new ground); otherwise run `wander scaffold <slug> --markers`.
"""
from __future__ import annotations

import json
import math
import runpy
from pathlib import Path

try:   # only `wander landform` needs numpy; the rest of the CLI must load without it
    import numpy as np
except ModuleNotFoundError:
    np = None
from PIL import Image, ImageDraw

from .paths import place_dir


def smooth(e0, e1, a):
    t = np.clip((np.asarray(a, dtype=np.float32) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


class Land:
    def __init__(self, size: float = 1536.0, res: float = 1.0, walk: float = 480.0, water: float | None = 0.0):
        self.n = int(round(size / res))
        self.size = self.n * res
        self.res = res
        self.walk = walk          # walkable square drawn on the preview (Terrain `size`)
        self.water = water        # water level drawn on the preview (None = no sea)
        c = ((np.arange(self.n) + 0.5) * res - self.size / 2).astype(np.float32)
        self.x, self.z = np.meshgrid(c, c)   # [row = z, col = x]
        self.paint_b = np.zeros((self.n, self.n), np.float32)
        self.paint_c = np.zeros((self.n, self.n), np.float32)
        self.path_d = np.full((self.n, self.n), np.inf, np.float32)   # distance to the nearest path's line
        self.path_w = 1.4
        self.paths: list[tuple[str, list]] = []
        self.marks: list[tuple[str, float, float]] = []
        self.profiles: list[str] = []
        self.wet = np.zeros((self.n, self.n), np.float32)   # lakes and river beds: no ground cover there
        self.lakes: list[dict] = []     # L.lake / L.river courses, written to height.json for the scaffold
        self.rivers: list[dict] = []

    # ---- fields
    def noise(self, scale: float, seed: int = 0, octaves: int = 4, gain: float = 0.5) -> np.ndarray:
        rng = np.random.default_rng(seed)
        out = np.zeros_like(self.x)
        amp, tot, s = 1.0, 0.0, float(scale)
        for _ in range(octaves):
            m = int(self.size / s) + 3
            lat = rng.uniform(-1, 1, (m, m)).astype(np.float32)
            u = (self.x + self.size / 2) / s
            v = (self.z + self.size / 2) / s
            i, j = np.floor(u).astype(int), np.floor(v).astype(int)
            fu, fv = smooth(0, 1, u - i), smooth(0, 1, v - j)
            a = lat[j, i] * (1 - fu) + lat[j, i + 1] * fu
            b = lat[j + 1, i] * (1 - fu) + lat[j + 1, i + 1] * fu
            out += amp * (a * (1 - fv) + b * fv)
            tot += amp
            amp *= gain
            s *= 0.5
        return out / tot * 1.6

    def _seg(self, a, b):
        ax, az = a; bx, bz = b
        dx, dz = bx - ax, bz - az
        L2 = max(dx * dx + dz * dz, 1e-9)
        t = np.clip(((self.x - ax) * dx + (self.z - az) * dz) / L2, 0.0, 1.0)
        return np.hypot(self.x - (ax + t * dx), self.z - (az + t * dz)), t

    def dist(self, points) -> np.ndarray:
        d = np.full_like(self.x, np.inf)
        for a, b in zip(points[:-1], points[1:]):
            d = np.minimum(d, self._seg(a, b)[0])
        return d

    def side(self, points) -> np.ndarray:
        """Signed distance to a polyline: positive on the left of its direction of travel (with x east and
        z south, walking north the left is west)."""
        d = np.full_like(self.x, np.inf)
        sgn = np.ones_like(self.x)
        for a, b in zip(points[:-1], points[1:]):
            dd, _ = self._seg(a, b)
            cross = (b[0] - a[0]) * (self.z - a[1]) - (b[1] - a[1]) * (self.x - a[0])
            m = dd < d
            d = np.where(m, dd, d)
            sgn = np.where(m, np.where(cross > 0, -1.0, 1.0), sgn)
        return d * sgn

    def scarp(self, h: np.ndarray, points, height: float, face: float | None = None, side: int = 1,
              wander: float = 12.0, scree: float = 0.25, crest: float = 0.6, seed: int = 0, paint: bool = True) -> np.ndarray:
        """An escarpment along `points`: the ground on the `side` (+1 left of travel, -1 right) rises by
        `height` m across a face `face` m wide (default 0.7 x height: about 55 degrees, so it reads as rock,
        not a dune), with a flat top, a slight crest along the edge (`crest` m) and a scree apron at the foot
        (`scree` x height, spread 2 faces wide). The line wanders by `wander` m of noise. The face is painted
        rock (layer C) unless paint=False. Give the ground shader c_ledges for strata on the face."""
        face = face if face is not None else 0.7 * height
        sd = self.side(points) * side + self.noise(90, seed=seed + 71, octaves=3) * wander
        t = smooth(-face / 2, face / 2, sd)
        rise = height * t + crest * np.exp(-((sd - face / 2 - 2.0) / 3.0) ** 2)
        u = -face / 2 - sd   # metres out from the foot of the face (negative: up the face)
        apron = scree * height * smooth(-face * 0.5, 0.0, u) * (1 - smooth(0.0, 2.0 * face, u))
        out = h + rise + apron
        if paint:
            self.paint_c = np.maximum(self.paint_c, smooth(-face / 2 - 1.0, -face / 2 + 1.5, sd) * (1 - smooth(face / 2 - 0.5, face / 2 + 1.5, sd)))
        return out

    def sees(self, h: np.ndarray, a, b, step: float = 2.0) -> bool:
        """Is b = (x, z, y) visible from a = (x, z, eye height above the ground)? Samples the ground
        every `step` m along the line (heights only: trees and landmarks don't block)."""
        ax, az, eye = a
        bx, bz, by = b
        ay = self.sample(h, ax, az) + eye
        n = max(2, int(math.dist((ax, az), (bx, bz)) / step))
        for i in range(1, n):
            t = i / n
            if self.sample(h, ax + (bx - ax) * t, az + (bz - az) * t) > ay + (by - ay) * t:
                return False
        return True

    def sdist(self, poly) -> np.ndarray:
        pts = list(poly) + [poly[0]]
        d = self.dist(pts)
        inside = np.zeros(self.x.shape, bool)
        for (x1, z1), (x2, z2) in zip(pts[:-1], pts[1:]):
            if z1 == z2:
                continue
            cross = ((z1 > self.z) != (z2 > self.z)) & (self.x < x1 + (self.z - z1) * (x2 - x1) / (z2 - z1))
            inside ^= cross
        return np.where(inside, d, -d)

    def blur(self, a: np.ndarray, r: float) -> np.ndarray:
        k = max(1, int(round(r / self.res)))
        out = a.astype(np.float32)
        for _ in range(3):
            for ax in (0, 1):
                p = np.pad(out, [(k, k) if i == ax else (0, 0) for i in (0, 1)], mode="edge")
                c = np.cumsum(p, axis=ax, dtype=np.float64)
                c = np.concatenate([np.zeros_like(c.take([0], axis=ax)), c], axis=ax)
                hi = c.take(range(2 * k + 1, c.shape[ax]), axis=ax)
                lo = c.take(range(0, c.shape[ax] - 2 * k - 1), axis=ax)
                out = ((hi - lo) / (2 * k + 1)).astype(np.float32)
        return out

    def sample(self, h: np.ndarray, x: float, z: float) -> float:
        # clamped like core/kit/terrain.gd _map_height and scaffold's sampler (edge value continues)
        fx = min(max((x + self.size / 2) / self.res - 0.5, 0.0), self.n - 1.001)
        fz = min(max((z + self.size / 2) / self.res - 0.5, 0.0), self.n - 1.001)
        i, j = int(fx), int(fz)
        u, v = fx - i, fz - j
        return float(h[j, i] * (1 - u) * (1 - v) + h[j, i + 1] * u * (1 - v) + h[j + 1, i] * (1 - u) * v + h[j + 1, i + 1] * u * v)

    # ---- paths
    def path(self, h: np.ndarray, points, width: float = 3.0, falloff: float = 5.0, smooth_m: float = 24.0,
             name: str = "path", paint: float = 1.4, floor: float | None = None) -> np.ndarray:
        """A walkable bench along `points`: across the path the ground is held at the path's own
        profile (the ground under the line, averaged over `smooth_m` m along it), blended back over
        `falloff` m. Cut and fill, so it climbs a slope as a terrace. `floor`: never below this (m).
        `paint`: width (m) of the worn track painted down its middle (layer B); 0 = none."""
        pts = [(float(a), float(b)) for a, b in points]
        if self.rivers and paint > 0 and any(self._near_course(r, pts) for r in self.rivers):
            print(f"note: path {name!r} crosses a river cut before it and fills the channel there: call L.river after the paths")
        # dense polyline and its smoothed height profile
        dense, seg_start = [], []
        for a, b in zip(pts[:-1], pts[1:]):
            seg_start.append(len(dense))
            L = math.dist(a, b)
            k = max(1, int(L / self.res))
            for i in range(k):
                t = i / k
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        dense.append(pts[-1])
        prof = np.array([self.sample(h, x, z) for x, z in dense], np.float64)
        w = max(1, int(smooth_m / self.res / 2))
        p = np.pad(prof, w, mode="edge")
        c = np.cumsum(np.concatenate([[0.0], p]))
        prof_s = (c[2 * w + 1:] - c[:-2 * w - 1]) / (2 * w + 1)
        if floor is not None:
            prof_s = np.maximum(prof_s, floor)
        # each pixel: nearest segment, its parameter -> profile height
        best = np.full_like(self.x, np.inf)
        target = np.zeros_like(self.x)
        for si, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            d, t = self._seg(a, b)
            n_seg = (seg_start[si + 1] if si + 1 < len(seg_start) else len(dense) - 1) - seg_start[si]
            idx = seg_start[si] + t * n_seg
            i0 = np.clip(np.floor(idx).astype(int), 0, len(prof_s) - 1)
            i1 = np.clip(i0 + 1, 0, len(prof_s) - 1)
            f = idx - np.floor(idx)
            tgt = prof_s[i0] * (1 - f) + prof_s[i1] * f
            m = d < best
            best = np.where(m, d, best)
            target = np.where(m, tgt, target)
        k = 1.0 - smooth(width / 2, width / 2 + falloff, best)
        out = h * (1 - k) + target * k
        if paint > 0:
            self.paint_b = np.maximum(self.paint_b, 1.0 - smooth(paint / 2 - 0.3, paint / 2 + 0.5, best))
            self.path_d = np.minimum(self.path_d, best)
            self.path_w = paint
        self.paths.append((name, pts))
        # steepest grade along the smoothed profile over 4 m
        step = max(1, int(4 / self.res))
        g = np.abs(prof_s[step:] - prof_s[:-step]) / (step * self.res) if len(prof_s) > step else np.zeros(1)
        L = sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:]))
        self.profiles.append(f"{name}: {L:.0f} m, {prof_s[0]:.1f} m -> {prof_s[-1]:.1f} m, steepest {g.max() * 100:.0f}% "
                             f"({math.degrees(math.atan(g.max())):.0f} deg) at {dense[int(np.argmax(g))]}")
        return out

    # ---- water (core/kit/water/, docs/recipes/water.md): the courses go to height.json, and the
    # scaffold's [[lake]] / [[river]] / [[fall]] by name put the water nodes on exactly these lines
    def _ellipse_r(self, lake: dict, x, z):
        (cx, cz), (rx, rz) = lake["centre"], lake["radii"]
        return np.sqrt(((np.asarray(x) - cx) / rx) ** 2 + ((np.asarray(z) - cz) / rz) ** 2)

    def lake(self, h: np.ndarray, centre, radii, level: float, bottom: float | None = None, shelf: float = 8.0,
             wobble: float = 0.06, seed: int = 31, keep=None, name: str = "lake") -> np.ndarray:
        """Carve a lake basin: an ellipse `radii` = (rx, rz) m round `centre` = (x, z), water at `level` m.
        Inside, the ground shelves down `shelf` m per radius to a flat `bottom` (default level - 0.15 x the
        smaller radius, 1.5..8 m deep); outside r ~1.15 it rises steeply back to the land. Cut only. The rim
        is checked: where the land round it is lower than `level` the lake would spill, and you are told.
        `keep`: a boolean array where nothing is cut (a cliff that is the lake's wall). An L.river whose first
        point is in the lake gets its outlet sill (see L.river). Returns new heights.
        Scaffold: `[[lake]] name = "<name>"` (position and level from height.json)."""
        rx, rz = float(radii[0]), float(radii[1])
        if bottom is None:
            bottom = level - min(max(0.15 * min(rx, rz), 1.5), 8.0)
        lk = {"name": name, "centre": [float(centre[0]), float(centre[1])], "radii": [rx, rz], "level": float(level)}
        r = self._ellipse_r(lk, self.x, self.z)
        if wobble:
            r = r + self.noise(30, seed=seed, octaves=2) * wobble
        target = np.maximum(bottom, level + shelf * (r - 1.0) + 200.0 * smooth(1.15, 1.6, r))
        self.wet = np.maximum(self.wet, 1 - smooth(0.98, 1.08, r))
        self.lakes = [l for l in self.lakes if l["name"] != name] + [lk]
        out = np.minimum(h, target) if keep is None else np.where(keep, h, np.minimum(h, target))
        # the rim: on each ray out of the lake the highest ground between r 1 and 1.6 must be over the level
        cx, cz = lk["centre"]
        crest = []
        for a in np.radians(np.arange(0, 360, 3)):
            ring = [(cx + rx * t * math.cos(a), cz + rz * t * math.sin(a)) for t in np.linspace(1.0, 1.6, 13)]
            hs = [self.sample(out, px, pz) for px, pz in ring]
            k = int(np.argmax(hs))
            crest.append((hs[k], ring[k]))
        low, (px, pz) = min(crest)
        if low < level - 0.05:
            print(f"warning: lake {name!r}: its rim is only {low:.2f} m at ({px:.0f}, {pz:.0f}), under its level "
                  f"{level:.2f}: the water would run out there (raise the ground, lower the level or move the lake; "
                  "an L.river leaving the lake makes its own outlet)")
        return out

    @staticmethod
    def _catmull(pts, per: int = 8):
        """The Catmull-Rom WaterRiver's ribbon uses (water_river.gd), so the channel follows its curves.
        Returns [(x, z, u)], u = index into the control points."""
        P = [np.array(p, float) for p in pts]
        out = []
        for k in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
            for i in range(per):
                t = i / per
                q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                           + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
                out.append((float(q[0]), float(q[1]), k + t))
        out.append((float(P[-1][0]), float(P[-1][1]), float(len(P) - 1)))
        return out

    @staticmethod
    def _resample(pts, step: float):
        out = []
        for (ax, az, au), (bx, bz, bu) in zip(pts[:-1], pts[1:]):
            n = max(1, int(math.hypot(bx - ax, bz - az) / step))
            for i in range(n):
                t = i / n
                out.append((ax + (bx - ax) * t, az + (bz - az) * t, au + (bu - au) * t))
        out.append(pts[-1])
        return out

    def _near_course(self, river: dict, pts, margin: float = 2.0) -> bool:
        hw = river["width"] / 2 + margin
        cx = [p[0] for p in river["points"]]; cz = [p[1] for p in river["points"]]
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            for k in range(len(cx) - 1):   # segment-segment closeness, coarse: sample the path segment
                n = max(1, int(math.hypot(bx - ax, bz - az) / 2))
                for i in range(n + 1):
                    px, pz = ax + (bx - ax) * i / n, az + (bz - az) * i / n
                    dx, dz = cx[k + 1] - cx[k], cz[k + 1] - cz[k]
                    t = min(max(((px - cx[k]) * dx + (pz - cz[k]) * dz) / max(dx * dx + dz * dz, 1e-9), 0), 1)
                    if math.hypot(px - cx[k] - t * dx, pz - cz[k] - t * dz) < hw:
                        return True
        return False

    def river(self, h: np.ndarray, points, width: float = 3.0, depth: float = 0.3, profile=None, bank: float = 0.7,
              sill: float = 0.2, sill_len: float = 8.0, paint: float = 0.85, name: str = "river") -> np.ndarray:
        """Cut a river channel along `points` [(x, z), ...], flowing first -> last: `width` m of water, the
        bed `depth` m under the surface at the centre, banks rising at `bank` (rise / run) to meet the
        ground. Cut only, never fill. Call it AFTER L.path, so fords stay wet (a path laid after it fills
        the channel, and you are told).
        Bed: `profile` = one bed height per point (interpolated along the course) or a function (x, z) -> bed
        height (e.g. `lambda x, z: np.interp(z, Z, H)`), else the ground along the
        course (smoothed over 6 m) never rising downstream, `depth` + 0.3 m under it.
        A first point inside an L.lake: no cut inside the lake, then an outlet sill `sill_len` m long at the
        lake's level - `sill` (WaterLake's fill stops at a lip shallower than its own `sill` 0.3, so a
        shorter or deeper sill lets the lake run on down the channel), then the bed falls. A last point
        inside a lake or under the sea needs nothing more (the ribbon fades out on the water).
        `paint`: stony bed painted (layer B) under the water. Scaffold: `[[river]] name = "<name>"`
        (points, width and depth from height.json), `[[fall]] river = "<name>"` at its end."""
        pts = [(float(a), float(b)) for a, b in points]
        if len(pts) < 2:
            raise SystemExit(f"river {name!r}: needs at least two points")
        st = self._resample(self._catmull(pts), 0.7)
        sx = np.array([p[0] for p in st]); sz = np.array([p[1] for p in st]); su = np.array([p[2] for p in st])
        ds = np.hypot(np.diff(sx), np.diff(sz))
        s = np.concatenate([[0.0], np.cumsum(ds)])
        g = np.array([self.sample(h, a, b) for a, b in zip(sx, sz)])
        inside = np.zeros(len(st), bool)
        for lk in self.lakes:
            inside |= self._ellipse_r(lk, sx, sz) < 1.0
        src = next((lk for lk in self.lakes if self._ellipse_r(lk, *pts[0]) < 1.0), None)
        if callable(profile):
            bed = np.array([float(profile(a, b)) for a, b in zip(sx, sz)])
        elif profile is not None:
            prof = [float(v) for v in profile]
            if len(prof) != len(pts):
                raise SystemExit(f"river {name!r}: profile needs one bed height per point ({len(pts)})")
            bed = np.interp(su, np.arange(len(pts)), prof)
        else:
            w = max(1, int(round(3.0 / 0.7)))
            gp = np.pad(g, w, mode="edge")
            c = np.cumsum(np.concatenate([[0.0], gp]))
            gs = (c[2 * w + 1:] - c[:-2 * w - 1]) / (2 * w + 1)
            bed = gs - depth - 0.3
        shore = None
        if src is not None:
            out = np.nonzero(~inside)[0]
            if len(out):
                shore = int(out[0])
                sl = (s >= s[shore]) & (s <= s[shore] + sill_len)
                bed = np.where(sl, src["level"] - sill, bed)
                lo = g[sl].min() if sl.any() else np.inf
                if lo < src["level"] - 0.28:
                    print(f"warning: river {name!r}: the ground at {src['name']!r}'s outlet is {lo:.2f} m, {src['level'] - lo:.2f} m "
                          f"under the level: WaterLake's fill (sill 0.3) will run on down the channel (raise the rim there)")
        # never rising downstream (from the sill, or the source)
        start = shore if shore is not None else 0
        bed[start:] = np.minimum.accumulate(bed[start:])
        hw = width / 2
        reach = hw + 24
        n, res, half = self.n, self.res, self.size / 2
        cut = h.astype(np.float32, copy=True)
        wet = np.zeros_like(self.paint_b)
        for k in range(len(st)):
            if inside[k]:   # in a lake: its basin is the bed
                continue
            cx, cz = sx[k], sz[k]
            i0, i1 = max(int((cx - reach + half) / res), 0), min(int((cx + reach + half) / res) + 1, n)
            j0, j1 = max(int((cz - reach + half) / res), 0), min(int((cz + reach + half) / res) + 1, n)
            if i0 >= i1 or j0 >= j1:
                continue
            d = np.hypot(self.x[j0:j1, i0:i1] - cx, self.z[j0:j1, i0:i1] - cz)
            tgt = bed[k] + depth * smooth(0.25 * hw, hw, d) + np.maximum(d - hw, 0) * bank
            cut[j0:j1, i0:i1] = np.minimum(cut[j0:j1, i0:i1], tgt)
            wet[j0:j1, i0:i1] = np.maximum(wet[j0:j1, i0:i1], 1 - smooth(hw * 0.6, hw + 1.5, d))
        self.wet = np.maximum(self.wet, wet)
        if paint:
            self.paint_b = np.maximum(self.paint_b, wet * paint)
        ctrl = [float(np.interp(k, su, bed)) for k in range(len(pts))]
        self.rivers = [r for r in self.rivers if r["name"] != name] + [{
            "name": name, "points": [list(p) for p in pts], "width": float(width), "depth": float(depth),
            "bed": [round(v, 3) for v in ctrl], "from_lake": src["name"] if src else None}]
        drop = bed[start] - bed[-1]
        self.profiles.append(f"river {name}: {s[-1]:.0f} m, bed {bed[start]:.1f} -> {bed[-1]:.1f} m (falls {drop:.1f} m)"
                             + (f", from lake {src['name']} over a {sill_len:.0f} m sill at {src['level'] - sill:.2f} m" if src else ""))
        return cut

    def mark(self, name: str, x: float, z: float) -> None:
        self.marks.append((name, x, z))

    # ---- output
    def cover(self, base: float = 0.45, edge: float = 1.0, edge_m: float = 3.0) -> np.ndarray:
        """Ground-cover density 0..1 (Terrain `grass` keeps a card with this probability): `base` in the
        open, `edge` along both sides of every path (out to `edge_m` m past the worn track), almost none
        on the track itself. Multiply it by your own fields (less on rock, more in hollows)."""
        hw = self.path_w / 2
        d = self.path_d
        c = base + (edge - base) * (1 - smooth(hw + 0.8, hw + edge_m, d))
        return c * (0.08 + 0.92 * smooth(hw - 0.3, hw + 0.4, d))

    def save(self, h: np.ndarray, rock: np.ndarray | None = None, worn: np.ndarray | None = None,
             heather: np.ndarray | None = None, cover: np.ndarray | None = None) -> None:
        """Write the height map and the paint map (RGBA: R = layer B, worn ground / peat / paths;
        G = layer C, rock / scree; B = heather tint of layer A; A = ground-cover density, default
        L.cover() with none on rock)."""
        h = np.asarray(h, np.float32)
        if rock is not None:
            self.paint_c = np.maximum(self.paint_c, np.clip(rock, 0, 1))
        if worn is not None:
            self.paint_b = np.maximum(self.paint_b, np.clip(worn, 0, 1))
        tint = np.zeros_like(h) if heather is None else np.clip(heather, 0, 1)
        cov = self.cover() if cover is None else np.clip(cover, 0, 1)
        cov = cov * (1 - self.paint_c) * (1 - self.wet)
        lo, hi = float(h.min()), float(h.max())
        hi = max(hi, lo + 0.01)
        q = np.round((h - lo) / (hi - lo) * 65535).astype("<u2")
        out = self._dir
        out.mkdir(parents=True, exist_ok=True)
        (out / "height.r16").write_bytes(q.tobytes())
        rgba = np.stack([np.clip(self.paint_b, 0, 1), np.clip(self.paint_c, 0, 1), tint, cov], -1)
        self._rgba = rgba
        (out / "paint.rgba8").write_bytes(np.round(rgba * 255).astype(np.uint8).tobytes())
        old = out / "paint.rg8"
        if old.exists():
            old.unlink()
        meta = {"px": self.n, "size_m": self.size, "min": lo, "max": hi, "paint": "paint.rgba8"}
        if self.lakes:
            meta["lakes"] = self.lakes
        if self.rivers:
            meta["rivers"] = self.rivers
        (out / "height.json").write_text(json.dumps(meta, indent=1) + "\n")
        self._saved = (h, lo, hi)

    def preview(self, path: Path, px: int = 1200) -> None:
        h, lo, hi = self._saved
        # hill shade, light from the north-west, 45 degrees up
        gz, gx = np.gradient(h, self.res)
        lx, ly, lz = -0.5, 0.7071, -0.5
        nrm = np.sqrt(gx * gx + gz * gz + 1)
        shade = np.clip((-gx * lx + ly - gz * lz) / nrm, 0, 1)
        t = np.clip((h - (self.water if self.water is not None else lo)) / max(hi - (self.water or 0), 1), 0, 1)
        land = np.stack([0.42 + 0.45 * t, 0.5 + 0.3 * t, 0.32 + 0.4 * t], -1)
        rgb = land * (0.35 + 0.75 * shade[..., None])
        if self.water is not None:
            sea = h < self.water
            rgb[sea] = np.array([0.16, 0.3, 0.42]) * (0.75 + 0.25 * np.clip((h[sea] - lo) / max(self.water - lo, 1), 0, 1))[:, None]
        rgb = np.where(self.paint_b[..., None] > 0.5, rgb * 0.6 + np.array([0.75, 0.62, 0.45]) * 0.4, rgb)
        # contours
        for step, a in ((5.0, 0.18), (25.0, 0.45)):
            b = np.floor(h / step)
            edge = (np.diff(b, axis=0, prepend=b[:1]) != 0) | (np.diff(b, axis=1, prepend=b[:, :1]) != 0)
            rgb[edge & (h > (self.water if self.water is not None else -1e9))] *= 1 - a
        img = Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).resize((px, px), Image.LANCZOS)
        dr = ImageDraw.Draw(img)
        s = px / self.size
        to = lambda x, z: ((x + self.size / 2) * s, (z + self.size / 2) * s)
        for g in np.arange(-self.size / 2, self.size / 2 + 1, 50.0):
            if abs(g) < 1:
                col = (255, 255, 255)
            else:
                col = (90, 90, 90)
            dr.line([to(g, -self.size / 2), to(g, self.size / 2)], fill=col, width=1)
            dr.line([to(-self.size / 2, g), to(self.size / 2, g)], fill=col, width=1)
        w = self.walk / 2
        dr.rectangle([to(-w, -w), to(w, w)], outline=(255, 235, 120), width=2)
        for name, pts in self.paths:
            dr.line([to(*p) for p in pts], fill=(220, 50, 40), width=2)
            dr.text(to(*pts[len(pts) // 2]), name, fill=(255, 120, 100))
        for lk in self.lakes:
            (lx, lz), (rx, rz) = lk["centre"], lk["radii"]
            dr.ellipse([to(lx - rx, lz - rz), to(lx + rx, lz + rz)], outline=(90, 170, 255), width=2)
            dr.text(to(lx, lz), f"{lk['name']} {lk['level']:g}m", fill=(150, 200, 255))
        for rv in self.rivers:
            dr.line([to(*p) for p in rv["points"]], fill=(90, 170, 255), width=2)
            dr.text(to(*rv["points"][len(rv["points"]) // 2]), rv["name"], fill=(150, 200, 255))
        for name, x, z in self.marks:
            cx, cy = to(x, z)
            dr.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255))
            dr.text((cx + 6, cy - 6), f"{name} {self.sample(h, x, z):.0f}m", fill=(255, 255, 255))
        dr.text((8, 8), f"{self.size:.0f} m square, grid 50 m, contours 5/25 m, heights {lo:.1f}..{hi:.1f} m; "
                        f"yellow = walkable {self.walk:.0f} m; north up (-Z)", fill=(255, 255, 255))
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path)
        rgba = getattr(self, "_rgba", None)
        if rgba is not None:   # paint sheet over the walkable square: worn / rock / heather / cover
            w = self.walk / 2
            i0, i1 = (int((self.size / 2 + v) / self.res) for v in (-w, w))
            crop = rgba[i0:i1, i0:i1]
            tiles = []
            for c, tint in enumerate(((0.8, 0.6, 0.4), (0.7, 0.7, 0.75), (0.75, 0.4, 0.55), (0.45, 0.8, 0.35))):
                t = (crop[..., c:c + 1] * np.array(tint) + (1 - crop[..., c:c + 1]) * 0.08) * 255
                im = Image.fromarray(t.astype(np.uint8)).resize((480, 480), Image.BILINEAR)
                ImageDraw.Draw(im).text((6, 6), ("R worn/peat/path", "G rock/scree", "B heather", "A cover")[c], fill=(255, 255, 255))
                tiles.append(im)
            sheet = Image.new("RGB", (960, 960))
            for n, im in enumerate(tiles):
                sheet.paste(im, ((n % 2) * 480, (n // 2) * 480))
            sheet.save(path.parent / "paint.png")


def cmd_landform(args):
    if np is None:
        raise SystemExit("wander landform needs numpy in the CLI's venv: uv pip install --python tools/.venv numpy")
    d = place_dir(args.slug)
    script = d / "terrain" / "landform.py"
    if not script.exists():
        raise SystemExit(f"no {script}: copy places/vista-pilot/terrain/landform.py and edit it")
    made: list[Land] = []

    class _Land(Land):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._dir = script.parent
            made.append(self)

    runpy.run_path(str(script), init_globals={"Land": _Land, "np": np, "smooth": smooth, "math": math})
    if not made or not hasattr(made[-1], "_saved"):
        raise SystemExit("the script must make a Land and call L.save(h)")
    L = made[-1]
    prev = d / "_shots" / "landform" / "preview.png"
    (d / "_shots").mkdir(parents=True, exist_ok=True)
    (d / "_shots" / ".gdignore").touch()   # Godot must not import the previews
    L.preview(prev)
    (prev.parent / "profiles.txt").write_text("\n".join(L.profiles) + "\n")
    h, lo, hi = L._saved
    print(f"height map: {script.parent / 'height.r16'} ({L.n} px, {L.size:.0f} m, {lo:.1f}..{hi:.1f} m)")
    print(f"preview: {prev}")
    for p in L.profiles:
        print("  " + p)
    # the markers and landmarks stand on the map: follow the new ground
    place, layout = d / "place.tscn", d / "layout.toml"
    if place.exists() and layout.exists():
        import argparse
        from .scaffold import cmd_scaffold, scene_unedited
        if scene_unedited(place.read_text()):
            print("re-scaffolding (place.tscn has no hand edits): markers and landmarks follow the new ground")
            cmd_scaffold(argparse.Namespace(slug=args.slug, layout=None, force=False, markers=False))
        else:
            print(f"note: {place.name} has hand edits, so its markers and props keep their old heights: "
                  f"`wander scaffold {args.slug} --markers` re-snaps the markers (or --force once the hand-made "
                  "nodes live in a sub-scene)")


def register(sub):
    p = sub.add_parser("landform", help="run places/<slug>/terrain/landform.py: height map + paint map + preview for Terrain shape \"map\"")
    p.add_argument("slug")
    p.set_defaults(func=cmd_landform)
