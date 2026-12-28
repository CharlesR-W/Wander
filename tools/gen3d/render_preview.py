"""Four-view preview of a textured trimesh with nvdiffrast (CUDA rasteriser, no EGL/display).

Shading: base-colour texture x (0.45 ambient + 0.55 Lambert from a fixed key light), so baked
shadows in the albedo stay visible. Views look at the object from +Z (labelled 'front +Z'),
from +X+Z (3/4), from +X (side) and from above.
"""
from __future__ import annotations

import numpy as np


def _look_at(eye, target, up=(0, 1, 0)):
    f = np.asarray(target, float) - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    if np.linalg.norm(r) < 1e-6:
        r = np.cross(f, (0, 0, -1))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = r, u, -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m


def _persp(fov_deg, near, far):
    t = 1 / np.tan(np.radians(fov_deg) / 2)
    return np.array([[t, 0, 0, 0], [0, t, 0, 0],
                     [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)], [0, 0, -1, 0]])


def render_views(mesh, size: int = 512, title: str = ""):
    import torch
    import nvdiffrast.torch as dr
    from PIL import Image, ImageDraw, ImageFont

    dev = "cuda"
    v = torch.tensor(mesh.vertices, dtype=torch.float32, device=dev)
    f = torch.tensor(mesh.faces, dtype=torch.int32, device=dev)
    n = torch.tensor(np.asarray(mesh.vertex_normals), dtype=torch.float32, device=dev)
    vis = mesh.visual
    uv = getattr(vis, "uv", None)
    mat = getattr(vis, "material", None)
    tex_img = getattr(mat, "baseColorTexture", None) if mat is not None else None
    if uv is not None and tex_img is not None:
        tex = torch.tensor(np.asarray(tex_img.convert("RGB")), dtype=torch.float32, device=dev)[None] / 255
        uvt = torch.tensor(np.asarray(uv), dtype=torch.float32, device=dev)
        uvt = torch.stack([uvt[:, 0], 1 - uvt[:, 1]], -1)  # glTF v-down -> nvdiffrast texture rows
    else:
        tex, uvt = None, None
    lo, hi = mesh.bounds
    c = (lo + hi) / 2
    r = np.linalg.norm(hi - lo) / 2
    fov = 35.0
    d = r / np.sin(np.radians(fov / 2)) * 1.05
    el = np.radians(20)
    views = [("front (from +Z)", np.array([0, np.sin(el), np.cos(el)])),
             ("3/4 (from +X+Z)", np.array([np.sqrt(.5) * np.cos(el), np.sin(el), np.sqrt(.5) * np.cos(el)])),
             ("side (from +X)", np.array([np.cos(el), np.sin(el), 0])),
             ("top (from +Y)", np.array([0, 1, 0.001]))]
    light = torch.tensor([0.4, 0.8, 0.6], device=dev)
    light = light / light.norm()
    ctx = dr.RasterizeCudaContext()
    proj = _persp(fov, d * 0.05, d * 3)
    tiles = []
    for label, dirv in views:
        eye = c + dirv / np.linalg.norm(dirv) * d
        mvp = torch.tensor(proj @ _look_at(eye, c), dtype=torch.float32, device=dev)
        clip = torch.cat([v, torch.ones_like(v[:, :1])], 1) @ mvp.T
        rast, _ = dr.rasterize(ctx, clip[None], f, resolution=[size, size])
        nn_, _ = dr.interpolate(n[None], rast, f)
        nn_ = torch.nn.functional.normalize(nn_, dim=-1)
        if tex is not None:
            uvi, _ = dr.interpolate(uvt[None], rast, f)
            alb = dr.texture(tex, uvi, filter_mode="linear")
        else:
            alb = torch.full_like(nn_, 0.7)
        shade = 0.45 + 0.55 * (nn_ @ light).abs().clamp(0, 1)[..., None]
        col = alb * shade
        mask = (rast[..., 3:] > 0).float()
        col = col * mask + torch.tensor([0.86, 0.87, 0.89], device=dev) * (1 - mask)
        col = dr.antialias(col, rast, clip[None], f)
        img = (col[0].flip(0).clamp(0, 1).cpu().numpy() * 255).astype(np.uint8)
        tile = Image.fromarray(img)
        ImageDraw.Draw(tile).text((8, size - 24), label, fill=(40, 40, 40),
                                  font=ImageFont.truetype("DejaVuSans.ttf", 16))
        tiles.append(tile)
    sheet = Image.new("RGB", (size * 4, size + 30), (255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * size, 30))
    ImageDraw.Draw(sheet).text((8, 5), title, fill=(0, 0, 0), font=ImageFont.truetype("DejaVuSans-Bold.ttf", 18))
    return sheet
