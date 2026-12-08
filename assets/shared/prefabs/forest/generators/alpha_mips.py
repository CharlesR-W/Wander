"""Alpha-tested card textures whose mip levels keep their shape: written as uncompressed DDS with our own mips.

Godot's importer builds mips by plain averaging, so a fern's thin leaflets average below the alpha cut and
the frond shrinks to a dark core: at 5-10 m a tuft becomes a blob. A .dds is not imported (Godot's
ResourceFormatDDS loads it as an ImageTexture with the mips in the file), so here every level is
  - averaged premultiplied (no dark fringe), then
  - alpha-scaled so the fraction of texels at or above `cut` matches level 0 (coverage-preserving mips,
    Castano 2010): silhouettes keep their area and their gaps instead of thinning to nothing, and
  - colour-bled into the transparent texels (bilinear sampling at the cut edge never picks up black).

    from alpha_mips import write_card       # write_card(path, rgba_float_HxWx4, cut=0.5)
"""
import struct

import numpy as np


def _bleed(rgb: np.ndarray, a: np.ndarray, rounds: int = 16) -> np.ndarray:
    filled = a > 0.02
    acc = np.where(filled[..., None], rgb, 0.0)
    w = filled.astype(np.float32)
    for _ in range(rounds):
        if w.min() > 0:
            break
        acc2 = np.zeros_like(acc); w2 = np.zeros_like(w)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc2 += np.roll(acc * w[..., None], (dy, dx), (0, 1)); w2 += np.roll(w, (dy, dx), (0, 1))
        grow = (w == 0) & (w2 > 0)
        acc = np.where(grow[..., None], acc2 / np.maximum(w2, 1e-6)[..., None], acc)
        w = np.where(grow, 1.0, w)
    mean = (rgb * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6)
    return np.where(w[..., None] > 0, acc, mean)


def _coverage(a: np.ndarray, cut: float) -> float:
    return float((a >= cut).mean())


def _match_coverage(a: np.ndarray, target: float, cut: float) -> np.ndarray:
    lo, hi = 0.25, 8.0
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        if _coverage(np.clip(a * mid, 0, 1), cut) < target:
            lo = mid
        else:
            hi = mid
    return np.clip(a * 0.5 * (lo + hi), 0, 1)


def build_mips(img: np.ndarray, cut: float = 0.5) -> list:
    """img: HxWx4 float 0..1 (straight alpha), H and W powers of two. Returns uint8 RGBA levels."""
    rgb, a = img[..., :3], img[..., 3]
    target = _coverage(a, cut)
    levels = []
    pm = np.concatenate([rgb * a[..., None], a[..., None]], -1)
    cur_a = a
    while True:
        h, w = pm.shape[:2]
        al = pm[..., 3]
        col = pm[..., :3] / np.maximum(al, 1e-6)[..., None]
        sa = cur_a if not levels else _match_coverage(al, target, cut)
        col = _bleed(np.clip(col, 0, 1), sa)
        levels.append((np.concatenate([np.clip(col, 0, 1), sa[..., None]], -1) * 255 + 0.5).astype(np.uint8))
        if h == 1 and w == 1:
            break
        # 2x2 average of the premultiplied level (Godot's size rule: max(1, n >> 1))
        nh, nw = max(1, h // 2), max(1, w // 2)
        p = pm
        if h > 1:
            p = 0.5 * (p[0::2] + p[1::2])
        if w > 1:
            p = 0.5 * (p[:, 0::2] + p[:, 1::2])
        pm = p.reshape(nh, nw, 4)
    return levels


def write_dds(path, mips: list) -> None:
    """Uncompressed 32-bit DDS (B8G8R8A8) with the given mip chain (level 0 first)."""
    h, w = mips[0].shape[:2]
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000 | 0x20000     # caps height width pitch pixelformat mipmapcount
    pf = struct.pack("<II4sIIIII", 32, 0x41, b"\0\0\0\0", 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    caps = 0x1000 | 0x400000 | 0x8                         # texture, mipmap, complex
    hdr = struct.pack("<IIIIIII", 124, flags, h, w, w * 4, 0, len(mips)) + b"\0" * 44 + pf
    hdr += struct.pack("<IIIII", caps, 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"DDS " + hdr)
        for m in mips:
            f.write(np.ascontiguousarray(m[..., [2, 1, 0, 3]]).tobytes())


def write_card(path, img: np.ndarray, cut: float = 0.5) -> list:
    mips = build_mips(img, cut)
    write_dds(path, mips)
    return mips
