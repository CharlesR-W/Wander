"""Slate and chalk: turns drawn masks into a worked-on blackboard texture (numpy)."""
import numpy as np, cairo
from scipy import ndimage as ndi
from PIL import Image

def noise(h, w, scale, seed, oct=4, ax=1.0):
    """smooth fractal noise 0..1; scale = largest feature in px, ax = stretch along x"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.0; t = 0
    for o in range(oct):
        s = max(scale / 2 ** o, 1.0); gh, gw = int(h / s) + 3, int(w / (s * ax)) + 3
        g = r.random((gh, gw)).astype(np.float32); im = Image.fromarray(g).resize((int(gw * s * ax) + 1, int(gh * s) + 1), Image.BICUBIC)
        out += a * np.asarray(im)[:h, :w]; t += a; a *= .55
    out /= t; lo, hi = np.percentile(out[::4, ::4], [1, 99]); return np.clip((out - lo) / (hi - lo), 0, 1)

def layer(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_A8, w, h); return s, cairo.Context(s)
def arr(s):
    return np.ndarray((s.get_height(), s.get_stride()), np.uint8, s.get_data())[:, :s.get_width()].astype(np.float32) / 255

WHITE = np.array([.90, .90, .86], np.float32); YELLOW = np.array([.93, .78, .36], np.float32); RED = np.array([.86, .42, .36], np.float32); BLUE = np.array([.50, .68, .86], np.float32)

def grain(mask, seed, hard=.55, soft=.9):
    """chalk takes on the high points of the slate: a mask eaten by fine tooth and slow pressure changes"""
    h, w = mask.shape; r = np.random.default_rng(seed)
    f = ndi.gaussian_filter(r.random((h, w)).astype(np.float32), .75); f = (f - f.mean()) / f.std()
    p = noise(h, w, 90, seed + 1, 3)
    t = ndi.gaussian_filter(mask, .7); return np.clip(t * 1.25 - np.clip(hard + .22 * f - .42 * p, 0, 1) * (1.15 - t * .55), 0, 1) ** .8 * soft

def smear(mask, ang, length, seed):
    """a cloth or eraser dragged along `ang` degrees"""
    k = int(length) | 1; ker = np.zeros((k, k), np.float32); c = k // 2; a = np.deg2rad(ang)
    for t in np.linspace(-c, c, k * 2): ker[int(round(c + t * np.sin(a))), int(round(c + t * np.cos(a)))] = 1
    ker /= ker.sum(); s = 4
    sm = np.asarray(Image.fromarray(mask).resize((mask.shape[1] // s, mask.shape[0] // s), Image.BOX))
    k2 = max(3, k // s) | 1; ker = np.asarray(Image.fromarray(ker).resize((k2, k2), Image.BOX)); ker = ker / ker.sum()
    out = ndi.convolve(sm, ker, mode="nearest"); return np.asarray(Image.fromarray(out).resize(mask.shape[::-1], Image.BICUBIC))

def board(w, h, layers, ghosts=(), seed=1, wipes=(), ppm=1400, base=(.072, .082, .080)):
    """layers: [(mask, colour)], ghosts: [(mask, strength, angle)] half-erased writing, wipes: [(x0,y0,x1,y1,width px,strength)]"""
    b = np.asarray(base, np.float32); n1 = noise(h, w, 700, seed, 5, 2.2); n2 = noise(h, w, 60, seed + 5, 3, 7.0); n3 = noise(h, w, 5, seed + 9, 2)
    dust = .045 * n1 + .022 * n2 + .006 * n3
    for g, k, a in ghosts:
        dust += k * (.13 * grain(g, seed + 20, .62) + .30 * smear(g, a, ppm * .09, seed) + .10 * ndi.gaussian_filter(g, 5))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for x0, y0, x1, y1, r, k in wipes:   # eraser strokes: a clean middle with chalk pushed to the two edges, or a dusty swathe
        dx, dy = x1 - x0, y1 - y0; L = np.hypot(dx, dy); t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L ** 2, 0, 1)
        d = np.hypot(xx - x0 - t * dx, yy - y0 - t * dy) + (n2 - .5) * r * .15; u = d / r
        dust = dust * (1 - .6 * np.clip(1.1 - u, 0, 1)) + k * (np.exp(-((u - 1) / .09) ** 2) * .22 + np.clip(1.05 - u, 0, .5) * 1.1) * (.35 + .65 * n2)
    del xx, yy
    im = b * (1 + .25 * (n3[..., None] - .5)) + np.clip(dust, 0, .6)[..., None] * np.array([.94, .98, .96], np.float32)
    for m, col in layers:
        g = grain(m, seed + 31); g = np.maximum(g, .10 * ndi.gaussian_filter(m, 2.2))[..., None]; im = im * (1 - g) + np.asarray(col) * g
        im += .035 * ndi.gaussian_filter(m, 14)[..., None]
    # chalk fallen toward the ledge
    f = np.linspace(0, 1, h, dtype=np.float32)[:, None] ** 14; im += (.05 * f * n2)[..., None]
    return np.clip(im, 0, 1)

def save(im, path):
    """im is in sRGB display values"""
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(path, quality=93, subsampling=0)
    imp(path)
def imp(path, mip=True):
    open(path + ".import", "w").write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=true\nmipmaps/generate=true\nmipmaps/limit=-1\nprocess/fix_alpha_border=true\ndetect_3d/compress_to=0\n')
