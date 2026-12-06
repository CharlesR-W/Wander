# How I imagine using Wander

Notes for you, the user. Agent instructions are in `AGENTS.md`.

## The shape of a session

1. **Start a thread in the Wander project** and say what you want, as loosely as you like:
   "a laundromat at 3am, rain outside, nothing happens", or "the house from the dream I described",
   or "somewhere to walk for 20 minutes while I listen to a book".
2. **The agent asks a few questions** and fills in `places/<slug>/brief.md`: mood, 2–5 spaces, the
   route, sound. It may push back on scope. That's deliberate.
3. **Concepts.** The agent generates around 4 GPT-image concepts and shows them to you. You pick one,
   or ask for mixes ("the light from #2, the room from #3"). This is the cheapest point to change
   direction.
4. **The agent builds and looks.** It works in a loop: change the level, render the views off-screen,
   compare against the concept and the previous render, keep or revert. It also runs an automatic
   walk-through to catch unwalkable stairs and gaps. You don't need to watch. It shows you shots at
   milestones.
5. **You walk it.** Use the Play button in T3 (or `./wander play <slug>`). Controls:

   | key | action |
   |---|---|
   | WASD | move |
   | Shift | faster |
   | Ctrl | crouch |
   | E or left click | interact |
| right mouse (hold) | zoom |
   | F2 | quality level |
   | F3 | fps |
   | F11 | fullscreen |
   | F12 | screenshot, saved into the place's `_shots/user/` |

   Then tell the agent what felt off ("too bright", "the corridor is boring", "I wanted to linger
   by the window"). Screenshots taken with F12 are a good way to point at things.

Places are small on purpose. A single finished room with good light and sound beats a grey
fortress. You can always add a wing later.

## What each tool is for

- **GPT-image (`wander concept`)**: art direction, plus flat in-game art such as posters,
  paintings, signs, notes and window backdrops. Not tiling textures: free CC0 libraries do those better.
- **Poly Haven / ambientCG (`wander asset`)**: real PBR textures and photoscanned props, CC0, with
  licences logged in `assets/LICENSES.csv`.
- **Kokoro TTS (`wander voice`)**: narration, if a place wants it. It works fine for drafts. For a
  place you care about, your own voice or a better TTS would be a real upgrade.
- **The harness (`shots`, `walk`, `plan`, `perf`)**: the agent's eyes. Renders happen off-screen in
  a hidden compositor and never take focus.

## Performance on this laptop

Both GPUs (Intel UHD 630 and Quadro P620) are modest. At 1600×900 with everything on, the testbed
room ran at about 14 fps. The default "medium" quality renders at 60% resolution and upscales
with FSR, which gives roughly 25–35 fps. F2 cycles quality levels. A walking sim is fine at 30 fps,
and the slightly soft look suits the Source aesthetic. If it feels sluggish, try `low`, or run
with `WANDER_GPU=1 ./wander play` to use the NVIDIA card (somewhat faster in tests).

## Things I deliberately didn't build (yet)

- **An MCP server.** The CLI plus `AGENTS.md` covers everything an agent needs, and it's easier to
  debug. An MCP would be worth it only if we wanted a live link into a running editor.
- **TrenchBroom / `.map` brushwork.** Godot's own editor plus the `Room` and CSG kit is enough for now.
  If you ever want to hand-draw levels in a Hammer-like editor, the `func_godot` plugin can be added.
- **Baked lightmaps.** Godot can't bake them from a script. Realtime lights, fog and optional VoxelGI
  are what we use.
- **Music generation.** See the open questions.
- **Web/desktop export.** Easy to add when you want to share a place.

## Open questions for you

- **Music.** If you'll usually listen to an audiobook, places should probably ship with room tone and
  ambience only, plus an optional music bed you can toggle. Do you want generated music (e.g. a
  local model), licensed or CC0 ambient tracks, or none?
- **Narrative.** Default to none, with optional notes or narration per place?
- **Sharing.** Should finished places go on a site (a web export), or stay local?
- **Comfort.** Mouse sensitivity, walk speed (currently 2.4 m/s, deliberately slow), head bob
  (subtle) and FOV (72°) are all easy to change.
