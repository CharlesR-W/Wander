# Rail-kit showroom (docs/recipes/rail-ride.md): a narrow-gauge line along a mountain shore above a still
# lake (the Terrain sea at y 40): a ledge, a tunnel through a rock spur, a tall viaduct over a flooded
# inlet, then a long low viaduct out across the water to a halt standing on piers in the lake.
# X east, Z south; the mountain rises to the west.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "core/kit/rail"))
import railbed

LAKE = 40.0
L = Land(size=1536, res=1.0, walk=480, water=LAKE)
x, z = L.x, L.z

# the shore's axis: q > 0 out toward the lake (east/south), q < 0 up the mountain
axis = [(45, -800), (30, -232), (6, -140), (4, -40), (8, 40), (4, 90), (-30, 200), (-60, 800)]
q = L.side(axis) + L.noise(60, seed=3, octaves=3) * 5
up = 24 * smooth(-4, -20, q) + 0.42 * np.clip(-q - 20, 0, 320) + 90 * smooth(-300, -760, q)
down = -12 * smooth(6, 30, q) - 6 * smooth(30, 140, q)
h = 50 + up + down + L.noise(40, seed=5, octaves=4) * 3 * smooth(-2, -30, q)

# a rock spur at z ~ -130 (the tunnel) and a flooded inlet at z ~ -35 (the tall viaduct)
spur = 28 * np.exp(-((z + 130 + 0.08 * x) / 28.0) ** 2) * (1 - smooth(10, 60, q))
h = h + spur
rz = np.abs(z - (-35 + 6 * np.sin(x / 45.0)))
carve = 20 * (1 - smooth(5, 34, rz)) * smooth(-380, -60, q)
h = h - carve
h = np.maximum(h, 12.0)

# ---- the railway
line = railbed.Line(L, [(20, -232), (10, -190), (0, -150), (-4, -110), (0, -70), (6, -30), (10, 10), (14, 50),
                        (26, 90), (46, 125), (70, 155), (96, 185), (118, 212)],
                    heights=[50.5, 50.2, 49.9, 49.6, 49.2, 48.6, 47.6, 46.4, 45.0, 43.6, 42.8, 42.5, 42.4], name="main")
line.halt("Ledge Halt", (17, -218), side=-1)
line.tunnel("spur", 62.0, 146.0)          # by s: where the hill is ~8 m over the rail
line.viaduct("inlet", (2, -62), (9, -8))
line.halt("Inlet Halt", (13, 38), side=-1)
line.viaduct("lake", (24, 84), (118, 212), span=5.5, parapet=0.35)
line.marker("causeway", (24, 84))       # where the low viaduct leaves the shore (RailTrigger in extras.tscn)
line.marker("mid-lake", (70, 155))
line.halt("Lake Halt", (108, 201), side=1, length=10, piers=True)
h = line.cut(h)

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.9, 1.4, grad)
outcrop = smooth(0.55, 0.8, L.noise(14, seed=12, octaves=3)) * smooth(0.45, 0.9, grad)
rock = np.maximum(rock, outcrop)
rock = np.maximum(rock, smooth(170, 260, h) * smooth(0.2, 0.45, grad))
shore = 1 - smooth(LAKE + 0.3, LAKE + 1.5, h)               # stony strand at the water's edge
cover = L.cover(base=0.4, edge=1.0, edge_m=4.0) * (1 - smooth(0.75, 1.1, grad)) * (1 - shore) * line.bare
heather = np.clip(0.2 + 0.5 * L.noise(60, seed=13, octaves=3), 0, 1)
line.save(h)
L.save(h, rock=rock, worn=shore * 0.8, heather=heather, cover=np.clip(cover, 0, 1))
