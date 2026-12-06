"""Narration / spoken lines with local Kokoro TTS (~/Programming/kokoro-tts-mcp's model files)."""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

from .paths import place_dir

KOKORO = Path(os.environ.get("WANDER_KOKORO", Path.home() / "Programming/kokoro-tts-mcp"))
SCRIPT = r'''
import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
text = open(sys.argv[2]).read()
samples, sr = k.create(text, voice=sys.argv[3], speed=float(sys.argv[4]), lang="en-us")
sf.write(sys.argv[5], samples, sr)
'''


def cmd_voice(args):
    d = place_dir(args.slug) / "audio" / "voice"
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{args.line_id}.ogg"
    with tempfile.TemporaryDirectory() as td:
        txt, wav, py = Path(td) / "t.txt", Path(td) / "o.wav", Path(td) / "k.py"
        txt.write_text(args.text)
        py.write_text(SCRIPT)
        r = subprocess.run(["uv", "run", "--directory", str(KOKORO), "python", str(py), str(KOKORO), str(txt),
                            args.voice, str(args.speed), str(wav)], capture_output=True, text=True)
        if r.returncode or not wav.exists():
            print("TTS failed:\n" + r.stderr[-1500:])
            return 1
        # gentle room: a touch of reverb so it sits in the space; ogg for Godot
        af = "aecho=0.8:0.5:40:0.12,loudnorm=I=-20" if not args.dry else "loudnorm=I=-20"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", af, "-c:a", "libvorbis", "-q:a", "5", str(out)], check=True)
    with open(d / "lines.md", "a") as f:
        f.write(f"- **{args.line_id}** ({args.voice}): {args.text}\n")
    print(f"res://places/{args.slug}/audio/voice/{out.name}")
    return 0


def register(sub):
    p = sub.add_parser("voice", help="speak a line with Kokoro TTS -> places/<slug>/audio/voice/<id>.ogg")
    p.add_argument("slug")
    p.add_argument("line_id")
    p.add_argument("text")
    p.add_argument("--voice", default="bm_george", help="kokoro voice, e.g. bm_george, bm_lewis, am_michael, af_heart, bf_emma")
    p.add_argument("--speed", type=float, default=0.95)
    p.add_argument("--dry", action="store_true", help="no reverb")
    p.set_defaults(func=cmd_voice)
