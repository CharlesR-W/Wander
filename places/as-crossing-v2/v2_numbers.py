"""Rail line v2 numbers (master frame), shared by author_place.py and the wing generator.
See docs/arctic-prep/RAIL_V2.md. Master: +X east, -Z north, y 0 = snow."""

WITH_WING = True               # True once wings/crossing.tscn (long line) exists

CAR_Y = 15.0 / 17.0             # car floor = dome floor = far room floor (+0.8824)
RAIL_TOP = CAR_Y - 0.40         # rail head
NEAR_DOCK_FACE = -90.0          # observatory porch face (landing A)
NEAR_GAP = 0.05
FAR_Z = -262.0                  # far room origin: the dock plane (outer face of its south wall)
FAR_GAP = 0.019
CAR_A = NEAR_DOCK_FACE - 1.861 - NEAR_GAP     # car origin parked at A (-91.911)
CAR_B = FAR_Z + 1.861 + FAR_GAP               # car origin parked at B (-260.12)
TRAVEL = CAR_B - CAR_A                        # -168.21
WING_Z = -116.0                 # crossing wing origin z (MASTER_PLAN §1; translation only)

# Snowfield: one square, moved north so its walkable grid (cell 2) reaches the far room
SNOW_ORIGIN = (60.0, -100.0)
SNOW_SIZE = 400.0               # x -140..260, z -300..100
SNOW_CELL = 2.0
SNOW_FLAT = [  # master XZ rects (x, z, w, d)
    (-14.6, -16.0, 24.9, 28.6), (-34.7, 40.3, 9.4, 9.4), (4.3, -7.2, 150.4, 14.4),   # commons, hut, library
    (72.5, -21.25, 14.0, 20.25), (148.1, -6.5, 13.0, 13.0), (3.0, 28.0, 9.0, 10.0),   # centre arm, tower, arrival
    (-11.0, -94.0, 36.0, 32.0), (-10.0, -18.0, 20.0, 16.0),                          # dome, observatory shaft
    (-7.4, FAR_Z - 9.6, 14.8, 12.6),                                                 # far room + 3 m
    (-3.0, FAR_Z, 6.0, NEAR_DOCK_FACE - FAR_Z),                                      # under the line
]
SNOW_HOLES = [(-5.2, -91.6, 27.6, 27.6)]   # the dome's plinth (as-observatory)
FAR_CULL = True               # dev experiment: visibility range on small meshes of the base wings (far_cull.gd)
WALK_F5_WORKAROUND = False     # dev place: hide observatory Porch/F5 (blocks the A threshold), see author_place.py
BEACON_STUDY = True   # dev: stand-in base beacons (cr_far_halo); variant via env BS (see author_place.py)
import os as _os
BS_COLOR, BS_ENERGY, BS_RING = {"bw": ("Color(0.72, 0.86, 1, 1)", 3.0, 0.0), "bwring": ("Color(0.72, 0.86, 1, 1)", 3.0, 0.45),
    "cyan": ("Color(0.15, 0.8, 1, 1)", 4.0, 0.4), "violet": ("Color(0.62, 0.45, 1, 1)", 4.0, 0.4)}[_os.environ.get("BS", "cyan")]
BS_FADE, BS_ANGLE = 500.0, 0.02
