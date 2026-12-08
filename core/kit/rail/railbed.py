"""Rail formation for a landform script (docs/recipes/rail-ride.md): one source of truth for a RailLine.

In places/<slug>/terrain/landform.py, after shaping the land and before L.save:

    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "core/kit/rail"))
    import railbed
    line = railbed.Line(L, [(x, z), ...], heights=[64, None, ..., 56], name="main")
    line.tunnel("spur", (x, z), (x, z))          # portal to portal (nearest points on the line)
    line.viaduct("ravine", (x, z), (x, z))       # abutment to abutment
    line.halt("Upper Halt", (x, z), side=-1)     # side +1 = left of the direction of travel, -1 right
    line.marker("mid-lake", (x, z))              # the car emits passed("mid-lake") here
    h = line.cut(h)                              # bed, cuttings, embankments, halt pads, tunnel slot
    ... footpaths (L.path) may follow; then
    cover = cover * line.bare                    # no grass on the ballast or in the tunnel slot
    line.save(h)                                 # terrain/rail_<name>.json + the long section PNG
    L.save(h, ...)

The line: a centripetal Catmull-Rom curve through the control points, sampled every 0.5 m. `heights`
gives the rail-head height (m) at each control point, or None there for "the ground, smoothed"; the
profile is interpolated along the line and eased over `vertical_m` (a vertical curve). `cut()` holds a
formation shelf `bed` m wide each side under the ballast (`depth` m below the rail head), cuts the
uphill side at `cut_slope` (rise/run) and fills the downhill side at `fill_slope`, so a ledge on a slope
becomes a cutting plus an embankment. Viaduct ranges are left alone (the valley stays; the RailLine
builds piers down to it and abutments over the bank ends). Tunnel ranges cut a slot `slot` m each side
down to the formation (a heightfield can't be hollow): the RailLine lines the slot with an arched tube
and covers it with a rock cap that follows the hill as it was before the slot (recorded here). The ends
of the slot are hidden by the portal faces. Halts widen the shelf on their side for the platform.

rail_<name>.json (read by core/kit/rail/rail_line.gd `line_file`): points [[x, y, z]] every 2 m (y =
rail head), the structures and halts by distance along the line `s`, ground heights across the line at
`ground_offsets` for each point (piers, poles), and the tunnels' cap heights.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np


def _smooth(e0, e1, a):
    t = np.clip((np.asarray(a, dtype=np.float64) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _catmull(pts, per=40, alpha=0.5):
    """Centripetal Catmull-Rom through pts (no cusps, no overshoot loops)."""
    P = [np.array(p, float) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
        t0 = 0.0
        t1 = t0 + max(np.linalg.norm(p1 - p0), 1e-6) ** alpha
        t2 = t1 + max(np.linalg.norm(p2 - p1), 1e-6) ** alpha
        t3 = t2 + max(np.linalg.norm(p3 - p2), 1e-6) ** alpha
        for i in range(per):
            t = t1 + (t2 - t1) * i / per
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append(((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2, k - 1 + i / per))
    out.append((P[-2], len(pts) - 1.0))
    return out


class Line:
    def __init__(self, L, points, heights=None, name: str = "main", step: float = 0.5, vertical_m: float = 40.0,
                 depth: float = 0.55, bed: float = 2.4, cut_slope: float = 1.6, fill_slope: float = 0.75,
                 slot: float = 4.4):
        self.L, self.name, self.depth, self.bed = L, name, depth, bed
        self.cut_slope, self.fill_slope, self.slot = cut_slope, fill_slope, slot
        self.ctrl = [(float(a), float(b)) for a, b in points]
        if len(self.ctrl) < 2:
            raise SystemExit(f"rail {name!r}: needs at least two points")
        dense = _catmull(self.ctrl)
        xy = np.array([d[0] for d in dense])
        u = np.array([d[1] for d in dense])
        seg = np.hypot(*np.diff(xy, axis=0).T)
        s = np.concatenate([[0.0], np.cumsum(seg)])
        self.length = float(s[-1])
        n = max(2, int(self.length / step) + 1)
        self.s = np.linspace(0.0, self.length, n)
        self.x = np.interp(self.s, s, xy[:, 0])
        self.z = np.interp(self.s, s, xy[:, 1])
        self.u = np.interp(self.s, s, u)           # control-point index along the line
        tx, tz = np.gradient(self.x), np.gradient(self.z)
        tl = np.hypot(tx, tz)
        self.tx, self.tz = tx / tl, tz / tl
        self._heights = heights
        self._vertical = vertical_m
        self.tunnels: list[dict] = []
        self.viaducts: list[dict] = []
        self.halts: list[dict] = []
        self.markers: list[dict] = []
        self.y = None
        self._cap: dict = {}

    # ---- positions along the line
    def s_at(self, p) -> float:
        """Distance along the line of the nearest point to p = (x, z), or p itself if it is a number."""
        if isinstance(p, (int, float)):
            return float(p)
        i = int(np.argmin(np.hypot(self.x - p[0], self.z - p[1])))
        return float(self.s[i])

    def tunnel(self, name: str, a, b) -> None:
        s0, s1 = sorted((self.s_at(a), self.s_at(b)))
        self.tunnels.append({"name": name, "from": s0, "to": s1})

    def viaduct(self, name: str, a, b, span: float = 12.5, parapet: float = 0.97) -> None:
        """Stone arches from a to b; `span` m per arch (pier centre to pier centre). Over a valley the default;
        low over water (a causeway) 5-7 m reads better: small arches just clear of the surface. `parapet`: height of the
        coping over the rail head (0.97 a wall; 0.3-0.4 a low kerb of big blocks, open to the water)."""
        s0, s1 = sorted((self.s_at(a), self.s_at(b)))
        self.viaducts.append({"name": name, "from": s0, "to": s1, "span": float(span), "parapet": float(parapet)})

    def marker(self, name: str, at) -> None:
        """A named point: the car emits passed(name) as it goes by (core/kit/rail/line_car.gd), for events."""
        self.markers.append({"name": name, "s": self.s_at(at)})

    def halt(self, name: str, at, side: int = -1, length: float = 12.0, width: float = 3.0, piers: bool = False) -> None:
        """A stop: the car's centre halts at `at`; the platform (`length` x `width` m, flush with the car's deck)
        is on `side` (+1 left of travel, -1 right), with 6.5 m ramps down to the cess at both ends. `piers`:
        a deck on stone piers down to the ground or lake bed, railed round, no ramps and no pad cut for it
        (a halt on a viaduct or out on the water: the viaduct leaves a gap in its parapet there)."""
        self.halts.append({"name": name, "s": self.s_at(at), "side": int(side), "length": float(length), "width": float(width),
                           "piers": bool(piers)})

    def _kind(self) -> np.ndarray:
        k = np.zeros(len(self.s), np.int8)
        for v in self.viaducts:
            k[(self.s >= v["from"]) & (self.s <= v["to"])] = 1
        for t in self.tunnels:
            k[(self.s >= t["from"]) & (self.s <= t["to"])] = 2
        return k

    # ---- profile
    def _profile(self, h) -> np.ndarray:
        L = self.L
        g = np.array([L.sample(h, a, b) for a, b in zip(self.x, self.z)]) + self.depth
        w = max(1, int(30 / (self.s[1] - self.s[0]) / 2))
        gp = np.pad(g, w, mode="edge")
        c = np.cumsum(np.concatenate([[0.0], gp]))
        gs = (c[2 * w + 1:] - c[:-2 * w - 1]) / (2 * w + 1)
        hs = self._heights
        if hs is None:
            y = gs
        else:
            if len(hs) != len(self.ctrl):
                raise SystemExit(f"rail {self.name!r}: heights needs one value (or None) per point ({len(self.ctrl)})")
            # given heights at their control points; None = the smoothed ground there
            ks = np.arange(len(self.ctrl), dtype=float)
            vals = []
            for k, v in enumerate(hs):
                i = int(np.argmin(np.abs(self.u - k)))
                vals.append(float(v) if v is not None else float(gs[i]))
            y = np.interp(self.u, ks, vals)
        w = max(1, int(self._vertical / (self.s[1] - self.s[0]) / 2))
        for _ in range(2):
            yp = np.pad(y, w, mode="edge")
            c = np.cumsum(np.concatenate([[0.0], yp]))
            y = (c[2 * w + 1:] - c[:-2 * w - 1]) / (2 * w + 1)
        return y

    # ---- earthworks
    def cut(self, h: np.ndarray) -> np.ndarray:
        """Cut and fill the formation into h (returns new heights). Call after the land is shaped."""
        L = self.L
        self.y = self._profile(h)
        f = self.y - self.depth
        kind = self._kind()
        nx, nz = self.tz, -self.tx                       # left normal (x east, z south: travelling north, left is west)
        # platform side widening
        hw_l = np.full(len(self.s), self.bed)
        hw_r = np.full(len(self.s), self.bed)
        for ht in self.halts:
            if ht.get("piers"):
                continue
            span = np.abs(self.s - ht["s"]) <= ht["length"] / 2 + 9.5     # platform, 6.5 m ramps and a landing
            extra = 1.0 + ht["width"] + 1.6
            if ht["side"] > 0:
                hw_l[span] = np.maximum(hw_l[span], extra)
            else:
                hw_r[span] = np.maximum(hw_r[span], extra)
        # tunnel caps: the hill across the slot before it is cut
        offs = np.arange(-8.0, 8.01, 1.0)
        for t in self.tunnels:
            idx = np.nonzero((self.s >= t["from"] - 1.0) & (self.s <= t["to"] + 1.0))[0][::4]   # every 2 m
            caps = [[round(L.sample(h, self.x[i] + o * nx[i], self.z[i] + o * nz[i]), 3) for o in offs] for i in idx]
            t["cap"] = {"offsets": offs.tolist(), "s": [round(float(self.s[i]), 3) for i in idx], "heights": caps}
            t["cover_min"] = float(min(min(row[6:11]) for row in caps) - (self.y[idx].max()))
        n, res, half = L.n, L.res, L.size / 2
        reach = 46.0
        best = np.full(h.shape, np.inf)
        tgt = h.astype(np.float64).copy()
        out = h.astype(np.float64).copy()
        worn = np.zeros(h.shape)
        bare = np.ones(h.shape)
        for i in range(len(self.s)):
            cx, cz = self.x[i], self.z[i]
            i0, i1 = max(int((cx - reach + half) / res), 0), min(int((cx + reach + half) / res) + 1, n)
            j0, j1 = max(int((cz - reach + half) / res), 0), min(int((cz + reach + half) / res) + 1, n)
            if i0 >= i1 or j0 >= j1:
                continue
            dx = L.x[j0:j1, i0:i1] - cx
            dz = L.z[j0:j1, i0:i1] - cz
            d = np.hypot(dx, dz)
            m = d < best[j0:j1, i0:i1]
            if not m.any():
                continue
            lat = dx * nx[i] + dz * nz[i]
            along = dx * self.tx[i] + dz * self.tz[i]
            hb = h[j0:j1, i0:i1]
            if kind[i] == 1:
                t_new = hb
            elif kind[i] == 2:
                t_new = np.where(np.abs(lat) <= self.slot, np.minimum(hb, f[i] - 0.05), hb)
                bare[j0:j1, i0:i1] = np.where(m, np.minimum(bare[j0:j1, i0:i1], _smooth(self.slot, self.slot + 1.0, np.abs(lat))),
                                              bare[j0:j1, i0:i1])
                worn[j0:j1, i0:i1] = np.where(m, np.maximum(worn[j0:j1, i0:i1], 1 - _smooth(self.slot - 0.5, self.slot + 0.5, np.abs(lat))),
                                              worn[j0:j1, i0:i1])
            else:
                hw = np.where(lat > 0, hw_l[i], hw_r[i])
                e = np.hypot(np.maximum(np.abs(lat) - hw, 0.0), np.maximum(np.abs(along) - 0.3, 0.0))
                t_new = np.clip(hb, f[i] - e * self.fill_slope, f[i] + e * self.cut_slope)
                worn[j0:j1, i0:i1] = np.where(m, np.maximum(worn[j0:j1, i0:i1],
                                                           1 - _smooth(1.6, 2.6, np.hypot(lat, np.maximum(np.abs(along) - 0.3, 0)))), worn[j0:j1, i0:i1])
                bare[j0:j1, i0:i1] = np.where(m, np.minimum(bare[j0:j1, i0:i1], _smooth(1.7, 2.3, np.abs(lat))), bare[j0:j1, i0:i1])
            best[j0:j1, i0:i1] = np.where(m, d, best[j0:j1, i0:i1])
            out[j0:j1, i0:i1] = np.where(m, t_new, out[j0:j1, i0:i1])
        self._raw = h
        self.bare = bare.astype(np.float32)   # 0 under the ballast and in tunnel slots: multiply the cover by it
        # paint: the bed is worn ground (layer B); the cover thickens along it like a path's edges
        L.paint_b = np.maximum(L.paint_b, (worn * 0.9).astype(np.float32))
        L.path_d = np.minimum(L.path_d, np.where(np.isfinite(best), np.maximum(best - 0.6, 0), np.inf).astype(np.float32))
        L.paths.append((f"rail {self.name}", self.ctrl))
        for ht in self.halts:
            i = int(np.argmin(np.abs(self.s - ht["s"])))
            L.mark(ht["name"], float(self.x[i]), float(self.z[i]))
        for t in self.tunnels:
            for key in ("from", "to"):
                i = int(np.argmin(np.abs(self.s - t[key])))
                L.mark(f"{t['name']} portal", float(self.x[i]), float(self.z[i]))
        # report
        g = np.abs(np.diff(self.y)) / np.diff(self.s)
        ang = np.unwrap(np.arctan2(self.tz, self.tx))
        k = np.abs(np.gradient(ang, self.s))
        rmin = 1.0 / max(k[5:-5].max(), 1e-6) if len(k) > 10 else float("inf")
        cut_d = (h - out).max()
        fill_d = (out - h).max()
        msg = (f"rail {self.name}: {self.length:.0f} m, rail head {self.y[0]:.1f} -> {self.y[-1]:.1f} m, steepest grade "
               f"{g.max() * 100:.1f}%, tightest curve radius {rmin:.0f} m, deepest cut {cut_d:.1f} m, highest fill {fill_d:.1f} m")
        L.profiles.append(msg)
        for t in self.tunnels:
            L.profiles.append(f"  tunnel {t['name']}: s {t['from']:.0f}-{t['to']:.0f} m ({t['to'] - t['from']:.0f} m), least hill over the rail "
                              f"{t['cover_min']:.1f} m (the lining needs ~6.2)")
            if t["cover_min"] < 6.2:
                print(f"warning: tunnel {t['name']!r}: the hill is only {t['cover_min']:.1f} m over the rail somewhere: "
                      "move the portals in or raise the hill; the cap is raised to clear the lining there")
        for v in self.viaducts:
            i = (self.s >= v["from"]) & (self.s <= v["to"])
            low = min(L.sample(h, a, b) for a, b in zip(self.x[i], self.z[i]))
            L.profiles.append(f"  viaduct {v['name']}: s {v['from']:.0f}-{v['to']:.0f} m ({v['to'] - v['from']:.0f} m), "
                              f"{self.y[i].max() - low:.0f} m over the valley floor")
        for ht in self.halts:
            L.profiles.append(f"  halt {ht['name']}: s {ht['s']:.0f} m, side {'left' if ht['side'] > 0 else 'right'}")
        return out.astype(np.float32)

    # ---- output
    def save(self, h: np.ndarray, ground_offsets=(-8, -6, -4.5, -3.2, -2, 0, 2, 3.2, 4.5, 6, 8)) -> Path:
        """Write terrain/rail_<name>.json from the final height map (call just before L.save)."""
        if self.y is None:
            raise SystemExit(f"rail {self.name!r}: call line.cut(h) before line.save(h)")
        L = self.L
        idx = np.arange(0, len(self.s), 4)
        if idx[-1] != len(self.s) - 1:
            idx = np.append(idx, len(self.s) - 1)
        nx, nz = self.tz, -self.tx   # left normal
        pts, ground = [], []
        for i in idx:
            pts.append([round(float(self.x[i]), 3), round(float(self.y[i]), 3), round(float(self.z[i]), 3)])
            ground.append([round(L.sample(h, self.x[i] + o * nx[i], self.z[i] + o * nz[i]), 2) for o in ground_offsets])
        meta = {"name": self.name, "length": round(self.length, 3), "depth": self.depth,
                "points": pts, "ground_offsets": list(ground_offsets), "ground": ground,
                "tunnels": self.tunnels, "viaducts": self.viaducts, "halts": self.halts, "markers": self.markers}
        out = L._dir / f"rail_{self.name}.json"
        out.write_text(json.dumps(meta) + "\n")
        print(f"rail line: {out} ({self.length:.0f} m, {len(self.halts)} halts, {len(self.tunnels)} tunnels, {len(self.viaducts)} viaducts)")
        try:
            self._section(h, L._dir.parent / "_shots" / "landform" / f"rail_{self.name}.png")
        except Exception as e:   # the PNG is a convenience
            print(f"note: no long section ({e})")
        return out

    def _section(self, h, path: Path, W: int = 1600, H: int = 420) -> None:
        from PIL import Image, ImageDraw
        L = self.L
        g0 = np.array([L.sample(self._raw, a, b) for a, b in zip(self.x, self.z)])
        g1 = np.array([L.sample(h, a, b) for a, b in zip(self.x, self.z)])
        lo = min(g0.min(), g1.min(), self.y.min()) - 3
        hi = max(g0.max(), g1.max(), self.y.max()) + 3
        sx = lambda s: 40 + (W - 60) * s / self.length
        sy = lambda y: H - 30 - (H - 60) * (y - lo) / (hi - lo)
        im = Image.new("RGB", (W, H), (24, 26, 30))
        dr = ImageDraw.Draw(im)
        for v in self.viaducts:
            dr.rectangle([sx(v["from"]), 20, sx(v["to"]), H - 30], fill=(60, 52, 30))
        for t in self.tunnels:
            dr.rectangle([sx(t["from"]), 20, sx(t["to"]), H - 30], fill=(55, 30, 30))
        for y in np.arange(math.floor(lo / 10) * 10, hi, 10):
            dr.line([(40, sy(y)), (W - 20, sy(y))], fill=(45, 48, 54))
            dr.text((4, sy(y) - 6), f"{y:.0f}", fill=(140, 140, 140))
        dr.line([(sx(a), sy(b)) for a, b in zip(self.s, g0)], fill=(110, 110, 110), width=1)
        dr.line([(sx(a), sy(b)) for a, b in zip(self.s, g1)], fill=(120, 190, 110), width=2)
        dr.line([(sx(a), sy(b)) for a, b in zip(self.s, self.y)], fill=(230, 80, 60), width=2)
        for ht in self.halts:
            dr.line([(sx(ht["s"]), 20), (sx(ht["s"]), H - 30)], fill=(240, 220, 120))
            dr.text((sx(ht["s"]) + 4, 22), ht["name"], fill=(240, 220, 120))
        dr.text((40, H - 22), f"rail {self.name}: long section, {self.length:.0f} m. red = rail head, green = ground after the cut, "
                              f"grey = before; brown = viaduct, dark red = tunnel; 10 m lines", fill=(220, 220, 220))
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)
