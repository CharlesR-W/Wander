"""Write places/arctic-station/audio/music/audition.html from candidates.json (self-contained page)."""
import html, json
from pathlib import Path

D = Path(__file__).resolve().parents[2] / "places/arctic-station/audio/music"
data = json.loads((D / "candidates.json").read_text())
FLAGTXT = {"beat": "regular pulse", "busy": "many attacks", "swells": "loudness swings",
           "seam": "audible loop join?", "speech-band": "strong 1–4 kHz (may mask speech)", "key": "off-key"}

secs = []
for area, tone in data["areas"].items():
    cs = [c for c in data["candidates"] if c["area"] == area]
    cs.sort(key=lambda c: (not c["shortlisted"], data["shortlist"][area].index(c["file"]) if c["shortlisted"] else 0, c["file"]))
    rows = []
    for c in cs:
        cid = c["file"].removeprefix("candidates/").removesuffix(".ogg")
        flags = ", ".join(FLAGTXT[f] for f in c["flags"]) or "none"
        p = c["prompt"].split(". ", 1)[-1]
        neg = "with negative prompt, cfg 3" if c["negative_prompt"] else "cfg 1"
        rows.append(f"""
<div class="cand{' short' if c['shortlisted'] else ''}" data-id="{cid}">
 <div class="top"><span class="name">{html.escape(cid)}</span>{'<span class="tag">shortlist</span>' if c['shortlisted'] else ''}
  <audio controls loop preload="none" src="{html.escape(c['file'])}"></audio>
  <span class="vote">{''.join(f'<label><input type="radio" name="{cid}" value="{v}">{v}</label>' for v in ('keep','maybe','no'))}</span></div>
 <div class="meta">Flags: {flags} · pulse {c['pulse']} · LRA {c['lra']} LU · join {c['seam']} · 1–4 kHz {c['speech_band']:.0%} · key {c['key_estimate']}{f" shifted {c['shift_semitones']:+d}" if c['shift_semitones'] else ''} · {c['duration']} s loop</div>
 <details><summary>Prompt (seed {c['seed']}, {neg})</summary><p>{html.escape(p)}</p></details>
</div>""")
    secs.append(f"<section><h2>{html.escape(area.replace('-', ' ').capitalize())}</h2><p class='tone'>{html.escape(tone)}</p>{''.join(rows)}</section>")

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Station music candidates</title><style>
:root{{--bg:#f4f3f0;--fg:#1d1d1b;--mut:#6b6a66;--card:#fff;--line:#dddbd5;--acc:#2f5d7c}}
@media (prefers-color-scheme:dark){{:root{{--bg:#17191b;--fg:#e6e4df;--mut:#9a9893;--card:#202326;--line:#33373b;--acc:#8fb8d6}}}}
body{{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;margin:0;padding:24px 16px 80px}}
main{{max-width:860px;margin:auto}} h1{{font-size:22px;margin:0 0 6px}} h2{{font-size:18px;margin:28px 0 2px}}
.tone{{color:var(--mut);margin:0 0 10px}} .lead{{color:var(--mut)}}
.cand{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin:8px 0}}
.cand.short{{border-left:4px solid var(--acc)}} .top{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
.name{{font-weight:600;min-width:120px}} .tag{{font-size:12px;color:var(--acc);border:1px solid var(--acc);border-radius:10px;padding:0 7px}}
audio{{height:32px;flex:1;min-width:220px}} .vote label{{margin-right:8px;font-size:14px}}
.meta{{color:var(--mut);font-size:13px;margin-top:4px}} details{{font-size:13px;color:var(--mut)}} details p{{margin:4px 0}}
#bar{{position:fixed;bottom:0;left:0;right:0;background:var(--card);border-top:1px solid var(--line);padding:8px 16px;display:flex;gap:10px;align-items:center}}
#out{{flex:1;font:12px monospace;height:34px}} button{{font:inherit;padding:4px 12px}}
</style></head><body><main>
<h1>Arctic station: music candidates</h1>
<p class="lead">Eight areas, six generated loops each, all centred on D so they can crossfade. Each loop is about 77 s, mastered to −30 LUFS (quieter than room tone will be). Shortlisted loops come first, chosen by measurement only: <b>nobody has listened to these yet</b>. Players start at 30% volume; listen with something playing over them, as you would in game. Mark keep, maybe or no, then copy the text at the bottom back to the agent.</p>
{''.join(secs)}
<p class="lead">Measures: pulse = beat regularity (0–1, lower is better); LRA = loudness range; join = spectral jump at the loop point relative to the rest (1 is seamless); 1–4 kHz = share of energy where speech lives. Generated with Stable Audio 3 medium on Modal. Prompts and seeds are in candidates.json.</p>
</main>
<div id="bar"><textarea id="out" readonly></textarea><button id="copy">Copy</button></div>
<script>
const K='arctic-music-votes';let v={{}};try{{v=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
document.querySelectorAll('audio').forEach(a=>{{a.volume=0.3;a.addEventListener('play',()=>document.querySelectorAll('audio').forEach(b=>{{if(b!==a)b.pause()}}))}});
function render(){{const o=document.getElementById('out');const e=Object.entries(v).sort();o.value=e.length?e.map(([k,x])=>k+': '+x).join('\\n'):'(no marks yet)'}}
document.querySelectorAll('input[type=radio]').forEach(r=>{{if(v[r.name]===r.value)r.checked=true;r.addEventListener('change',()=>{{v[r.name]=r.value;try{{localStorage.setItem(K,JSON.stringify(v))}}catch(e){{}}render()}})}});
document.getElementById('copy').onclick=()=>{{const o=document.getElementById('out');o.select();navigator.clipboard?.writeText(o.value)}};render();
</script></body></html>"""
(D / "audition.html").write_text(page)
print("wrote", D / "audition.html")
