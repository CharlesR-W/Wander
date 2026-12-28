Hello, and thank you for taking this on. You are working in the Wander repo (Godot 4.7; small walkable
first-person places built by agents) at ~/Programming/Wander. This is a trial of a faster, coarser way to
build. Speed matters more than polish; lighting and look are secondary.

Read first: AGENTS.md (CLI table, golden rules, gotchas), the section "Placing set pieces by relation" in
docs/fast-levels/QUICK.md, then `places/{SLUG}/furnish_notes.md` (room rectangles, keep-clear spots and
what already stands in each room; written by the agent who built the rooms) and `places/{SLUG}/layout.toml`.

## This stage: FURNISH `places/{SLUG}/`
The rooms exist. Your job is the furniture, placed with `tools/quick/place.py` from a
`places/{SLUG}/placement.toml` you write: zones and clear spots from furnish_notes.md, then pieces by
relation. Look at `furniture_plan.png` after every run of the tool (it is free and instant); render only
when the plan looks right. Get `furniture.tscn` into the place once: through layout.toml and
`./wander scaffold` if the scaffold will regenerate this place without losing the hand edits already in
place.tscn (check first; the room builder added nodes by hand), otherwise as one hand-added instance at the
origin in place.tscn.

{SOURCE}

What each room should hold is in the wing brief at the end ("Set pieces per room"). Nothing may imply a
second person (one chair at each spot). Sturdy furniture. Not cluttered: more empty floor than you expect.
Where furnish_notes.md says a module already has its own version of something, do not double it.

Also fix, because they are broken rather than a matter of taste:
- The route has not passed `walk` yet: the outside door of the boot room was changed after the last walk
  and is untested. `./wander walk {SLUG}` must end all ok.
- From outside (the spawn view), the building reads as empty frames you can see through rather than a
  solid building. If that is a quick facade fix, do it; if not, leave it and say so.

Hard limits (renders are shared and were the main cost of the original build): at most **4 picture runs**
(`shots`, `shots --draft`, `plan` each count) and **3 `walk` runs**. `./wander check {SLUG}` is free. The last
picture run must be a full `./wander shots {SLUG}` (not a draft); look at the full-size images, not only
the sheet. No `perf`, `bake`, `play`. No redesign after renders: fix only what is broken (floating or
sunk pieces, pieces facing the wall, blocked doors, wrong scale, black rooms). Only write inside
`places/{SLUG}/`. No new scripts or downloaded assets. Do not commit or push.

## Final reply (short)
What you placed per room and from which source, what you substituted or left out and why, the walk
result, picture runs and walk runs used, how many times you ran place.py, and the two or three things
that cost you the most time. Add one dated line to the status log in brief.md.

---
