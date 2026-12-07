"""Library centre (lc_) textures: the oak floor turned 90 degrees so its planks run north-south along
the warm-room arm (world-triplanar top projection lays image-x along world X). Normal map channels are
rotated with the image. Writes atomically (other agents' Godot runs import PNGs mid-write otherwise)."""
import os
from PIL import Image, ImageChops
SRC = os.path.join(os.path.dirname(__file__), "../../../assets/library/textures/oak_wood_planks")
OUT = os.path.dirname(os.path.abspath(__file__))

def save(im, name):
    tmp = os.path.join(OUT, "." + name + ".tmp.png")
    im.save(tmp)
    os.replace(tmp, os.path.join(OUT, name))

diff = Image.open(f"{SRC}/oak_wood_planks_diff_2k.jpg").convert("RGB").rotate(90)
save(diff.resize((1024, 1024), Image.LANCZOS), "lc_oak_albedo.png")
rough = Image.open(f"{SRC}/oak_wood_planks_rough_2k.jpg").convert("L").rotate(90)
save(rough.resize((1024, 1024), Image.LANCZOS), "lc_oak_rough.png")
nor = Image.open(f"{SRC}/oak_wood_planks_nor_gl_2k.jpg").convert("RGB").rotate(90)
r, g, b = nor.split()
# image rotated CCW: (nx, ny) -> (-ny, nx)
nor = Image.merge("RGB", (ImageChops.invert(g), r, b))
save(nor.resize((1024, 1024), Image.LANCZOS), "lc_oak_normal.png")
