"""Writes the armillary palette: tex/*.jpg|png and every palette .tres here (world + _local copies).
Two sets: the first palette, and the "more" set added after the prop builds (textures_more / materials_more).
Run from the repo root:  uv run --with numpy --with pillow places/armillary/materials/make_palette.py [--no-tex | --more-tex]
--no-tex: only the .tres. --more-tex: only the second set of textures, and every .tres.
It overwrites the .tres files, so change a colour HERE, not in the .tres. (Scenes only ever use the .tres.)"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageEnhance
H = pathlib.Path(__file__).parent; T = H / "tex"; R = "res://places/armillary/materials/"
LIB = pathlib.Path("assets/library/textures"); SH = pathlib.Path("assets/shared/materials")
N = 1024
rng = np.random.default_rng(7)

def noise(lo, hi, ax=1.0, ay=1.0, n=N):
    """tileable band-passed noise, 0 mean, unit sd; lo..hi = features per tile; ax/ay stretch"""
    f = np.fft.fftfreq(n) * n; fx, fy = np.meshgrid(f * ax, f * ay); r = np.hypot(fx, fy)
    w = np.exp(-(r / hi) ** 2) * (1 - np.exp(-(r / lo) ** 2)) / np.maximum(r, 1) ** 0.8
    a = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * w).real
    return (a - a.mean()) / a.std()
def save(a, name):
    a = np.clip(a, 0, 1)
    tmp = T / (name + ".tmp")     # swap in whole: another agent's import may be running
    Image.fromarray((a * 255 + 0.5).astype("uint8")).save(tmp, format="PNG" if name.endswith("png") else "JPEG", quality=93); tmp.replace(T / name)
def rgb(l, c): return l[..., None] * np.array(c)
def normal(h, k, name):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    v = np.dstack([-dx, dy, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
    save(v * 0.5 + 0.5, name)
def regrade(src, name, target, sat, contrast=1.0, size=N, rot=False):
    im = Image.open(src).convert("RGB").resize((size, size), Image.LANCZOS)
    if rot: im = im.transpose(Image.ROTATE_90)
    a = np.asarray(ImageEnhance.Color(im).enhance(sat)).astype(float) / 255
    m = a.mean((0, 1)); save(np.array(target) * (1 + (a / m - 1) * contrast), name)
def copyimg(src, name, size=N, rot=False):
    im = Image.open(src).convert("RGB").resize((size, size), Image.LANCZOS)
    (im.transpose(Image.ROTATE_90) if rot else im).save(T / name, quality=93)
def rotnor(src, name, size):
    a = np.asarray(Image.open(src).convert("RGB").resize((size, size), Image.LANCZOS).transpose(Image.ROTATE_90)).astype(int)
    o = a.copy(); o[..., 0] = 255 - a[..., 1]; o[..., 1] = a[..., 0]   # rotate the vectors with the picture
    Image.fromarray(o.astype("uint8")).save(T / name, quality=93)

def textures():
    T.mkdir(exist_ok=True)
    P = LIB / "oak_wood_planks"; V = LIB / "oak_veneer_01"
    for s, r in (("x", False), ("z", True)):
        regrade(P / "oak_wood_planks_diff_2k.jpg", f"boards_{s}_diff.jpg", (.43, .335, .25), .68, 1.15, 2048, r)
        copyimg(P / "oak_wood_planks_rough_2k.jpg", f"boards_{s}_rough.jpg", N, r)
    copyimg(P / "oak_wood_planks_nor_gl_2k.jpg", "boards_x_nor.jpg"); rotnor(P / "oak_wood_planks_nor_gl_2k.jpg", "boards_z_nor.jpg", N)
    for s, r in (("v", False), ("h", True)):
        regrade(V / "oak_veneer_01_diff_2k.jpg", f"joinery_{s}_diff.jpg", (.37, .272, .195), .72, 1.25, 2048, r)
        copyimg(V / "oak_veneer_01_rough_2k.jpg", f"joinery_{s}_rough.jpg", N, r)
    copyimg(V / "oak_veneer_01_nor_gl_2k.jpg", "joinery_v_nor.jpg"); rotnor(V / "oak_veneer_01_nor_gl_2k.jpg", "joinery_h_nor.jpg", N)
    regrade(LIB / "Cork004/Cork004_2K-JPG_Color.jpg", "cork_diff.jpg", (.47, .388, .30), .5, .85, 2048)
    regrade(SH / "furniture_leather_diff.jpg", "leather_diff.jpg", (.27, .165, .12), .85, .45)
    g = np.asarray(Image.open(LIB / "Fabric034/Fabric034_1K-JPG_Color.jpg").convert("L").resize((N, N))).astype(float) / 255
    save(np.repeat((g / g.mean() * .82)[..., None], 3, 2), "wool_grey.jpg")
    # paint: near-white, multiplied by albedo_color; brush drag runs vertically
    m = noise(1, 6); d = noise(20, 200, 1, .08); f = noise(60, 400)
    save(rgb(.94 + .007 * m + .008 * d, (1, .997, .985)), "paint_diff.jpg")
    save(.5 + .025 * m + .035 * d + .02 * f, "paint_rough.jpg")
    normal(d * .6 + f * .5, .05, "paint_nor.png")
    # linoleum: marbled streaks, warped
    w = noise(2, 8); x = noise(10, 140, 1, .22); y = noise(10, 160, 1, .3)
    i, j = np.mgrid[0:N, 0:N]; sj = (j + 16 * w).astype(int) % N
    x = x[i, sj]; y = y[i, sj]
    c = np.array((.315, .355, .325)) * (1 + .09 * x[..., None]) + np.maximum(y - 1.1, 0)[..., None] * np.array((.085, .085, .07)) - np.maximum(-y - 1.2, 0)[..., None] * .05
    save(c, "lino_diff.jpg"); save(.34 + .035 * m + .02 * x, "lino_rough.jpg")
    # slate with wiped chalk
    s = noise(1, 7); wipe = noise(3, 60, .25, 1.3); wipe = np.clip(wipe * .5 + s * .6 + .35, 0, 2.2)
    save(rgb(.115 + .006 * f, (.95, 1, 1.0)) + (wipe * .032)[..., None], "slate_diff.jpg")
    save(.62 + .08 * wipe, "slate_rough.jpg")
    # ferrite: fired, slightly pitted
    p = noise(40, 300); big = noise(2, 12)
    save(rgb(.5 + .035 * big + .05 * f, (1, 1, 1)), "ferrite_mottle.jpg")
    normal(np.minimum(p, .6) * .8 + .25 * f, .22, "ferrite_nor.png")
    # paper, recorder/chart paper (one tile = 0.2 m: 5 mm squares, heavier every 50 mm)
    pa = .93 + .012 * m + .012 * f
    save(rgb(pa, (1, .985, .945)), "paper_diff.jpg")
    k = np.zeros((N, N))
    for n in range(40):
        q = int((n + .5) * N / 40); ww, a = (3, .7) if n % 10 == 0 else (2, .4)
        k[q - ww:q + ww, :] = np.maximum(k[q - ww:q + ww, :], a); k[:, q - ww:q + ww] = np.maximum(k[:, q - ww:q + ww], a)
    save(rgb(pa, (1, .985, .945)) * (1 - k[..., None]) + k[..., None] * np.array((.42, .56, .48)), "chart_diff.jpg")

def mat(name, note, tile=1.0, color=(1, 1, 1), diff=None, nor=None, nscale=1.0, rough=.5, rtex=None, metallic=0.0, spec=.5, extra=""):
    for local in (False, True):
        tx = [(k, v) for k, v in (("albedo", diff), ("normal", nor), ("roughness", rtex)) if v]
        o = f'[gd_resource type="StandardMaterial3D" load_steps={len(tx) + 1} format=3]\n\n; {note}\n; Generated by make_palette.py.' + (" LOCAL triplanar copy: movers and anything inside a tilted/turned parent." if local else "") + "\n"
        for k, v in tx:
            o += f'[ext_resource type="Texture2D" path="{v if v.startswith("res://") else R + "tex/" + v}" id="{k}"]\n'
        o += f'\n[resource]\ntexture_filter = 5\nalbedo_color = Color({color[0]}, {color[1]}, {color[2]}, 1)\nroughness = {rough}\nmetallic = {metallic}\nmetallic_specular = {spec}\n'
        if tx:
            o += f'uv1_triplanar = true\nuv1_world_triplanar = {"false" if local else "true"}\nuv1_triplanar_sharpness = 8.0\nuv1_scale = Vector3({1 / tile:.5f}, {1 / tile:.5f}, {1 / tile:.5f})\n'
        for k, v in tx:
            o += f'{k}_texture = ExtResource("{k}")\n'
        if nor: o += f"normal_enabled = true\nnormal_scale = {nscale}\n"
        if rtex: o += "roughness_texture_channel = 0\n"
        (H / f"{name}{'_local' if local else ''}.tres").write_text(o + extra)

def materials():
    L = "res://assets/library/textures/"
    for s, t in (("x", "X"), ("z", "Z")):
        mat(f"oak_boards_{s}", f"Oak floor boards, running along {t}.", 1.2, diff=f"boards_{s}_diff.jpg", nor=f"boards_{s}_nor.jpg", nscale=.6, rtex=f"boards_{s}_rough.jpg", rough=.95)
    mat("oak_joinery_v", "Furniture-grade oak, grain upright on walls (along Z on tops).", 1.3, diff="joinery_v_diff.jpg", nor="joinery_v_nor.jpg", nscale=.35, rtex="joinery_v_rough.jpg", rough=.8)
    mat("oak_joinery_h", "Furniture-grade oak, grain level on walls (along X on tops).", 1.3, diff="joinery_h_diff.jpg", nor="joinery_h_nor.jpg", nscale=.35, rtex="joinery_h_rough.jpg", rough=.8)
    paint = dict(tile=1.5, diff="paint_diff.jpg", nor="paint_nor.png", rtex="paint_rough.jpg")
    mat("steel_cream", "Cream brushed paint on steel: wall plates, mullions, ceilings.", color=(.80, .768, .70), nscale=.5, rough=.95, **paint)
    mat("steel_greygreen", "Grey-green paint on steel: cabinets, dado, drawers.", color=(.44, .485, .44), nscale=.5, rough=.9, **paint)
    mat("steel_rib", "Dark green-grey paint: ribs, stair strings, structure inside.", color=(.285, .325, .29), nscale=.5, rough=.9, **paint)
    mat("steel_lattice", "Near-black green paint: the heavy glazing lattice and bars.", color=(.145, .165, .155), nscale=.6, rough=.85, **paint)
    mat("enamel_cream", "Glossy stoved enamel, cream: instrument faces, kettles, appliances.", color=(.84, .815, .745), nscale=.12, rough=.45, **paint)
    mat("enamel_green", "Glossy stoved enamel, dark green: instrument cases.", color=(.20, .275, .235), nscale=.2, rough=.55, **paint)
    mat("cork", "Cork floor or pinboard, greyed down from the library cork.", 1.4, diff="cork_diff.jpg", nor=L + "Cork004/Cork004_2K-JPG_NormalGL.jpg", nscale=.35, rtex=L + "Cork004/Cork004_2K-JPG_Roughness.jpg", rough=.75)
    mat("lino", "Marbled grey-green linoleum, waxed.", 1.6, diff="lino_diff.jpg", rtex="lino_rough.jpg", rough=1.0)
    wool = dict(tile=.45, diff="wool_grey.jpg", nor=L + "Fabric034/Fabric034_1K-JPG_NormalGL.jpg", nscale=.9, rtex=L + "Fabric034/Fabric034_1K-JPG_Roughness.jpg", rough=1.0, spec=.2)
    mat("wool_oat", "Oatmeal wool: bedrolls, blankets.", color=(.60, .545, .455), **wool)
    mat("wool_navy", "Dark blue-grey wool: blankets, cushions.", color=(.225, .25, .315), **wool)
    mat("felt_green", "Green baize or felt: table tops, case linings.", color=(.20, .275, .225), **wool)
    mat("leather", "Dark brown leather: chairs, straps, bindings.", .3, diff="leather_diff.jpg", nor="res://assets/shared/materials/furniture_leather_nor.jpg", nscale=.5, rtex="res://assets/shared/materials/furniture_leather_rough.jpg", rough=.9)
    mat("slate", "Slate blackboard with wiped chalk.", 1.7, diff="slate_diff.jpg", rtex="slate_rough.jpg", rough=1.0, spec=.35)
    mat("bakelite", "Black phenolic: knobs, switch plates, sockets, panels.", color=(.05, .043, .04), rough=.26)
    mat("brass", "Restrained brass, lacquered and dulled. Needs a ReflectionProbe to read.", color=(.66, .54, .34), rough=.34, metallic=.85)
    mat("steel_bright", "Dull nickel/stainless: handrails, catches. Needs a ReflectionProbe.", color=(.60, .60, .58), rough=.33, metallic=.85)
    mat("paper", "Plain paper, slightly aged.", .5, color=(.90, .885, .84), diff="paper_diff.jpg", rough=.9, spec=.2)
    mat("paper_chart", "Recorder/squared paper, pale green 5 mm squares.", .2, color=(.90, .885, .84), diff="chart_diff.jpg", rough=.85, spec=.2)

# ---- second set: what the prop builders were missing -------------------------------------------------------------
def imp(name, like):
    """an .import with VRAM compression and mipmaps, copied from an existing texture; keeps one that is already there"""
    p = T / f"{name}.import"
    if p.exists(): return
    t = (T / f"{like}.import").read_text()
    p.write_text(f'[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="{R}tex/{name}"\n\n' + t[t.index("[params]"):])
def weave(name, threads, group=1, slub=.1, gap=.45, k=.35, two=None):
    """plain (group 1) or basket weave, tileable: thread crossings as a height field -> colour and normal"""
    i, j = np.mgrid[0:N, 0:N] * threads / N
    wob = noise(4, 40) * .05 * (1 + 4 * slub); i2, j2 = i + wob, j + np.roll(wob, 301, 0)
    ix, jx = np.floor(i2).astype(int) % threads, np.floor(j2).astype(int) % threads
    u, v = (j2 % 1) * 2 - 1, (i2 % 1) * 2 - 1
    over = ((ix // group + jx // group) % 2) == 0
    a, b = np.where(over, u, v), np.where(over, v, u)          # across, along the thread on top
    b = b if group == 1 else b * .55
    h = (1 - .8 * a ** 2) * (.45 + .55 * np.cos(b * np.pi / 2))
    tw, tf = rng.normal(size=threads), rng.normal(size=threads)
    tone = np.where(over, tw[jx], tf[ix]) * slub + noise(3, 60) * slub * .5
    l = np.clip((1 - gap) + gap * h * 1.35, 0, 1.05) * (1 + tone)
    l = l / l.mean() * .78
    c = rgb(l, (1, 1, 1))
    if two: c = np.where(over[..., None], c, c * np.array(two))
    save(c, f"{name}_diff.jpg"); normal(h + tone, k, f"{name}_nor.png")
    imp(f"{name}_diff.jpg", "joinery_h_diff.jpg"); imp(f"{name}_nor.png", "paint_nor.png")

def textures_more():
    global rng
    rng = np.random.default_rng(11)
    V = LIB / "oak_veneer_01"; W = LIB / "rosewood_veneer_02"
    for s, r in (("v", False), ("h", True)):
        regrade(V / "oak_veneer_01_diff_2k.jpg", f"deal_{s}_diff.jpg", (.53, .452, .352), .5, .62, 2048, r)
        regrade(W / "rosewood_veneer_02_diff_2k.jpg", f"mahogany_{s}_diff.jpg", (.235, .147, .105), .65, 1.1, 2048, not r)   # this one is laid level
        for n in ("deal", "mahogany"): imp(f"{n}_{s}_diff.jpg", "joinery_h_diff.jpg")
    weave("weave_fine", 160, slub=.022, gap=.35, k=.5)
    weave("weave_coarse", 64, slub=.07, gap=.6, k=.35)
    weave("weave_speaker", 96, group=2, slub=.045, gap=.6, k=.4, two=(.66, .62, .55))
    # old metal: soft clouds of tarnish, wiped brighter in places
    m = noise(2, 14); f = noise(30, 300)
    t = np.clip(.55 + .13 * m + .07 * f, 0, 1)[..., None]
    save(np.array((.98, .97, .95)) * t + np.array((.76, .725, .67)) * (1 - t), "tarnish_diff.jpg")
    save(.86 - .28 * t[..., 0] + .03 * f, "tarnish_rough.jpg")
    for n in ("diff", "rough"): imp(f"tarnish_{n}.jpg", "joinery_h_rough.jpg" if n == "rough" else "joinery_h_diff.jpg")

def uvmat(name, note, diff, nor, rtex, rough, nscale, tile, spec=.5):
    """grain along U, UVs in metres"""
    tx = (("albedo", diff), ("normal", nor), ("roughness", rtex))
    (H / f"{name}.tres").write_text('[gd_resource type="StandardMaterial3D" load_steps=4 format=3]\n\n; ' + note + " UVs in METRES, grain along U.\n; Generated by make_palette.py.\n"
        + "".join(f'[ext_resource type="Texture2D" path="{R}tex/{v}" id="{k}"]\n' for k, v in tx)
        + f"\n[resource]\ntexture_filter = 5\nroughness = {rough}\nmetallic_specular = {spec}\nuv1_scale = Vector3({1 / tile:.5f}, {1 / tile:.5f}, 1)\n"
        + "".join(f'{k}_texture = ExtResource("{k}")\n' for k, _ in tx) + f"normal_enabled = true\nnormal_scale = {nscale}\nroughness_texture_channel = 0\n")
def flat(name, note, color, rough, metallic=0.0, spec=.5, extra=""):
    """no texture, so no _local copy is needed"""
    a = tuple(color) + (1,) * (4 - len(color))
    (H / f"{name}.tres").write_text(f'[gd_resource type="StandardMaterial3D" format=3]\n\n; {note}\n; Generated by make_palette.py.\n\n[resource]\ntexture_filter = 5\nalbedo_color = Color({a[0]}, {a[1]}, {a[2]}, {a[3]})\nroughness = {rough}\nmetallic = {metallic}\nmetallic_specular = {spec}\n{extra}')

def materials_more():
    # glass
    CL = "transparency = 1\n"
    flat("glass_thin", "Thin flat glass: case doors, dial covers, picture glass.", (.25, .29, .28, .05), .04, spec=.6, extra=CL + "cull_mode = 2\n")
    flat("glass_lens", "Small clear lenses; also cures black lenses on downloaded models.", (.42, .47, .46, .10), .04, spec=.6, extra=CL)
    (H / "glass_ware.tres").write_text(f'[gd_resource type="ShaderMaterial" format=3]\n\n; Clear blown glass: bottles, jars, valves. Pale at the rim, so it reads against anything.\n; Generated by make_palette.py.\n[ext_resource type="Shader" path="{R}glass_ware.gdshader" id="s"]\n\n[resource]\nrender_priority = 1\nshader = ExtResource("s")\n')
    flat("mirror", "Silvered glass. Shows only what a ReflectionProbe captured.", (.80, .82, .82), .03, 1.0)
    # metals
    old = dict(diff="tarnish_diff.jpg", rtex="tarnish_rough.jpg")
    mat("brass_aged", "Old wiped brass, half metallic so it keeps its colour without a ReflectionProbe.", .35, color=(.70, .598, .415), rough=.5, metallic=.6, **old)
    mat("copper", "Dulled copper: kettles, funnels, pipe.", .35, color=(.64, .43, .335), rough=.54, metallic=.6, **old)
    flat("iron_black", "Matt black iron: stoves, pans, brackets, stands.", (.085, .086, .088), .58, .3)
    # woods
    for s, t in (("v", "upright on walls (along Z on tops)"), ("h", "level on walls (along X on tops)")):
        mat(f"deal_{s}", f"Pale softwood (deal), grain {t}.", 1.3, diff=f"deal_{s}_diff.jpg", nor=f"joinery_{s}_nor.jpg", nscale=.35, rtex=f"joinery_{s}_rough.jpg", rough=.95, spec=.35)
        mat(f"mahogany_{s}", f"Plain polished mahogany, grain {t}.", .65, diff=f"mahogany_{s}_diff.jpg", rough=.32)
    uvmat("oak_uv", "Furniture-grade oak for UV-mapped pieces.", "joinery_h_diff.jpg", "joinery_h_nor.jpg", "joinery_h_rough.jpg", .8, .35, 1.3)
    uvmat("deal_uv", "Pale softwood (deal) for UV-mapped pieces.", "deal_h_diff.jpg", "joinery_h_nor.jpg", "joinery_h_rough.jpg", .95, .35, 1.3, .35)
    uvmat("mahogany_uv", "Plain polished mahogany for UV-mapped pieces.", "mahogany_h_diff.jpg", "joinery_h_nor.jpg", "joinery_h_rough.jpg", .5, .12, .65)
    # cloth
    fine = dict(diff="weave_fine_diff.jpg", nor="weave_fine_nor.png", rough=.95, spec=.15, extra="cull_mode = 2\n")
    coarse = dict(diff="weave_coarse_diff.jpg", nor="weave_coarse_nor.png", rough=1.0, spec=.1, extra="cull_mode = 2\n")
    mat("cotton_white", "White cotton: shirts, sheets, towels, cord.", .12, color=(.90, .90, .875), nscale=.3, **fine)
    mat("canvas", "Undyed canvas: sacks, covers, bags, straps.", .22, color=(.66, .625, .53), nscale=.9, **fine)
    mat("cloth_woven", "Plain grey-green woven cloth: upholstery, curtains, bookcloth.", .26, color=(.40, .415, .37), nscale=1.0, **fine)
    mat("jute", "Jute sacking, webbing, matting.", .20, color=(.62, .57, .47), nscale=1.0, **coarse)
    mat("cloth_speaker", "Loudspeaker cloth: open two-tone basket weave.", .20, color=(.60, .545, .43), diff="weave_speaker_diff.jpg", nor="weave_speaker_nor.png", nscale=.8, rough=1.0, spec=.1)
    # paints and ceramics
    paint = dict(tile=1.5, diff="paint_diff.jpg", nor="paint_nor.png", rtex="paint_rough.jpg")
    mat("enamel_green_light", "Green enamel, lighter and greener than enamel_green so it still reads green away from a lamp.", color=(.235, .345, .28), nscale=.2, rough=.6, **paint)
    mat("enamel_cream_dim", "Cream enamel a step down: lettered panels and dials close under a lamp.", color=(.63, .60, .525), nscale=.12, rough=.6, **paint)
    flat("enamel_white", "White vitreous enamel: mugs, basins, kettles, tiles.", (.84, .84, .815), .2)
    flat("ceramic_black", "Matt black ceramic: ferrite cores, insulators, crucibles.", (.042, .040, .040), .62, spec=.4)
    # paper
    mat("paper_aged", "Aged paper, dark enough to keep small writing readable under a lamp.", .5, color=(.66, .625, .53), diff="paper_diff.jpg", rough=.95, spec=.15, extra="cull_mode = 2\n")
    mat("card_dark", "Neutral dark card: backing for mounts, labels, photographs, glass.", .5, color=(.115, .115, .112), diff="paper_diff.jpg", rough=.95, spec=.15)
    # finishes
    mat("leather_polished", "Polished near-black brown leather: shoes, cases, straps.", .3, color=(.72, .62, .57), diff="leather_diff.jpg", nor="res://assets/shared/materials/furniture_leather_nor.jpg", nscale=.15, rough=.34, extra="clearcoat_enabled = true\nclearcoat = 0.6\nclearcoat_roughness = 0.12\n")
    mat("varnish_violin", "Red-brown spirit varnish over figured wood: violins, fine instrument parts.", .4, color=(.72, .53, .36), diff="joinery_v_diff.jpg", rough=.24, extra="clearcoat_enabled = true\nclearcoat = 0.7\nclearcoat_roughness = 0.08\n")
    flat("rubber", "Black rubber: hoses, feet, grommets, tyres.", (.07, .069, .068), .85, spec=.3)
    flat("tape_brown", "Recording tape, wound or loose.", (.105, .066, .05), .34)

if "--no-tex" not in sys.argv:
    if "--more-tex" not in sys.argv: textures()
    textures_more()
materials()
materials_more()
