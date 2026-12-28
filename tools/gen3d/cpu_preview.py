"""CPU-only quick look: 4-view point-splat renders of finished GLBs -> check<N>.png (no GPU, no Modal)."""
import json, os, sys, numpy as np, trimesh
from pathlib import Path
from PIL import Image, ImageDraw
OUT = Path(os.environ["GEN3D_OUT"])
names = sys.argv[1:] or [x["name"] for x in json.load(open(OUT / "items.json"))]
def render(m, tex, az, S=240):
    rng = np.random.default_rng(0)
    pts, fi = trimesh.sample.sample_surface(m, 80000)
    tri = m.triangles[fi]; bary = trimesh.triangles.points_to_barycentric(tri, pts)
    uv = (m.visual.uv[m.faces[fi]] * bary[:, :, None]).sum(1)
    w, h = tex.size; t = np.asarray(tex.convert('RGB'))
    col = t[((1 - uv[:, 1]) * (h - 1)).clip(0, h - 1).astype(int), (uv[:, 0] * (w - 1)).clip(0, w - 1).astype(int)].astype(float)
    n = m.face_normals[fi]; c, s = np.cos(az), np.sin(az)
    R = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]); p = pts @ R.T; n = n @ R.T
    sh = 0.55 + 0.45 * np.clip(n[:, 2], 0, 1)
    ext = max(np.ptp(p[:, 0]), np.ptp(p[:, 1])) * 1.1 + 1e-6
    x = ((p[:, 0] - p[:, 0].mean()) / ext + .5) * (S - 1); y = (1 - ((p[:, 1] - p[:, 1].min()) / ext)) * (S - 1) * 0.92 + S * 0.04
    o = np.argsort(p[:, 2]); img = np.full((S, S, 3), 255, np.uint8)
    img[y.astype(int).clip(0, S - 1)[o], x.astype(int).clip(0, S - 1)[o]] = (col[o] * sh[o, None]).astype(np.uint8)
    return Image.fromarray(img)
rows = []
for nm in names:
    m = trimesh.load(OUT / nm / f'{nm}.glb', force='mesh'); tex = m.visual.material.baseColorTexture
    r = Image.new('RGB', (960, 252), 'white')
    for i, a in enumerate([0, np.pi / 4, np.pi / 2, np.pi * .75]): r.paste(render(m, tex, a), (i * 240, 12))
    ImageDraw.Draw(r).text((2, 0), nm + "  (views: front +Z, 45deg, side, rear-45)", fill=(0, 0, 0)); rows.append(r)
for k in range(0, len(rows), 8):
    ch = rows[k:k + 8]; s = Image.new('RGB', (1920, ((len(ch) + 1) // 2) * 252), 'white')
    for i, r in enumerate(ch): s.paste(r, (i % 2 * 960, i // 2 * 252))
    s.save(OUT / f'check{"_retry" if sys.argv[1:] else k // 8}.png')
