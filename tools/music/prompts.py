"""Prompts for the arctic-station music layers (Stable Audio 3 medium).

Every layer is in D (a D drone, D minor/Dsus2 colour) so crossfades never clash.
Each area gets 3 prompt variants x 2 sampler settings = 6 candidates:
  "plain": cfg 1.0 (the distilled default, no negative prompt)
  "neg":   cfg 3.0 with NEGATIVE, to push away beats, melody and vocals.
Seeds are fixed so any candidate can be regenerated exactly.
"""

HEAD = "TrackType: Music, VocalType: Instrumental, Genre: Ambient, Genre: Drone, Key: D. "
NEGATIVE = ("drums, percussion, beat, rhythm, pulse, melody, lead, vocals, choir, piano notes, "
            "bass line, arpeggio, build-up, crescendo, ending, fade out")
SECONDS = 90

AREAS = {
    "arrival": {
        "tone": "Outside in the storm: almost nothing, a low unstable drone under the wind.",
        "prompts": [
            "A barely-there low drone on D, unstable and wavering, like a distant engine heard through a blizzard. Very sparse, dark, cold, no melody, no beat, constant level.",
            "Deep sub-bass hum centred on D that slowly drifts in and out of tune, thin airy noise above it, bleak polar emptiness. Static, no rhythm, no events.",
            "Minimal dark ambient: a single low organ-like tone on D with slow beating detuned partials, cold and grey, extremely sparse and continuous.",
        ],
    },
    "commons": {
        "tone": "Commons and living quarters: plain, lived-in, faint warmth.",
        "prompts": [
            "Soft warm ambient pad on D, gentle and plain, like a quiet kitchen at night. Slow, still, low in the mix, no melody, no beat.",
            "Calm homely drone, warm analog synth pad holding a D major chord with soft felt texture, very slow breathing swells, continuous, unobtrusive background.",
            "Warm low string pad sustaining D and A, soft and domestic, faint tape warmth, static and steady, no melody, no percussion.",
        ],
    },
    "library": {
        "tone": "Library: the warmest place, warmth that doesn't quite succeed; a warm, slightly unresolved pad.",
        "prompts": [
            "Warm ambient pad on D with an unresolved suspended second, wooden and soft, slightly melancholic, slow swells like breathing, no melody, no beat, continuous.",
            "Gentle warm drone of bowed strings and soft organ holding a Dsus2 chord that never resolves, cozy but wistful, snow outside, very slow and still.",
            "Soft analog pad on D with warm low mids and a faint cold shimmer on top, hopeful yet unresolved, static harmony, background ambience for reading.",
        ],
    },
    "observatory": {
        "tone": "Observatory: a glass dome over snow; open, airy, glassy, slow.",
        "prompts": [
            "Airy glassy ambient pad on D, open and spacious, soft high harmonics like wet fingers on glass, very slow, no melody, no beat, continuous.",
            "Wide spacious drone in D with crystalline shimmer and long reverb, bright cold light through glass, weightless and calm, static.",
            "Soft breathy synth pad holding D and A with gentle glass harmonica overtones, slowly evolving, open sky, serene, no rhythm.",
        ],
    },
    "rail": {
        "tone": "Rail ride over the crevasse in a white-out: suspended, a low drone, tension without threat.",
        "prompts": [
            "Suspended low drone on D with a faint unresolved fifth, held tension without threat, white-out, slow and steady, no melody, no beat, no build.",
            "Dark ambient drone, sustained low cello and synth on D, hovering and suspended, quiet unease that never resolves or grows, continuous.",
            "Low airy drone on D with slowly sliding high harmonics, floating over a void, tense but calm, static intensity, no rhythm.",
        ],
    },
    "far-room": {
        "tone": "Far room: a clean room never used; a quiet heartbreak. Near silence, one very faint sustained tone.",
        "prompts": [
            "A single very faint sustained tone on D, almost silent, soft and pure, tender and lonely, no movement, no melody, no beat.",
            "Near-silent ambient: one quiet sine-like pad note on A, very soft room air around it, still and tender, continuous.",
            "Extremely minimal soft drone on D, a quiet held organ note in an empty room, gentle sadness, nothing happens, constant level.",
        ],
    },
    "cavern": {
        "tone": "Ice cavern: a vast safe natural wonder; a long reverberant tone, deep and cold but not ominous.",
        "prompts": [
            "Vast reverberant drone on D in a huge ice cave, deep and cold but peaceful and wondrous, long slow swells, no melody, no beat.",
            "Deep cathedral-like ambient pad on D with enormous natural reverb, cold crystalline overtones, awe and calm, static and continuous.",
            "Low sustained bowed tone on D echoing in a giant frozen cavern, soft icy shimmer high above, grand but gentle, no rhythm, no build.",
        ],
    },
    "cavern-room": {
        "tone": "The room above the cavern: the nicest room, used as a workroom that faces away from its view; near silence, related to the far room.",
        "prompts": [
            "A faint warm sustained tone on D, almost silent, quiet and plain, a little sad, held steady, no melody, no beat.",
            "Near-silent soft pad on D and A, warm but distant, like a lamp left on in a quiet room, still and continuous.",
            "Very minimal quiet drone on D with a hint of warmth and a distant cold echo beneath, tender and unspoken, constant level.",
        ],
    },
}


def jobs():
    out = []
    for ai, (area, a) in enumerate(AREAS.items()):
        n = 0
        for pi, p in enumerate(a["prompts"]):
            for mode in ("plain", "neg"):
                n += 1
                out.append({
                    "area": area, "nn": f"{n:02d}", "prompt": HEAD + p,
                    "negative": NEGATIVE if mode == "neg" else None,
                    "cfg": 3.0 if mode == "neg" else 1.0, "mode": mode,
                    "seed": 1000 * (ai + 1) + 10 * pi + (1 if mode == "neg" else 0),
                    "seconds": SECONDS,
                })
    return out
