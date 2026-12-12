# Releasing a place

Each released place is its own free itch.io project, Linux (x86_64) only. One command builds it:

```
./wander release <slug>                    # export, smoke-test, zip -> build/<slug>/dist/
./wander release <slug> --push             # ... and upload to itch.io (channel `linux`)
./wander release <slug> --push --github    # ... and attach the zip to GitHub release <slug>-v<version>
```

The command stops at the first problem and prints `release FAILED at <step>: <reason>`. Read the
reason: it says what to fix, or what to ask the user for.

## What it does

1. **Closure.** Works out the `res://` files the place needs: everything its scene references, every
   `res://` path written in its scripts and resources (also paths loaded at runtime), and scripts
   used only by `class_name`. Godot adds imported dependencies itself. The list is in
   `build/<slug>/logs/closure.txt`.
   Data files the game opens with `FileAccess` (`.json`, `.txt`, `.csv`, `.cfg`, … : `DATA` in
   `tools/wander/release.py`) are not resources, so they go in the preset's `include_filter`.
2. **Preset.** Writes this place's Linux preset into `export_presets.cfg` (generated and gitignored;
   other places' presets are kept). The preset carries the feature tag `wander_place_<slug>` with `-` changed
   to `_`. Release slugs must match `^[a-z0-9]+(-[a-z0-9]+)*$`, which keeps each tag unique.
3. **project.godot overrides** for that tag, under `[application]`: `run/main_scene.<tag>` (the game
   starts in the place), `config/name.<tag>` (window title) and `config/use_custom_user_dir.<tag>` +
   `config/custom_user_dir_name.<tag>="wander-<slug>"` (settings, caches and F12 screenshots go to
   `~/.local/share/wander-<slug>/`, not the shared editor folder). The editor ignores these lines.
4. **Export.** Headless release export, one self-contained binary with the data embedded, to
   `build/<slug>/out/<binary>.x86_64`. Waits for `.godot-import.lock`. Log: `build/<slug>/logs/export.log`.
   **Pack check:** the command then reads the pack inside the binary and fails if any closure file is
   missing from it (as itself, its `.import`/`.remap`, or compiled `.gdc`).
5. **Smoke test.** Runs the exported binary with `--headless` and a fresh user folder (a first
   launch) for 300 frames, about 20–25 s, no GPU needed. It fails on missing resources, script
   or shader errors, a crash, or user data landing outside `wander-<slug>`. Every resource and script loads
   headless, so this catches what a bad export breaks. Log: `build/<slug>/logs/smoke-headless/godot.log`.
   `--smoke-render` adds a second pass that really renders (Intel GPU in headless cage, presenting,
   600 frames, about 1–2 min plus any wait for a render lane) and reports the frame rate. Use it for
   a place's first release or after shader or renderer changes. On 2026-12-07 one of four rendered
   runs hung after start-up, under heavy load from other renders. The pass has a timeout, so a hang
   fails the release instead of blocking it: re-run once, and tell the user if it hangs again.
6. **Package** (runs alongside the smoke test). Stages `build/<slug>/stage/<binary>-<version>-linux/` with the binary, `README.txt`,
   `CREDITS.txt` (regenerated from `assets/LICENSES.csv`), `LICENSE.txt`, `GODOT_LICENSE.txt` and
   `GODOT_COPYRIGHT.txt`, then zips it to `build/<slug>/dist/<slug>-<version>-linux.zip` (+ `.sha256`).
7. `--push`: `butler push <stage dir> <itch>:linux --userversion <version>`.
8. `--github`: `gh release create <slug>-v<version>` with the zip, or `gh release upload --clobber`
   if that release already exists. The tag is created from the default branch's HEAD on GitHub, so
   push the commits you are releasing first.

Only one release runs at a time, for any place (`.godot-release.lock`, held through the push;
butler and gh inherit it, so it stays held while they run). A
second release waits and says so. Each run builds in `build/<slug>/.run-<pid>/` and replaces
`out/`, `stage/` and the zip in `dist/` only after every check has passed, so a failed run leaves
the previous good build in place.

Times on this laptop for arctic-station (a 665 MB binary, 342 MB zip), measured 2026-12-07: a
re-release takes about 55 s (export 10–20 s, headless smoke test 20–25 s, then about 15 s more to
finish the zip). Add 1–2 min for `--smoke-render`, plus the upload time for `--push`. The last line
the command prints lists each step's time.

## First-time setup for a place

1. **The itch.io page** (only the user can do this; butler cannot create projects): at
   <https://itch.io/game/new>, kind of project *Downloadable*, pricing *No payments*, project URL
   `<slug>`. Save it as a draft; the first push adds the upload, and the user publishes the page.
2. **`places/<slug>/release.json`**:

   ```json
   {
     "title": "Arctic Station",
     "itch": "<itch-user>/arctic-station",
     "version": "0.1",
     "binary": "ArcticStation",
     "description": "One or two sentences for the README."
   }
   ```

   `binary` is the executable's name (letters, digits, `-`, `_`). While `itch` contains the
   placeholder `ITCH_USER`, `--push` refuses to run. Ask the user for their itch.io username.
   Optional: `"extra_roots": ["res://path/to/thing.tres"]` for a file the smoke test reports missing
   that the closure could not see (for example a path built from pieces at runtime).
3. **README (optional).** `places/<slug>/README.txt` is used if present, otherwise
   `tools/wander/release_files/README.template.txt`. Both may use `{TITLE}`, `{title}`, `{version}`,
   `{binary}`, `{user_dir}` and `{description}`.
4. **The itch.io API key** (once per machine; only the user can provide it). The command looks for
   `BUTLER_API_KEY` in the environment, then in `.env.local` (gitignored), then for butler's own login in
   `~/.config/itch/butler_creds`. If none is found, `--push` stops before building and says so.
   Do not try to obtain the key yourself. Ask the user to run `butler login`, or to copy a key from
   <https://itch.io/user/settings/api-keys> and run `bash tools/save-key.sh BUTLER_API_KEY`.
   The command never prints the key.

## A new version

Bump `"version"` in `places/<slug>/release.json` (or pass `--version 0.2` for one run, which does not
change the file), then run `./wander release <slug> --push`. itch.io shows the version from
`--userversion`. Players using the itch app get the update as a patch. Commit `release.json` with the
version you shipped.

## Other flags

- `--skip-export` reuses the last exported binary (for example, to re-zip after editing the README).
- `--skip-smoke` skips the smoke test. Don't use it for a real release.
- `--smoke-render` adds the rendered smoke pass (above).
- `--smoke-frames N` sets how many frames each smoke pass runs (default 300 headless, 600 rendered).

## All levels in one executable (local play)

```
./wander release-all          # -> build/wander/out/Wander.x86_64
```

Builds one binary with every level listed in `core/hub/levels.json`, opening on the level-select
menu (`core/hub/hub.tscn`). It is for playing on this laptop: no zip, itch.io or GitHub step. To add
a level, add `{slug, title, line}` to a group in `levels.json`; a slug without a `place.tscn` is
left out of the build and named at the end. In a level, Esc opens the pause overlay
(`core/hub/pause.gd`, autoload `Pause`): Resume (recaptures the mouse), Back to menu, Quit. In a
single-place release the overlay has no "Back to menu".

Steps: closure (union of the levels' closures plus the hub; each place's `release.json`
`extra_roots` are honoured), preset with feature tag `wander_all` (main scene = hub, window title
`Wander`, user folder `~/.local/share/wander/`), headless export, pack check, then headless smoke
tests: the menu, and each level started directly with the user argument `--place=<slug>`
(`./Wander.x86_64 -- --place=night-office` works for playing too), four at a time (`--jobs`). A
failing menu fails the build and keeps the previous binary; a failing level is reported with its log
(`build/wander/logs/smoke-<slug>/godot.log`) but does not stop the build. `--skip-levels` tests the
menu only; `--skip-export` re-tests the last binary.
