"""Round 2: write places/arctic-station/audio/music/audition2.html from candidates2.json (self-contained page).

Same format as audition.py (sections per area, players, marks in localStorage), new candidates only."""
import html, json
from pathlib import Path

D = Path(__file__).resolve().parents[2] / "places/arctic-station/audio/music"
data = json.loads((D / "candidates2.json").read_text())
import re
INGAME = set(re.findall(r'audio/music/(candidates2/[^"]+\.ogg)', (D.parent.parent / "station_music.gd").read_text()))
FLAGTXT = {"beat": "regular pulse", "drums?": "percussive energy (drums?)", "vocal?": "syllable-rate modulation (voice?)",
           "bass-heavy": "little above 200 Hz", "gaps": "long near-silent gaps", "noisy": "noise-like spectrum",
           "clipped": "clipped samples", "swells": "loudness swings", "seam": "audible loop join?",
           "speech-band": "strong 1–4 kHz", "key": "off-key", "level": "level off target"}

secs = []
for area, tone in data["areas"].items():
    cs = [c for c in data["candidates"] if c["area"] == area]
    cs.sort(key=lambda c: (not c["shortlisted"], data["shortlist"][area].index(c["file"]) if c["shortlisted"] else 0, c["file"]))
    rows = []
    for c in cs:
        cid = c["file"].removeprefix("candidates2/").removesuffix(".ogg")
        flags = ", ".join(FLAGTXT[f] for f in c["flags"]) or "none"
        p = c["prompt"].split(". ", 1)[-1]
        eng = "Lyria" if c["engine"] == "lyria" else "Stable Audio 3"
        neg = (f"seed {c['seed']}, " + ("negative prompt, cfg 3" if c["negative_prompt"] else "cfg 1")) if c["engine"] == "sa3" else "no seed or negative prompt in this API"
        rows.append(f"""
<div class="cand{' short' if c['shortlisted'] else ''}" data-id="{cid}">
 <div class="top"><span class="name">{html.escape(cid)}</span><span class="eng">{eng} · {html.escape(c['direction'])}</span>{'<span class="tag">shortlist</span>' if c['shortlisted'] else ''}{'<span class="tag game">in game now</span>' if c['file'] in INGAME else ''}
  <audio controls loop preload="none" src="{html.escape(c['file'])}"></audio>
  <span class="vote">{''.join(f'<label><input type="radio" name="{cid}" value="{v}">{v}</label>' for v in ('keep','maybe','no'))}</span></div>
 <div class="meta">Flags: {flags} · above 200 Hz {c['hf200']:.0%} · pulse {c['pulse']} · percussive {c['perc']:.0%} · attacks {c['onsets']:.0f}/min · swing {c['swing_db']} dB · join {c['seam']} · key {c['key_estimate']}{f" shifted {c['shift_semitones']:+d}" if c['shift_semitones'] else ''} · {c['duration']} s loop</div>
 <details><summary>Prompt ({html.escape(c['model'])}; {neg})</summary><p>{html.escape(p)}</p></details>
</div>""")
    secs.append(f"<section><h2>{html.escape(area.replace('-', ' ').capitalize())}</h2><p class='tone'>{html.escape(tone)}</p>{''.join(rows)}</section>")

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Station music candidates, round 2</title><style>
:root{{--bg:#f4f3f0;--fg:#1d1d1b;--mut:#6b6a66;--card:#fff;--line:#dddbd5;--acc:#2f5d7c}}
@media (prefers-color-scheme:dark){{:root{{--bg:#17191b;--fg:#e6e4df;--mut:#9a9893;--card:#202326;--line:#33373b;--acc:#8fb8d6}}}}
body{{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;margin:0;padding:24px 16px 80px}}
main{{max-width:860px;margin:auto}} h1{{font-size:22px;margin:0 0 6px}} h2{{font-size:18px;margin:28px 0 2px}}
.tone{{color:var(--mut);margin:0 0 10px}} .lead{{color:var(--mut)}}
.cand{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin:8px 0}}
.cand.short{{border-left:4px solid var(--acc)}} .top{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
.name{{font-weight:600;min-width:110px}} .eng{{font-size:13px;color:var(--mut);min-width:190px}} .game{{background:var(--acc);color:var(--card)}} .tag{{font-size:12px;color:var(--acc);border:1px solid var(--acc);border-radius:10px;padding:0 7px}}
audio{{height:32px;flex:1;min-width:220px}} .vote label{{margin-right:8px;font-size:14px}}
.meta{{color:var(--mut);font-size:13px;margin-top:4px}} details{{font-size:13px;color:var(--mut)}} details p{{margin:4px 0}}
#bar{{position:fixed;bottom:0;left:0;right:0;background:var(--card);border-top:1px solid var(--line);padding:8px 16px;display:flex;gap:10px;align-items:center}}
#out{{flex:1;font:12px monospace;height:34px}} button{{font:inherit;padding:4px 12px}}
</style></head><body><main>
<h1>Arctic station: music candidates, round 2</h1>
<p class="lead">After round 1 you asked for actual background music rather than drones, and for something you can hear. These are new: each area has two musical directions (instruments, slow harmony and melody; arrival, rail and cavern keep one drone-leaning direction), all in or near D and slow, so areas crossfade without clashing. Every loop is levelled to −18 LUFS (about 12 dB louder than round 1) with most of its energy above 200 Hz, so laptop speakers can carry it, and the loop point is placed where the music matches its own opening. <b>Nobody has listened to these.</b> The shortlist (first, blue edge) and the flags come from measurement only: a high-pass, beat, percussion, voice and loudness screen. Tracks marked “in game now” are what the build plays in each area (picked by measurement and fit to the prompt, favouring composed music over drones). Players start at 50% volume. Mark keep, maybe or no, then copy the text at the bottom back to the agent. Round 1 is not on this page.</p>
{''.join(secs)}
<p class="lead">Measures: above 200 Hz = share of energy a laptop speaker can reproduce; pulse = beat regularity (0–1); percussive = share of energy in the percussive part of a harmonic/percussive split; attacks = note or hit onsets per minute; swing = loudest minus quietest 3 s; join = spectral jump at the loop point relative to the rest (1 is seamless). Engines: Stable Audio 3 medium on Modal, and Google Lyria where noted. Prompts, seeds and all measures are in candidates2.json.</p>
</main>
<div id="bar"><textarea id="out" readonly></textarea><button id="copy">Copy</button></div>
<script>
const K='arctic-music-votes-2';let v={{}};try{{v=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
document.querySelectorAll('audio').forEach(a=>{{a.volume=0.5;a.addEventListener('play',()=>document.querySelectorAll('audio').forEach(b=>{{if(b!==a)b.pause()}}))}});
function render(){{const o=document.getElementById('out');const e=Object.entries(v).sort();o.value=e.length?e.map(([k,x])=>k+': '+x).join('\\n'):'(no marks yet)'}}
document.querySelectorAll('input[type=radio]').forEach(r=>{{if(v[r.name]===r.value)r.checked=true;r.addEventListener('change',()=>{{v[r.name]=r.value;try{{localStorage.setItem(K,JSON.stringify(v))}}catch(e){{}}render()}})}});
document.getElementById('copy').onclick=()=>{{const o=document.getElementById('out');o.select();navigator.clipboard?.writeText(o.value)}};render();
</script></body></html>"""
(D / "audition2.html").write_text(page)
print("wrote", D / "audition2.html")
