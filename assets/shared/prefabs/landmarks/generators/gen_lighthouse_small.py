"""lm_lighthouse_small: the out_tower module (assets/shared/modules/source/out_tower.tscn: octagonal rubble
lighthouse, 6.4 m across, lantern deck at 6.8 m, two slowly sweeping beams) as an exterior-only
landmark: both doorways shut with plank doors and stone thresholds, the two interior lamps hidden,
so the lantern's one unshadowed glow (range 6.5 m) and the beams are the only light. A far mesh
(octagon, cornice, parapet, lantern) takes over at 150 m; the beams stay at every distance.
Origin: ground at the tower's centre (as the module). Doors face +Z and -Z.
The tall coastal lighthouse is lm_lighthouse (gen_lighthouse.py); this squat one keeps the module's
interior (instance out_tower.tscn itself where the player goes inside).
Run: python3 gen_lighthouse_small.py
"""
import math

from lmkit import LIB, MOD, Landmark, obox

NAME = "lm_lighthouse_small"
TOWER = "res://assets/shared/modules/source/out_tower.tscn"
MATS = {
    "stone": LIB("old_stone_wall"),
    "coping": LIB("Concrete046"),
    "door": MOD("stone_door_planks"),
    "iron": MOD("metal_dark"),
    "glass": (1.0, 0.86, 0.6, 1.2),
}


def octagon(r_flat):
    """Corner radius for an octagon with flats at r_flat (the module's cylinders turn 22.5 deg)."""
    return r_flat / math.cos(math.pi / 8)


def build():
    L = Landmark(NAME, MATS, far_tint={"stone": 0.9})
    m = L.near
    # plank doors recessed 0.3 m in both openings (x +-0.5, y 0..2.1), with a stone threshold outside
    for o in (1, -1):
        obox(m, "door", (0, 1.05, o * 2.9), (1.0, 2.1, 0.07))
        for xb in (-0.32, 0.0, 0.32):   # ledges
            obox(m, "door", (xb + 0.0, 1.05, o * (2.9 + 0.045)), (0.08, 1.9, 0.03))
        obox(m, "coping", (0, 0.06, o * 3.45), (1.5, 0.18, 0.55))
    # far: the module's masses (Walls/Outer r 3.30 to 7.75, plinth, corbel/cornice, parapet, lantern)
    f = L.far
    f.lathe("stone", [(octagon(3.46), -0.6), (octagon(3.46), 0.35), (octagon(3.3), 0.35), (octagon(3.3), 6.3),
                      (octagon(3.55), 6.55), (octagon(3.55), 7.85)], sides=8, phase=math.radians(22.5))
    f.lathe("coping", [(octagon(3.6), 7.85), (octagon(3.6), 8.0)], sides=8, phase=math.radians(22.5))
    f.lathe("stone", [(0.75, 6.8), (0.75, 8.0)], sides=8, cap_top=False)
    f.lathe("glass", [(0.62, 8.0), (0.62, 9.3)], sides=8, cap_top=False)
    f.lathe("iron", [(0.7, 9.3), (0.35, 9.85), (0.06, 10.25)], sides=8)
    # the module instanced as the near version; interior lamps hidden, doors capped above
    L.ext_extra.append(f'[ext_resource type="PackedScene" path="{TOWER}" id="tower"]')
    L.add_node('[node name="Tower" parent="Near" instance=ExtResource("tower")]\n')
    for hidden in ("Sconce", "Lamp"):
        L.add_node(f'[node name="{hidden}" parent="Near/Tower"]\nvisible = false\n')
    L.cyl_collider((0, 3.6, 0), 3.3, 8.0, name="Tower")
    for o in (1, -1):
        L.box_collider((0, 0.06, o * 3.45), (1.5, 0.18, 0.55), name=f"Step{'S' if o > 0 else 'N'}")
    L.add_node('[editable path="Near/Tower"]\n')
    L.write(
        summary=("Octagonal rubble-stone lighthouse, 6.9 x 6.9 x 10.3 m (out_tower module, exterior only): doors shut, "
                 "lantern with two slowly sweeping beams (seen from any distance) and one unshadowed glow light "
                 "(6.5 m); far octagon mesh from 150 m. Origin = ground at the centre; doors face +Z and -Z"),
        pad=(12.0, 12.0), size=(6.9, 10.25, 6.9),
        root_meta={"radius": 3.5, "lights": 1, "reuses": "assets/shared/modules/source/out_tower.tscn",
                   "tris_note": "tris counts only the doors and steps; the out_tower module (CSG shell, stair, interior props) comes on top"})


if __name__ == "__main__":
    build()
