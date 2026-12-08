#!/usr/bin/env python3
"""Cost of one quick-level run, from its stream.jsonl.

  tools/quick/cost.py docs/fast-levels/runs/<slug> [wall_clock_s]

Uses the terminal `result` message's aggregate usage (streamed assistant messages carry provisional
output counts and undercount output badly). A run with no result message, or an error result, is
marked INCOMPLETE: its partial figures are kept but it is not a completed proof.
Weights as docs/fast-levels/RETROSPECTIVE.md: input + 1.25 cache_write + 0.1 cache_read + 5 output.
"""
import json, pathlib, sys

out = pathlib.Path(sys.argv[1])
secs = sys.argv[2] if len(sys.argv) > 2 else "?"
result = None; calls = 0; seen = set(); renders = 0
part = dict(input=0, cache_write=0, cache_read=0, output=0)
for line in (out / "stream.jsonl").read_text().splitlines():
    try:
        m = json.loads(line)
    except Exception:
        continue
    if m.get("type") == "assistant":
        msg = m.get("message", {}); u = msg.get("usage", {})
        for c in msg.get("content", []):
            if c.get("type") == "tool_use" and c.get("name") == "Bash":
                cmd = c.get("input", {}).get("command", "")
                renders += sum(cmd.count(f"wander {k}") for k in ("shots", "walk", "perf"))
        if msg.get("id") in seen:
            continue
        seen.add(msg.get("id")); calls += 1
        part["input"] += u.get("input_tokens", 0); part["output"] += u.get("output_tokens", 0)
        part["cache_write"] += u.get("cache_creation_input_tokens", 0)
        part["cache_read"] += u.get("cache_read_input_tokens", 0)
    if m.get("type") == "result":
        result = m
ok = bool(result) and not result.get("is_error") and result.get("subtype") == "success"
if result and result.get("usage"):
    u = result["usage"]
    tot = dict(input=u.get("input_tokens", 0), cache_write=u.get("cache_creation_input_tokens", 0),
               cache_read=u.get("cache_read_input_tokens", 0), output=u.get("output_tokens", 0))
    src = "result aggregate"
else:
    tot = part; src = "streamed partials (output undercounted)"
w = tot["input"] + 1.25 * tot["cache_write"] + 0.1 * tot["cache_read"] + 5 * tot["output"]
lines = [f"status {'COMPLETE' if ok else 'INCOMPLETE'}", f"usage_source {src}",
         f"wall_clock_s {secs}", f"api_calls {calls}", f"render_commands {renders}"]
lines += [f"{k} {v}" for k, v in tot.items()]
lines += [f"weighted_units {w:.0f}", f"reported_cost_usd {result.get('total_cost_usd') if result else None}",
          f"num_turns {result.get('num_turns') if result else None}",
          f"duration_ms {result.get('duration_ms') if result else None}"]
(out / "cost.txt").write_text("\n".join(lines) + "\n")
if result:
    (out / "result.json").write_text(json.dumps(result, indent=1))
print("\n".join(lines))
