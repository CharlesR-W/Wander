"""The night's log, written by the one person aboard; the circuit without its maker's initials."""
from sunkit import *
W, H = 1536, 1024; im = Image.new("RGB", (W, H), "#e6dcc0"); d = ImageDraw.Draw(im); rng = random.Random(3); PEN, PNC = "#1f2c52", "#6a655c"
for p in (0, 768):
    for y in range(120, H-30, 41): d.line((p+20, y, p+748, y), fill="#b9c0bd", width=1)
    d.line((p+150, 20, p+150, H-20), fill="#c9908a", width=2)
for x in range(60): c = int(70*(1-x/60)**2); [d.line((768+s*x, 0, 768+s*x, H), fill=(230-c, 220-c, 192-c)) for s in (-1, 1)]
def w(x, y, t, s=40, f=PEN):
    lim = (752 if x < 768 else 1524)-x
    while hand(s).getlength(t) > lim: s -= 1
    d.text((x+rng.uniform(-3, 3), y+rng.uniform(-2, 2)), t, font=hand(s), fill=f, anchor="ls", stroke_width=1)
L = [("", "Run 214.  Heading 072, wind on the nose all night."), ("21:10", "Plates on. All twelve adders steady."), ("21:40", "Halo 10.1, rising to 10.6 over the ridge."), ("", "Middle -1.6.  Inner 0.9."), ("22:15", "Centre field 0.  It is always 0. I still look."), ("22:50", "V9 in adder 3 gone soft. Pulled it, warm as an egg."), ("23:30", "Focus 1200 m. Wound it to 1600 and the noise"), ("", "came up like surf. Back to 1200."), ("00:20", "Line 7 done. The two maps agree along the river"), ("", "and nowhere else."), ("01:05", "Halo over 9 degrees to hold against the gust."), ("", "Felt it in the cup before the needle."), ("02:00", "Soup.")]
for i, (t, s) in enumerate(L): y = 110+41*(i+(i > 0)); w(28, y, t, 37); w(168, y, s, 36 if i else 40)
R = [("03:15", "There it is again, at 30 across and 42 down."), ("", "Magnetic only. 800 m of hill, at least, and the"), ("", "optical shows flat water.")]
for i, (t, s) in enumerate(R): y = 110+41*i; w(796, y, t, 37); w(936, y, s, 36)
def hill(y0, a, col, wd, dash=False):
    P = [(950+i*5, y0-a*math.exp(-((i-52)/15)**2)-9*S(i*.17)-5*S(i*.41+1)) for i in range(105)]
    for i in range(104):
        if not dash or i % 4 < 2: d.line((P[i], P[i+1]), fill=col, width=wd)
hill(425, 165, "#7c2a20", 4); hill(455, 0, PNC, 4, True); w(1280, 300, "ghost", 42, "#7c2a20"); w(1310, 500, "what I can see", 38, PNC)
d.line((1210, 440, 1210, 268), fill=PNC, width=2); w(1100, 365, "800", 34, PNC)
R = [("04:10", "Looked again with the lamp. Still nothing there."), ("04:30", "Checked the needle in the jar. Zero."), ("", "So it is not us."), ("05:20", "Lines 9 to 11 over the same ground tomorrow,"), ("", "lower, and slower."), ("06:00", "Left the heaters on. The hall is better warm.")]
for i, (t, s) in enumerate(R): y = 110+41*(i+11); w(796, y, t, 37); w(936, y, s, 36)
d.line((936, 110+41*13+9, 1180, 110+41*13+5), fill=PEN, width=3)
im.save(HERE/"art/logbook.png")
c = Image.open(ROOT/"places/arm-props-sun/art/circuit.png").convert("RGB"); w_, h_ = c.size; x0, y0 = int(w_*.655), int(h_*.845); t = c.crop((int(w_*.66), int(h_*.66), int(w_*.97), int(h_*.72))).resize((w_-x0, 92)); n = h_-y0
for i in range(0, n, 92): c.paste(t if i//92 % 2 else t.transpose(Image.FLIP_TOP_BOTTOM), (x0, y0+i))
c.save(HERE/"art/circuit.png")
