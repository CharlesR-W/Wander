"""The two ranges: the real terrain under the ship (parts/storm height map) and the ghost range made from it,
plus the magnetic field the ghost range makes at flight level. Cached arrays, 16.384 km periodic tile."""
import numpy as np, json, os
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "../../../parts/storm/tex/")
L = 16384.0; N = 1024; D = L / N
def load():
    c = os.path.join(HERE, "ranges.npz")
    if os.path.exists(c): z = np.load(c); return {k: z[k] for k in z.files}
    m = json.load(open(T + "height.json")); n = m["size"]
    H = np.fromfile(T + "height.r16", "<u2").reshape(n, n).astype(np.float32) / 65535 * (m["max"] - m["min"]) + m["min"]
    H = H.reshape(N, 2, N, 2).mean((1, 3)); H = np.maximum(H, 0)
    # ghost: nearly the same range in the west, slipping away eastward (up to 1.9 km E, 1.2 km N), then rebuilt at the disputed places
    yy, xx = np.meshgrid(np.arange(N), np.arange(N), indexing="ij"); u = xx / N * 2 * np.pi; v = yy / N * 2 * np.pi
    k = .5 - .5 * np.cos(u - .55 + .35 * np.sin(v)); k = k ** 1.5
    G = ndi.map_coordinates(H, [yy + k * 1200 / D, xx - k * 1900 / D], order=1, mode="grid-wrap"); G = ndi.gaussian_filter(G, 1.6, mode="wrap")
    k0 = k
    # The Absentee: a whole mountain standing on the flat eastern ice, built from the crags of the highest visible peak
    q = int(1350 / D); cy, cx = int(860 / D), int(4760 / D); P = np.roll(H, (q - cy, q - cx), (0, 1))[:2 * q, :2 * q]; P = np.rot90(P, 1)
    a = np.arange(2 * q) - q; r = np.hypot(a[:, None], a[None]) / q; w = np.clip(1 - r, 0, 1) ** 1.1; gy, gx = int(11950 / D) - q, int(14300 / D) - q
    G[gy:gy + 2 * q, gx:gx + 2 * q] += np.clip(P - 700, 0, None) * w * 1.25 + 120 * w
    np.savez(c, H=H, G=G, k=k0); return dict(H=H, G=G, k=k0)
def field(G, h=650.0):
    """(b_up, b_x, b_y) at height h above the ghost crests, scaled so the strongest anomaly is 17 mT = 170 gauss"""
    kx = np.fft.fftfreq(N, D)[None] * 2 * np.pi; ky = np.fft.fftfreq(N, D)[:, None] * 2 * np.pi; k = np.hypot(kx, ky); k[0, 0] = 1
    F = np.fft.fft2(G) * k * np.exp(-k * h); F[0, 0] = 0; r = lambda a: np.fft.ifft2(a).real
    b = r(F); bx = r(-1j * kx / k * F); by = r(-1j * ky / k * F); s = 170 / np.abs(b).max(); return b * s, bx * s, by * s
def focus(b, z, noise=1.2, lam=.02, seed=5, h=650.0):
    """estimated relief from a noisy field continued down by z metres (too deep -> ripples)"""
    r = np.random.default_rng(seed); b = b + ndi.gaussian_filter(r.normal(0, 1, b.shape), 4, mode="wrap") * noise * 8
    kx = np.fft.fftfreq(N, D)[None] * 2 * np.pi; ky = np.fft.fftfreq(N, D)[:, None] * 2 * np.pi; k = np.hypot(kx, ky); k[0, 0] = 1
    t = k * np.exp(-k * z); w = t / (t ** 2 + (lam * t.max()) ** 2); F = np.fft.fft2(b) * w; F[0, 0] = 0; return np.fft.ifft2(F).real
if __name__ == "__main__":
    from PIL import Image; import sys
    d = load(); out = sys.argv[1]
    def sh(a): gy, gx = np.gradient(a, D); n = np.clip((gx * .6 + gy * .6 + .75) / np.sqrt(1 + gx * gx + gy * gy), 0, 1); return n
    b = field(d["G"])[0]
    ims = [sh(d["H"]), sh(d["G"]), (b - b.min()) / np.ptp(b), sh(focus(b, 650) * (400 / focus(b, 650).std()))]
    Image.fromarray((np.hstack(ims) * 255).astype(np.uint8)).resize((2400, 600)).save(out); print(d["H"].min(), np.percentile(d["H"], [5, 50, 95, 100]))
