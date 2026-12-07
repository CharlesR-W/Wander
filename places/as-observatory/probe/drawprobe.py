"""Run drawprobe.tscn off-screen in a render lane. usage: python3 drawprobe.py <res://place.tscn> <wing path> <views> <out.json>"""
import os, sys, time
sys.path.insert(0, "/home/crw/Programming/Wander/tools")
from wander import godot
place, wing, views, outp = sys.argv[1:5]
env = dict(os.environ)
env.update({"LD_LIBRARY_PATH": f"{godot.CAGE_ROOT}/usr/lib:" + env.get("LD_LIBRARY_PATH", ""), "WLR_BACKENDS": "headless", "WLR_RENDERER": "pixman",
            "WLR_LIBINPUT_NO_DEVICES": "1", "XDG_RUNTIME_DIR": env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"),
            "PROBE_PLACE": place, "PROBE_WING": wing, "PROBE_VIEWS": views, "PROBE_OUT": os.path.abspath(outp)})
env.pop("DISPLAY", None)
godot.import_assets()
with godot.render_lane(False, True) as gpu:
    nv = gpu == "nvidia"
    if nv: env.update({"VK_DRIVER_FILES": str(godot.NVIDIA_ICD), "VK_ICD_FILENAMES": str(godot.NVIDIA_ICD)})
    cmd = [str(godot.CAGE_ROOT / "usr/bin/cage"), "--", str(godot.GODOT), "--path", str(godot.ROOT), "--display-driver", "x11" if nv else "wayland",
           "--resolution", "1280x720", "--audio-driver", "Dummy", "res://places/as-observatory/probe/drawprobe.tscn"]
    t = time.time()
    text = godot._run_watched(cmd, env, 900, None)
    print(gpu, f"{time.time() - t:.0f}s")
    print("\n".join(l for l in text.splitlines() if "probe" in l or "ERROR" in l)[:3000])
