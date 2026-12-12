"""Second round of arctic-station music prompts (2026-12-08): real background music, not drones.

The user, after the first round: "I would like at least some of them to be actual background music
rather than just noise ... many of them have their audio very hard to hear." So these ask for
instruments, harmony and slow melody, matched to each area's mood (`tone`, unchanged from prompts.py).
Everything stays in D (D minor / D major / Dsus, F major as the relative) and slow (50-66 BPM), no
drums, so crossfading between areas while walking does not jar. Arrival, rail and cavern each keep one
drone-leaning direction, but with audible mid-range content and moving harmony.

Each area: 2 directions x 2 sampler settings (cfg 1 plain; cfg 3 with NEGATIVE) = 4 Stable Audio
candidates. Seeds are fixed. `lyria` holds the same directions phrased for Lyria (plain prose).
"""
from prompts import AREAS as OLD

HEAD = "TrackType: Music, VocalType: Instrumental, "
NEGATIVE = ("drums, percussion, beat, kick, hi-hat, vocals, singing, voice, lyrics, "
            "build-up, crescendo, loud, distorted, noise, sub-bass rumble")
SECONDS = 100

DIRS = {
    "arrival": [
        ("drone, moving", "Genre: Dark Ambient, Genre: Cinematic, Key: D minor. "
         "A cold, bleak ambient piece for a polar blizzard: low bowed cello and viola hold a D drone while a soft, "
         "slightly detuned analogue string pad slowly moves between D minor and B-flat major chords. Clear mid-range "
         "warmth in the violas, a faint high glassy shimmer, very slow, 50 BPM, no drums, lonely and wide."),
        ("solo cello over pad", "Genre: Ambient, Genre: Contemporary Classical, Key: D minor. "
         "A slow, lonely solo cello melody in D minor, long bowed notes with space between phrases, over a quiet "
         "cold string pad and soft wind-like synth texture. Sparse, grey, patient, like walking into snow. 52 BPM, "
         "no drums, no percussion."),
    ],
    "commons": [
        ("felt piano", "Genre: Ambient, Genre: Neo-Classical, Instruments: Piano, Key: D major. "
         "Sparse felt piano, close-mic'd and soft, playing a slow simple melody with gentle chords in D major, a "
         "little worn and homely, like a kitchen at night in a remote station. Warm room sound, quiet and plain, "
         "60 BPM, no drums."),
        ("Rhodes and warm pads", "Genre: Ambient, Genre: Lo-Fi, Instruments: Electric Piano, Synth Pad, Key: D major. "
         "Warm analogue synth pads with a soft Rhodes electric piano playing slow, unhurried chords and a gentle "
         "melody in D major. Lived-in and comfortable, faint tape warmth, calm background music, 58 BPM, no drums, "
         "no beat."),
    ],
    "library": [
        ("string ensemble", "Genre: Contemporary Classical, Genre: Ambient, Instruments: Strings, Key: D major. "
         "A soft chamber string ensemble playing a slow, tender chorale in D major that keeps leaning toward B minor "
         "and never quite resolves. Warm violas and cellos, a quiet violin line on top, wistful: warmth that doesn't "
         "quite succeed, snow outside the windows. 54 BPM, no drums."),
        ("piano and cello", "Genre: Neo-Classical, Instruments: Piano, Cello, Format: Duo, Key: D major. "
         "A slow, intimate duet for felt piano and cello in D major with suspended, unresolved chords. The piano "
         "plays sparse warm chords, the cello a long gentle melody. Cosy but melancholic, a reading room on a long "
         "winter night. 56 BPM, no drums."),
    ],
    "observatory": [
        ("celesta and vibraphone", "Genre: Ambient, Instruments: Celesta, Vibraphone, Synth Pad, Key: D major. "
         "Glassy celesta and soft vibraphone play a slow, sparse melody in D major with a bright lydian colour, over "
         "an airy synth pad with long reverb. Open, spacious, weightless, cold light through a glass dome over snow. "
         "56 BPM, no drums."),
        ("airy pads and high strings", "Genre: Ambient, Genre: Cinematic, Key: D major. "
         "Wide airy synth pads and soft high strings drift through slow chords in D major and G major, with a gentle "
         "glass-harmonica melody floating above. Serene, open sky, crystalline and calm, long reverb. 50 BPM, "
         "no drums."),
    ],
    "rail": [
        ("drone, suspended strings", "Genre: Cinematic, Genre: Dark Ambient, Instruments: Strings, Key: D minor. "
         "Suspended cinematic ambient: low strings hold D while the upper strings slowly shift chords from D minor "
         "to B-flat and C, hovering and unresolved. Tension without threat, floating over a white void. Clear "
         "mid-range, no drums, no build-up, 52 BPM."),
        ("slow piano ostinato", "Genre: Minimalism, Genre: Ambient, Instruments: Piano, Strings, Key: D minor. "
         "Cinematic minimalism: a soft, slow repeating piano figure in D minor over sustained low strings and a "
         "quiet synth pad, patient and suspended, like a long journey through fog. Gentle, steady, no drums, "
         "no percussion, 60 BPM."),
    ],
    "far-room": [
        ("sparse solo piano", "Genre: Neo-Classical, Instruments: Piano, Key: D minor. "
         "Very sparse solo piano in D minor, slow and quiet, a few soft notes with long silences, a small sad melody "
         "that stops short. An empty, clean room; a quiet heartbreak. Intimate felt piano, soft room reverb, 50 BPM."),
        ("solo cello and organ", "Genre: Contemporary Classical, Instruments: Cello, Organ, Key: D minor. "
         "A slow, mournful solo cello melody in D minor, quiet and tender, over a very soft sustained reed organ "
         "chord. Restrained, lonely, nothing dramatic, an elegy for something that never arrived. 48 BPM, no drums."),
    ],
    "cavern": [
        ("drone, vast bowed strings", "Genre: Ambient, Genre: Drone, Key: D major. "
         "Vast ambient piece in an enormous ice cave: deep bowed strings and soft organ-like pads hold D while "
         "slow chords shift to G and A beneath high crystalline bell tones. Cathedral reverb, deep and cold but "
         "peaceful and full of wonder, never ominous. 50 BPM, no drums."),
        ("choir-like pads", "Genre: Ambient, Genre: Cinematic, Instruments: Synth Pad, Key: D major. "
         "Slow, wordless choir-like synth pads and soft bowed glass in D major, rising and falling gently through "
         "simple chords, with enormous natural reverb. Awe, wonder and calm, a safe natural marvel. 48 BPM, "
         "no drums, no lyrics."),
    ],
    "cavern-room": [
        ("piano and distant strings", "Genre: Neo-Classical, Genre: Ambient, Instruments: Piano, Strings, Key: D major. "
         "Soft piano plays slow, warm chords in D major with a hint of minor colour, distant strings sustained "
         "underneath. Tender and unspoken, like a lamp left on in a quiet workroom with its back to a beautiful view. "
         "54 BPM, no drums."),
        ("string trio", "Genre: Contemporary Classical, Instruments: Violin, Viola, Cello, Format: Trio, Key: D minor. "
         "A quiet string trio playing a slow, tender, slightly sad piece in D minor moving to F major, soft and "
         "close, warm but distant. Restrained and still, 52 BPM, no drums."),
    ],
}

AREAS = {a: {"tone": OLD[a]["tone"], "dirs": DIRS[a]} for a in DIRS}


def jobs():
    out = []
    for ai, (area, a) in enumerate(AREAS.items()):
        n = 0
        for di, (label, p) in enumerate(a["dirs"]):
            for mode in ("plain", "neg"):
                n += 1
                out.append({
                    "area": area, "nn": f"s{n:02d}", "direction": label, "prompt": HEAD + p,
                    "negative": NEGATIVE if mode == "neg" else None,
                    "cfg": 3.0 if mode == "neg" else 1.0, "mode": mode, "engine": "sa3",
                    "seed": 5000 + 100 * ai + 10 * di + (1 if mode == "neg" else 0),
                    "seconds": SECONDS,
                })
    return out


def lyria_prompt(p: str) -> str:
    """The same direction for Lyria: drop the AudioSparx tag prefix, keep the prose."""
    return p.split(". ", 1)[-1] if p.startswith(("Genre:", "TrackType:")) else p
