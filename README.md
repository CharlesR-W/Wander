# Wander

Small, atmospheric, first-person places to walk through, built in Godot 4.7 with a Source-engine
look: architected rooms, real-world materials, pools of light from visible fixtures, haze, props
and sound. Some places carry a light narrative; most are just somewhere to walk.

The places are built by AI coding agents working through a small kit and CLI, with a person
directing. `AGENTS.md` is the agents' brief and the best description of how the project works.

## What's here

| path | contents |
|---|---|
| `places/` | one folder per place: `place.tscn`, `brief.md`, concept art, place-specific art, materials and sound. `night-office` is the worked example; `arctic-station` is the largest |
| `core/` | the kit (`Room`, `Stairs`, `Fixture`, doors, notes, ambience zones), the player controller, the look presets and the render harness |
| `assets/` | the shared library of CC0 / CC BY textures, models and sounds, plus props and materials promoted for reuse (`assets/shared/`) |
| `tools/wander/` | the `./wander` CLI: scaffolding, concept art, asset search and download, off-screen shots, walk tests, frame-time measurement |
| `docs/` | `RECIPES.md` (reusable tricks) and `WORKFLOW.md` |

## Running it

Requires Godot 4.7.2 and [uv](https://docs.astral.sh/uv/).

```bash
./wander play night-office        # open a place in the game
./wander shots night-office       # off-screen renders + contact sheet (needs cage, see AGENTS.md)
./wander --help
```

Or open the project in the Godot editor and run `places/<slug>/place.tscn`. In game: WASD and
mouse to walk, E to interact, hold right mouse to zoom, F2 to cycle quality.

Some commands use external services and read keys from a gitignored `.env.local`
(`tools/save-key.sh`): `concept` (OpenAI image generation) and `asset` downloads from Sketchfab
and Freesound. Poly Haven and ambientCG need no key.

## Licence and credits

Wander's own code, scenes and documentation are MIT-licensed (`LICENSE`). Third-party assets keep
their own licences: most are CC0 (Poly Haven, ambientCG, Freesound, Kenney); 37 models from
Sketchfab are CC BY 4.0 and are credited in [`CREDITS.md`](CREDITS.md), which is generated from
`assets/LICENSES.csv` by `tools/credits.py`. If you reuse those models, keep their attribution.
