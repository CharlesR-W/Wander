#!/usr/bin/env python3
"""Printed signage for the crossing car, its call box and the airlock door.

Run from anywhere: python3 assets/shared/art/signage/make_signage.py
Writes PNGs next to this file, atomically (another agent's Godot run may import mid-write).
Faceplate layouts match the 3D button positions in rail_car.tscn / rail_call_box.tscn:
the panel is 0.18 x 0.30 m, the call plate 0.12 x 0.20 m (centre origin, +y up).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
NOTO = "/usr/share/fonts/noto/"
BOLD = NOTO + "NotoSans-Bold.ttf"
SEMI = NOTO + "NotoSans-SemiBold.ttf"
COND = NOTO + "NotoSans-CondensedBold.ttf"
REG = NOTO + "NotoSans-Regular.ttf"
INK = (28, 31, 33)
YELLOW = (246, 190, 0)


def font(path, px):
    return ImageFont.truetype(path, px)


def save(img, name):
    tmp = os.path.join(HERE, "." + name + ".tmp.png")
    img.save(tmp)
    os.replace(tmp, os.path.join(HERE, name))


def grime(img, amount=10, seed=1):
    """Faint mottling and a few scuffs so prints don't look like vector art."""
    rnd = random.Random(seed)
    w, h = img.size
    noise = Image.effect_noise((w // 8, h // 8), 40).resize((w, h), Image.BICUBIC)
    noise = noise.point(lambda v: 128 + (v - 128) * amount // 40)
    base = img.convert("RGB")
    dark = Image.new("RGB", (w, h), (0, 0, 0))
    mask = noise.point(lambda v: max(0, 128 - v) * 2)
    out = Image.composite(dark, base, mask.point(lambda v: v // 6))
    d = ImageDraw.Draw(out)
    for _ in range(int(amount * 0.6)):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        a = rnd.uniform(0, math.pi)
        ln = rnd.uniform(w * 0.02, w * 0.09)
        c = rnd.randint(150, 200)
        d.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], fill=(c, c, c), width=1)
    return out


def centred(d, xy, text, f, fill=INK):
    x, y = xy
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    d.text((x - (r - l) / 2 - l, y - (b - t) / 2 - t), text, font=f, fill=fill)


def hazard_stripe():
    s = 256
    img = Image.new("RGB", (s, s), YELLOW)
    d = ImageDraw.Draw(img)
    band = s // 4
    for k in range(-4, 8):
        o = k * band * 2
        d.polygon([(o, 0), (o + band, 0), (o + band - s, s), (o - s, s)], fill=INK)
    img = grime(img, 14, seed=3)
    save(img, "hazard_stripe.png")


def snowflake(d, cx, cy, r, w):
    for i in range(6):
        a = math.radians(90 + 60 * i)
        ex, ey = cx + r * math.cos(a), cy - r * math.sin(a)
        d.line([(cx, cy), (ex, ey)], fill=INK, width=w)
        for f, br in ((0.55, 0.32), (0.8, 0.22)):
            px, py = cx + r * f * math.cos(a), cy - r * f * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.radians(45)
                d.line([(px, py), (px + r * br * math.cos(b), py - r * br * math.sin(b))], fill=INK, width=w)


def airlock_sign():
    # 0.24 x 0.36 m plate. ISO 7010-style low-temperature warning over two lines of instruction.
    w, h = 480, 720
    img = Image.new("RGB", (w, h), (238, 238, 232))
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, w - 7, h - 7], outline=(120, 124, 124), width=3)
    cx, top, side = w / 2, 56, 330
    tri = [(cx, top), (cx + side / 2, top + side * 0.866), (cx - side / 2, top + side * 0.866)]
    d.polygon(tri, fill=INK)
    inset = 26
    tri2 = [(cx, top + inset * 2), (cx + side / 2 - inset * 1.73, top + side * 0.866 - inset),
            (cx - side / 2 + inset * 1.73, top + side * 0.866 - inset)]
    d.polygon(tri2, fill=YELLOW)
    snowflake(d, cx, top + side * 0.58, 70, 12)
    centred(d, (cx, 400), "LOW TEMPERATURE", font(COND, 50))
    d.line([(40, 440), (w - 40, 440)], fill=INK, width=3)
    f = font(SEMI, 30)
    for i, line in enumerate(("Wait for the green light.", "One door opens at a time.", "Keep this door closed.")):
        centred(d, (cx, 490 + i * 46), line, f)
    centred(d, (cx, 660), "AIRLOCK", font(BOLD, 26), fill=(90, 96, 98))
    save(grime(img, 9, seed=5), "airlock_sign.png")


def car_panel():
    # 0.18 x 0.30 m brushed faceplate. Pixel = 1/2667 m; origin at centre, +y up.
    w, h = 480, 800
    ppm = w / 0.18
    rnd = random.Random(7)
    img = Image.new("RGB", (w, h), (176, 180, 180))
    d = ImageDraw.Draw(img)
    for y in range(h):  # brushed grain
        c = 172 + rnd.randint(-6, 6)
        d.line([(0, y), (w, y)], fill=(c, c + 3, c + 3))

    def P(x, y):
        return (w / 2 + x * ppm, h / 2 - y * ppm)

    # screws
    for sx, sy in ((-0.078, 0.137), (0.078, 0.137), (-0.078, -0.137), (0.078, -0.137)):
        x, y = P(sx, sy)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(120, 124, 124), outline=(90, 94, 94), width=2)
        d.line([(x - 6, y), (x + 6, y)], fill=(70, 72, 72), width=3)
    # speaker grille
    for i in range(7):
        for j in range(3):
            x, y = P(-0.036 + i * 0.012, 0.118 - j * 0.011)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(40, 42, 44))
    f = font(COND, 26)
    small = font(SEMI, 20)
    centred(d, P(-0.04, 0.083), "DOORS", f)
    centred(d, P(0.04, 0.083), "MOVING", f)
    # GO: printed green ring round the button
    x, y = P(0, -0.004)
    r = 0.040 * ppm
    d.ellipse([x - r, y - r, x + r, y + r], fill=(36, 120, 70))
    centred(d, P(0, 0.047), "GO", font(BOLD, 34))
    # emergency stop on yellow disc
    x, y = P(0, -0.088)
    r = 0.029 * ppm
    d.ellipse([x - r, y - r, x + r, y + r], fill=YELLOW, outline=INK, width=3)
    centred(d, P(0, -0.126), "EMERGENCY STOP", small)
    save(grime(img, 8, seed=9), "car_panel.png")


def call_plate():
    # 0.12 x 0.20 m plate for the dock call box.
    w, h = 360, 600
    ppm = w / 0.12
    img = Image.new("RGB", (w, h), (226, 228, 224))
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, w - 6, h - 6], outline=(120, 124, 124), width=3)

    def P(x, y):
        return (w / 2 + x * ppm, h / 2 - y * ppm)

    centred(d, P(0, 0.078), "CROSSING CAR", font(COND, 34))
    x, y = P(0, 0.005)
    r = 0.036 * ppm
    d.ellipse([x - r, y - r, x + r, y + r], fill=(36, 120, 70))
    centred(d, P(0, -0.048), "CALL", font(BOLD, 40))
    centred(d, P(0, -0.075), "Light on: car on its way", font(SEMI, 19))
    save(grime(img, 8, seed=11), "call_plate.png")


def car_plate():
    # 0.30 x 0.10 m capacity plate (etched aluminium).
    w, h = 900, 300
    img = Image.new("RGB", (w, h), (196, 200, 198))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, w - 9, h - 9], outline=(60, 64, 66), width=4)
    d.text((40, 30), "CROSSING CAR  1", font=font(COND, 60), fill=INK)
    d.text((40, 112), "MAX 4 PERSONS   400 kg", font=font(SEMI, 46), fill=INK)
    d.text((40, 192), "Hold the handrail while the car is moving.", font=font(REG, 36), fill=(50, 54, 56))
    save(grime(img, 8, seed=13), "car_plate.png")


def car_floor():
    """Grey studded rubber for the car floor: the library rubber_tiles albedo lifted from near-black."""
    src = os.path.join(HERE, "../../../library/textures/rubber_tiles/rubber_tiles_diff_1k.jpg")
    img = Image.open(src).convert("L")
    lut = [min(255, int(70 + v * 1.6)) for v in range(256)]
    g = img.point(lut)
    out = Image.merge("RGB", (g, g.point(lambda v: min(255, v + 2)), g.point(lambda v: min(255, v + 4))))
    save(grime(out, 12, seed=17), "car_floor.png")


if __name__ == "__main__":
    car_floor()
    hazard_stripe()
    airlock_sign()
    car_panel()
    call_plate()
    car_plate()
    print("wrote signage to", HERE)
