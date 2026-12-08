#!/usr/bin/env python3
"""Write docs/fast-levels/runs/<slug>/summary.md from the stage folders make.sh left.

  tools/quick/summary.py <slug>

Per stage: model, exit, wall-clock, tokens by type, weighted units (input + 1.25 cache_write +
0.1 cache_read + 5 output, no model price factor), API-equivalent dollars (Claude Code's own
total_cost_usd), render commands. Then totals, the final sheet, and every reviewer verdict and score.
"""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parents[2]
slug = sys.argv[1]
runs = root / "docs/fast-levels/runs" / slug


def cost(d: pathlib.Path) -> dict:
    out = {}
    f = d / "cost.txt"
    if f.exists():
        for line in f.read_text().splitlines():
            k, _, v = line.partition(" ")
            out[k] = v.split("  ")[0].strip()
    return out


def num(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


order = []
if (runs / "stages.txt").exists():
    for s in (runs / "stages.txt").read_text().split():
        if s not in order:
            order.append(s)
idea = (runs / "idea.txt").read_text().strip() if (runs / "idea.txt").exists() else "?"
settings = (runs / "settings.txt").read_text().strip().replace("\n", "; ") if (runs / "settings.txt").exists() else ""

rows, tot = [], dict(wall=0.0, usd=0.0, units=0.0, renders=0, inp=0, cw=0, cr=0, out=0)
for s in order:
    d = runs / s; c = cost(d)
    if not c:
        c = {"status": "NO-COST-FILE"}
    model = (d / "model.txt").read_text().strip() if (d / "model.txt").exists() else "?"
    ex = (d / "exit.txt").read_text().strip() if (d / "exit.txt").exists() else "?"
    w, u, usd, r = num(c.get("wall_clock_s")), num(c.get("weighted_units")), num(c.get("reported_cost_usd")), int(num(c.get("render_commands")))
    tot["wall"] += w; tot["units"] += u; tot["usd"] += usd; tot["renders"] += r
    for k, kk in (("input", "inp"), ("cache_write", "cw"), ("cache_read", "cr"), ("output", "out")):
        tot[kk] += int(num(c.get(k)))
    rows.append(f"| {s} | {model.replace('claude-', '')} | {ex} {c.get('status', '')} | {w / 60:.1f} | "
                f"{int(num(c.get('input')) + num(c.get('cache_write')))//1000}k / {int(num(c.get('cache_read')))//1000}k / {int(num(c.get('output')))//1000}k | "
                f"{u / 1e6:.2f} M | ${usd:.2f} | {r} |")

reviews = []
for s in order:
    f = runs / s / "REVIEW.md"
    if "review" in s and ".try" not in s and f.exists():
        t = f.read_text()
        v = re.search(r"(?im)^\**\s*verdict:?\**:?\s*(.+)$", t)
        sc = re.search(r"(?im)score:?\**:?\s*([\d.]+)\s*/\s*10", t)
        reviews.append(f"- **{s}**: {sc.group(1) + '/10' if sc else 'no score'}. {v.group(1).strip() if v else (t.strip().splitlines() or ['(empty review)'])[0]}")

def walk_status(f: pathlib.Path) -> str:
    import json
    try:
        d = json.loads(f.read_text())
        legs = d.get("legs") or (d.get("walk") or {}).get("legs") or []
    except Exception:
        return "no walk report"
    bad = [f"{l.get('to') or l.get('name')}: {l.get('status')}" for l in legs if l.get("status") != "ok"]
    return f"{len(legs) - len(bad)}/{len(legs)} legs ok" + (f" (FAILING: {', '.join(bad)})" if bad else "")


walk_final = walk_status(root / "places" / slug / "_shots" / "walk" / "report.json")
sheets = [runs / s / "sheet.png" for s in order if (runs / s / "sheet.png").exists() and "review" not in s]
lines = [f"# {slug}: quick-level summary", "", f"**Idea:** {idea}", "", f"Settings: {settings}", "",
         "| stage | model | exit | wall min | fresh in / cache read / out tokens | weighted | API $ | render cmds |",
         "|---|---|---|---|---|---|---|---|", *rows,
         f"| **total** | | | **{tot['wall'] / 60:.1f}** | {(tot['inp'] + tot['cw'])//1000}k / {tot['cr']//1000}k / {tot['out']//1000}k | "
         f"**{tot['units'] / 1e6:.2f} M** | **${tot['usd']:.2f}** | **{tot['renders']}** |", "",
         "Weighted units: input + 1.25 cache_write + 0.1 cache_read + 5 output (no model price factor, so "
         "Opus and Sonnet units are not the same money; API $ carries the price). API $ is Claude Code's own total_cost_usd. "
         "Rows named `<stage>.tryN` are earlier failed attempts; their cost is included in the total. Render cmds counts `wander shots|walk|perf` in the builder's Bash calls.", "",
         f"**Final walk:** {walk_final}", *([f"**Walk gate (make.sh):** {(runs / 'walk_gate.txt').read_text().strip()}", ""]
                                            if (runs / "walk_gate.txt").exists() else []), "",
         "## Reviews (fresh Opus reviewer, images and idea only)", *(reviews or ["- none"]), "",
         "## Sheets", *(f"- {p.relative_to(root)}" for p in sheets),
         f"- final, live: places/{slug}/_shots/shots/sheet.png", ""]
(runs / "summary.md").write_text("\n".join(lines))
print("\n".join(lines))
