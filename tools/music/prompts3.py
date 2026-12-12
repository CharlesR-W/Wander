"""Third round of arctic-station music prompts (2026-12-10): composed pieces with punch and arc.

The user, after round 2 (steady 30-100 s loops): "Lets definitely get some real tracks for the music, I
think there needs to be both punch and arc". So these ask Stable Audio 3 medium (up to 380 s) for whole
pieces with a written-out shape: a quiet opening statement of a theme, a build, a peak with weight
(timpani, low brass, full strings: orchestral punch, never a drum kit), and a release. Each piece is
sized to where it plays (the rail ride is 130 s with the span's peak in the middle; the cavern and the
library are reveals that want a long swell). The negative prompt no longer forbids build-ups or
crescendos, only drum kits, vocals and noise.

Each area: 3 directions x 2 seeds at cfg 3 with NEGATIVE = 6 candidates (`g01`-`g06`). Arrival also
gets continuations of round 2's `arrival/s02` (the track the user liked): its first 70 s kept and the
model asked to carry it on into a build and peak (`c01`-`c03`, inpainting from 70 s to the end).
"""
HEAD = "TrackType: Music, VocalType: Instrumental, "
NEGATIVE = ("drum kit, drum beat, hi-hat, kick drum, snare, electronic drums, loop, vocals, singing, voice, "
            "lyrics, rap, distorted, noise, lo-fi hiss, comedy, upbeat pop")
SEEDS = (7101, 7102)

# area -> (seconds, [(direction label, prompt), ...])
DIRS = {
    "arrival": (200, [
        ("cold strings, theme and storm swell", "Genre: Cinematic, Genre: Contemporary Classical, Key: D minor. "
         "A slow, lonely orchestral piece for arriving alone at a polar station in a blizzard. It opens with a low "
         "D drone in cellos and a cold, glassy pad; a solo viola states a simple, aching four-note theme. The "
         "strings gradually thicken and rise, French horns enter, and around two thirds of the way through it "
         "builds to a powerful, wide climax with full strings, low brass and a rolling timpani swell, before "
         "falling away to the lone viola and the drone. 52 BPM, no drum kit."),
        ("piano and strings, slow build", "Genre: Cinematic, Genre: Neo-Classical, Instruments: Piano, Strings, "
         "Key: D minor. Epic but intimate film score for a lone figure walking into snow. A sparse piano motif in "
         "D minor over held strings, repeated and developed; cellos and basses join, the harmony moves to B-flat "
         "and F, the dynamics grow steadily into a heavy emotional peak with deep timpani hits and swelling brass, "
         "then a quiet, unresolved ending on solo piano. 60 BPM, no drum kit."),
        ("dark ambient orchestral", "Genre: Dark Ambient, Genre: Cinematic, Key: D minor. A vast, cold, cinematic "
         "ambient piece: wind-like synth textures and a low bowed string drone open it, a mournful cello melody "
         "emerges, and the whole orchestra slowly swells over several minutes into a huge, slow climax with "
         "booming low percussion hits and brass, then recedes into the wind. Bleak, wide, lonely, 50 BPM."),
    ]),
    "commons": (160, [
        ("felt piano, a small theme", "Genre: Neo-Classical, Instruments: Piano, Key: D major. A tender, homely "
         "solo felt piano piece with a clear, singable melody. It starts quiet and simple, the melody returns "
         "fuller with warm left-hand chords, grows to a heartfelt forte climax in the middle, then settles back to "
         "the quiet opening phrase and ends softly. Lived-in, a kitchen at night in a remote station. 66 BPM."),
        ("piano and strings, warm", "Genre: Cinematic, Genre: Neo-Classical, Instruments: Piano, Strings, Key: D "
         "major. A warm, gentle piece for piano and a small string section: a simple piano melody, strings enter "
         "underneath, the piece builds to a full, emotional swell with the whole section, then thins back to piano "
         "alone. Comforting but a little lonely. 62 BPM, no drums."),
        ("Rhodes and strings", "Genre: Ambient, Genre: Cinematic, Instruments: Electric Piano, Strings, Key: D "
         "major. Soft Rhodes electric piano chords and a warm melody, joined by cello and soft strings; it slowly "
         "grows into a rich, glowing peak and then fades back to the Rhodes alone. Calm, homely, 60 BPM, no drums."),
    ]),
    "library": (200, [
        ("string chorale, big swell", "Genre: Contemporary Classical, Genre: Cinematic, Instruments: Strings, Key: "
         "D major. A slow, tender chorale for string orchestra in a great reading room on a winter night. It "
         "begins softly in the violas and cellos, a long-breathed melody passes to the violins, the harmony keeps "
         "leaning toward B minor, and it swells to an overwhelming, warm fortissimo climax with full strings and "
         "horns, then subsides into a quiet, not-quite-resolved ending. 54 BPM, no drums."),
        ("piano and cello duet with orchestra", "Genre: Neo-Classical, Genre: Cinematic, Instruments: Piano, Cello, "
         "Strings, Key: D major. An intimate duet for felt piano and solo cello that opens out into a full string "
         "orchestra: a long, wistful cello melody over sparse piano chords, then the orchestra rises beneath it to "
         "a sweeping, heartfelt climax, then everything falls back to cello and piano. Warmth that doesn't quite "
         "succeed. 56 BPM, no drums."),
        ("cinematic, theme and release", "Genre: Cinematic, Instruments: Piano, Strings, French Horn, Key: D major. "
         "A beautiful, melancholic film score cue: a gentle piano theme, strings and a French horn take it up, "
         "it builds patiently to a big, emotional orchestral peak with timpani, and resolves into a hushed coda. "
         "Warm, wistful, 58 BPM, no drum kit."),
    ]),
    "observatory": (180, [
        ("celesta and strings, rising awe", "Genre: Cinematic, Genre: Ambient, Instruments: Celesta, Strings, Synth "
         "Pad, Key: D major. A glassy, luminous piece under a glass dome over snow at night. Celesta and harp play "
         "a slow, sparkling motif over an airy pad; high strings enter and the music rises steadily into a vast, "
         "radiant climax full of awe, with soaring violins and soft timpani rolls, then dissolves back into "
         "shimmering celesta. 56 BPM, no drum kit."),
        ("ambient orchestral, open sky", "Genre: Ambient, Genre: Cinematic, Key: D major. Wide, airy synth pads and "
         "soft high strings drift through slow lydian chords; a gentle glass-harmonica melody floats above; the "
         "texture slowly swells into a huge, bright, serene peak with brass and strings, then fades into open "
         "space. Crystalline, open sky, 50 BPM."),
        ("piano and pads, wonder", "Genre: Cinematic, Genre: Neo-Classical, Instruments: Piano, Synth Pad, Strings, "
         "Key: D major. Bright, slow piano arpeggios and a simple theme under a starry sky, warm pads and strings "
         "grow beneath it into a soaring, emotional climax, then a quiet ending on a single piano chord. Wonder "
         "and solitude, 60 BPM, no drums."),
    ]),
    "rail": (140, [
        ("ostinato, tension to mid-span peak", "Genre: Cinematic, Instruments: Strings, Key: D minor. A suspenseful "
         "but not threatening orchestral cue for a slow cable-car crossing over a crevasse in a white-out. A quiet "
         "pulsing string ostinato in D minor, low cellos and a held high note; it builds steadily, horns and "
         "timpani swells join, reaching a tense, powerful peak halfway through, then eases down and settles on a "
         "calm chord as the car arrives. 70 BPM, no drum kit."),
        ("suspended pads to swell", "Genre: Cinematic, Genre: Ambient, Key: D minor. Suspended, hovering string "
         "harmonics and a low drone; a slow repeating piano figure gives motion; the tension grows with rising "
         "strings and deep booming hits to a big swell in the middle, then releases into calm sustained chords. "
         "Tension without threat, 64 BPM."),
        ("minimalist pulse", "Genre: Contemporary Classical, Genre: Minimalism, Instruments: Strings, Piano, Key: D "
         "minor. A minimalist piece with repeating piano and string patterns that slowly add layers and intensity "
         "to an emotional, driving climax in the middle, then thin out to a single sustained note. Motion, height, "
         "suspense, 72 BPM, no drum kit."),
    ]),
    "far-room": (150, [
        ("solo piano, heartbreak", "Genre: Neo-Classical, Instruments: Piano, Key: D minor. A sparse, heartbreaking "
         "solo piano piece in an empty room: a simple, fragile melody with long silences, which grows once into a "
         "full, aching forte passage with deep chords, then returns to the fragile melody and ends on a single "
         "unresolved note. 56 BPM."),
        ("cello and piano, elegy", "Genre: Contemporary Classical, Instruments: Cello, Piano, Format: Duo, Key: D "
         "minor. A quiet elegy for solo cello and piano: a long, sorrowful cello line over soft chords, rising to "
         "one intense, emotional climax before falling to a whisper. Intimate, lonely, 52 BPM."),
        ("string quartet, quiet grief", "Genre: Contemporary Classical, Instruments: Strings, Format: Quartet, Key: "
         "D minor. A slow, quiet string quartet: muted violins, a tender viola melody, the four voices gradually "
         "swelling into one heartfelt peak and then fading into a held, unresolved chord. 50 BPM, no drums."),
    ]),
    "cavern": (220, [
        ("vast orchestral reveal", "Genre: Cinematic, Genre: Ambient, Key: D major. A vast, awe-filled orchestral "
         "reveal of a huge ice cavern. A deep, reverberant low string tone and shimmering high harmonics open it; "
         "horns state a noble, slow theme; the orchestra swells into an immense, majestic climax with timpani and "
         "full brass and strings, then slowly recedes into the cold reverberant tone. Wonder, safe, not ominous. "
         "50 BPM, no drum kit."),
        ("choir-like pads, wonder", "Genre: Ambient, Genre: Cinematic, Key: D major. Deep, cold, cathedral-like "
         "ambient music: long reverberant synth pads and soft wordless choir texture, a slow rising melody on "
         "strings, building to a huge glowing peak with deep percussion hits, then a long, peaceful fade. Vast, "
         "natural wonder, 48 BPM."),
        ("piano and orchestra, majestic", "Genre: Cinematic, Genre: Neo-Classical, Instruments: Piano, Strings, "
         "Brass, Key: D major. A slow, majestic piece: a few reverberant piano notes in a vast space, strings "
         "rise beneath, the theme grows into a magnificent full-orchestra climax with timpani, then fades back to "
         "the lone piano. Awe and calm, 54 BPM, no drum kit."),
    ]),
    "cavern-room": (160, [
        ("piano, gentle resolution", "Genre: Neo-Classical, Instruments: Piano, Key: D major. A gentle, warm solo "
         "felt piano piece, the nicest room in the world at the end of a long walk: a simple melody that grows "
         "into a heartfelt, full climax and then resolves peacefully onto a home chord. Intimate, 62 BPM."),
        ("piano and cello, homecoming", "Genre: Neo-Classical, Instruments: Piano, Cello, Format: Duo, Key: D major. "
         "A tender duet for piano and cello: a slow, hopeful melody, rising to one warm, emotional peak, then "
         "settling into a calm, resolved ending. Quiet comfort after a long journey. 56 BPM, no drums."),
        ("small strings and piano", "Genre: Cinematic, Instruments: Piano, Strings, Key: D major. A small, intimate "
         "chamber piece for piano and soft strings: quiet beginning, a slow swell to a heartfelt peak, then a "
         "peaceful, resolved ending. Warm, solitary, content, 58 BPM, no drums."),
    ]),
}

# Continuations of round 2's arrival/s02 (raw WAV on the volume): keep 0..KEEP s, generate to the end.
CONT_SRC = "/out/raw2/arrival/s02.wav"
CONT_KEEP = 70
CONT_SECONDS = 200
CONT_PROMPT = ("Genre: Dark Ambient, Genre: Cinematic, Key: D minor. A cold, bleak orchestral piece for a polar "
               "blizzard: low bowed cello and viola hold a D drone under a slightly detuned string pad. The strings "
               "slowly gather and rise, horns enter, and it builds into a powerful, wide climax with full strings, "
               "low brass and a rolling timpani swell, then falls away to the lonely drone. 50 BPM, no drum kit.")


def jobs() -> list[dict]:
    out = []
    for area, (secs, dirs) in DIRS.items():
        n = 0
        for label, p in dirs:
            for seed in SEEDS:
                n += 1
                out.append({"area": area, "nn": f"g{n:02d}", "direction": label, "prompt": HEAD + p,
                            "negative": NEGATIVE, "cfg": 3.0, "seed": seed, "seconds": secs, "raw": "raw3"})
    for i, seed in enumerate((7201, 7202, 7203), 1):
        out.append({"area": "arrival", "nn": f"c{i:02d}", "direction": "continuation of round-2 s02",
                    "prompt": HEAD + CONT_PROMPT, "negative": NEGATIVE, "cfg": 3.0, "seed": seed,
                    "seconds": CONT_SECONDS, "raw": "raw3", "init": CONT_SRC,
                    "inpaint": f"{CONT_KEEP},{CONT_SECONDS}"})
    return out
