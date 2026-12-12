"""Round 3: write ~/Results/Wander/arctic-music-audition-3/index.html from candidates3.json + shortlist3.json there.

shortlist3.json: {"area": ["id", ...]} in page order (3-5 per area). Tracks wired into station_music.gd are
tagged "in game now" (matched by file name). Each candidate shows a player, its source and licence, length, and
its loudness over time (the arc) with a moving playhead. Self-contained page; audio is in audio/<area>/."""
import html, json, re
from pathlib import Path

OUT = Path.home() / "Results/Wander/arctic-music-audition-3"
REPO = Path(__file__).resolve().parents[2]
cands = {(c["area"], c["id"]): c for c in json.loads((OUT / "candidates3.json").read_text())}
short = json.loads((OUT / "shortlist3.json").read_text())
gd = (REPO / "places/arctic-station/station_music.gd").read_text()
INGAME = set(re.findall(r'candidates3/([^/"]+/[^/"]+)\.ogg"\)', gd))
TONE = {
    "arrival": "Outside in the storm on arrival: bleak, wide, lonely; the theme that announces the place.",
    "commons": "Commons and living quarters: plain, lived-in, faint warmth.",
    "library": "The library nave: the warmest place, warmth that doesn't quite succeed. Starts on the reveal.",
    "observatory": "The glass dome over snow: open, airy, glassy. Starts on the reveal.",
    "rail": "The rail ride over the crevasse in a white-out (130 s, the span's peak at the middle): tension without threat.",
    "far-room": "The far room, a clean room never used: a quiet heartbreak. Starts on the reveal.",
    "cavern": "The ice cavern: a vast, safe natural wonder. Starts on the reveal.",
    "cavern-room": "The small house in the cavern, the nicest room: intimate, related to the far room. Starts on the reveal.",
}
FLAGTXT = {"vocal?": "voice-like modulation (check for choir)", "drums?": "percussive and regular (drums?)",
           "bass-heavy": "little above 200 Hz (thin on laptop speakers)", "flat": "little arc (under 5 LU rise and fall)",
           "soft": "no strong arrivals", "clipped": "clipped in the source"}


def mmss(s):
    s = int(round(s)); return f"{s // 60}:{s % 60:02d}"


def svg(c):
    cur, W, H, lo, hi = c["curve"], 320, 54, -40.0, -10.0
    n = max(len(cur) - 1, 1)
    pts = " ".join(f"{i / n * W:.1f},{H - (min(max(v, lo), hi) - lo) / (hi - lo) * H:.1f}" for i, v in enumerate(cur))
    px = c["peak_s"] / n * W
    return (f'<svg class="arc" viewBox="0 0 {W} {H}" preserveAspectRatio="none" data-dur="{c["duration"]}">'
            f'<line x1="0" x2="{W}" y1="{H - (-14 - lo) / (hi - lo) * H:.1f}" y2="{H - (-14 - lo) / (hi - lo) * H:.1f}" class="ref"/>'
            f'<polyline points="{pts}"/><line x1="{px:.1f}" x2="{px:.1f}" y1="0" y2="{H}" class="pk"/>'
            f'<line x1="0" x2="0" y1="0" y2="{H}" class="ph"/></svg>')


def source(c):
    if c["engine"] == "human":
        lic = f'<a href="{html.escape(c["license_url"])}">{html.escape(c["license"])}</a>'
        who = html.escape(c["composer"] + (f", {c['performer']}" if c.get("performer") else ""))
        return (f'<a href="{html.escape(c["url"])}">“{html.escape(c["title"])}”</a> by {who} · {lic}',
                html.escape(c.get("why", "")))
    eng = "Stable Audio 3 medium" if c["engine"] == "sa3" else "ACE-Step 1.5 XL"
    extra = " (continues round 2’s arrival s02 from 1:10)" if c.get("init") else ""
    direction = c.get("direction") or ", ".join(c.get("prompt", "").split(", ")[:2])
    prompt = re.sub(r"^TrackType:[^.]*?Key: [A-G][#b]? (major|minor)\. ", "", c.get("prompt", ""))
    if c.get("structure"):
        prompt += "\n\nStructure: " + c["structure"].replace("\n\n", " ")
    return (f"Generated: {eng}{extra} · {html.escape(direction)} · seed {c.get('seed')}", html.escape(prompt))


secs = []
for area, ids in short.items():
    rows = []
    for cid in ids:
        c = cands[(area, cid)]
        src, why = source(c)
        key = f"{area}/{cid}"
        flags = ", ".join(FLAGTXT.get(f, f) for f in c["flags"]) or "none"
        rows.append(f"""
<div class="cand{' game' if key in INGAME else ''}">
 <div class="top"><span class="name">{html.escape(cid)}</span>{'<span class="tag">in game now</span>' if key in INGAME else ''}<span class="src">{src}</span></div>
 <div class="mid"><audio controls preload="none" src="{html.escape(c['file'])}"></audio>{svg(c)}</div>
 <div class="meta">{mmss(c['duration'])} · peak at {mmss(c['peak_s'])} ({c['peak_at']:.0%}) · rises {c['rise']} LU to it, falls {c['fall']} LU after · punch {c['punch']} LU ({c['hits']} arrivals) · range {c['lra']} LU{f" (quiet passages lifted up to {c['lifted_db']} dB)" if c['lifted_db'] else ''} · above 200 Hz {c['hf200']:.0%} · flags: {flags}
  <span class="vote">{''.join(f'<label><input type="radio" name="{key}" value="{v}">{v}</label>' for v in ('keep', 'maybe', 'no'))}</span></div>
 {f'<details><summary>{"Prompt" if c["engine"] != "human" else "Why this one"}</summary><p>{why}</p></details>' if why else ''}
</div>""")
    secs.append(f"<section><h2>{html.escape(area.replace('-', ' ').capitalize())}</h2><p class='tone'>{html.escape(TONE.get(area, ''))}</p>{''.join(rows)}</section>")

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Station music, round 3: pieces with punch and arc</title><style>
:root{{--bg:#f4f3f0;--fg:#1d1d1b;--mut:#6b6a66;--card:#fff;--line:#dddbd5;--acc:#2f5d7c;--pk:#c0612b}}
@media (prefers-color-scheme:dark){{:root{{--bg:#17191b;--fg:#e6e4df;--mut:#9a9893;--card:#202326;--line:#33373b;--acc:#8fb8d6;--pk:#e08a55}}}}
body{{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif;margin:0;padding:24px 16px 80px}}
main{{max-width:900px;margin:auto}} h1{{font-size:22px;margin:0 0 6px}} h2{{font-size:18px;margin:30px 0 2px}}
a{{color:var(--acc)}} .tone{{color:var(--mut);margin:0 0 10px}} .lead{{color:var(--mut)}}
.cand{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin:8px 0}}
.cand.game{{border-left:4px solid var(--acc)}} .top{{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline}}
.name{{font-weight:600;min-width:90px}} .src{{font-size:14px}}
.tag{{font-size:12px;background:var(--acc);color:var(--card);border-radius:10px;padding:0 7px}}
.mid{{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:6px 0}} audio{{height:32px;flex:1;min-width:240px}}
svg.arc{{width:320px;height:54px;background:var(--bg);border-radius:4px}} svg polyline{{fill:none;stroke:var(--fg);stroke-width:1.4}}
svg .pk{{stroke:var(--pk);stroke-width:1.5;stroke-dasharray:3 2}} svg .ref{{stroke:var(--line)}} svg .ph{{stroke:var(--acc);stroke-width:2}}
.meta{{color:var(--mut);font-size:13px}} .vote{{margin-left:8px;white-space:nowrap}} .vote label{{margin-right:8px;font-size:14px;color:var(--fg)}}
details{{font-size:13px;color:var(--mut)}} details p{{margin:4px 0}}
#bar{{position:fixed;bottom:0;left:0;right:0;background:var(--card);border-top:1px solid var(--line);padding:8px 16px;display:flex;gap:10px;align-items:center}}
#out{{flex:1;font:12px monospace;height:34px}} button{{font:inherit;padding:4px 12px}}
</style></head><body><main>
<h1>Arctic station: music, round 3 — pieces with punch and arc</h1>
<p class="lead">You asked for real tracks with both punch and arc. These are whole pieces rather than loops: a theme, a build, a peak, a release. In the game each one now starts from its beginning when you enter its area (on the reveal in the library, dome, far room, cavern and cavern house), plays through once, and is followed by room tone; it does not loop. The blue-edged track in each area is what the game plays now. Most candidates are human-composed and freely licensed (Scott Buckley and Kevin MacLeod, CC BY 4.0, credited in CREDITS.md; public-domain recordings where noted); the rest are generated with Stable Audio 3, asked for a written-out shape. Every track is levelled by its loudest section, so the peaks are equally loud everywhere and the quiet openings sit below them as composed; very quiet passages are lifted a little so they survive a laptop fan. <b>Nobody has listened to these.</b> The picks and the curves come from measurement and the composers’ own descriptions.</p>
<p class="lead">The curve beside each player is loudness over time (3 s windows; the grey line is the level every peak is set to, the dashed line is where the peak falls; the blue line follows playback). Punch is the biggest sudden rise into the loud section. Mark keep, maybe or no, then copy the text at the bottom back to the agent.</p>
{''.join(secs)}
</main>
<div id="bar"><textarea id="out" readonly></textarea><button id="copy">Copy</button></div>
<script>
const K='arctic-music-votes-3';let v={{}};try{{v=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
document.querySelectorAll('.cand').forEach(c=>{{const a=c.querySelector('audio'),s=c.querySelector('svg'),ph=s.querySelector('.ph');a.volume=0.6;
 a.addEventListener('play',()=>document.querySelectorAll('audio').forEach(b=>{{if(b!==a)b.pause()}}));
 a.addEventListener('timeupdate',()=>{{const x=320*a.currentTime/(a.duration||+s.dataset.dur);ph.setAttribute('x1',x);ph.setAttribute('x2',x)}});
 s.addEventListener('click',e=>{{const r=s.getBoundingClientRect();a.currentTime=(e.clientX-r.left)/r.width*(a.duration||+s.dataset.dur);a.play()}});}});
function render(){{const o=document.getElementById('out');const e=Object.entries(v).sort();o.value=e.length?e.map(([k,x])=>k+': '+x).join('\\n'):'(no marks yet)'}}
document.querySelectorAll('input[type=radio]').forEach(r=>{{if(v[r.name]===r.value)r.checked=true;r.addEventListener('change',()=>{{v[r.name]=r.value;try{{localStorage.setItem(K,JSON.stringify(v))}}catch(e){{}}render()}})}});
document.getElementById('copy').onclick=()=>{{const o=document.getElementById('out');o.select();navigator.clipboard?.writeText(o.value)}};render();
</script></body></html>"""
(OUT / "index.html").write_text(page)
print("wrote", OUT / "index.html")
