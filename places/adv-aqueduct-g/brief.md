# The Water That Remembers

A pale grass steppe crossed by a colossal broken aqueduct; water falls into a bell pool while its source tower stands on a distant mesa. A walk beside the ruined waterworks ends with the source beacon waking in evening light.

The two dream-aqueduct concepts show pale gold grasses, warm grey ashlar, dark aged bronze, bleached timber, blue water, and a huge clouded sky. Tall semicircular arches recede toward a raised tableland. Several broken spans and their rubble interrupt the line. A circular pool, irregular standing stones and one framed bell anchor the foreground. Concept 2 supplies the low warm light and cool shadows; concept 1 supplies the open scale and pale ground. Existing HDR sky is an approximation of the painted towering clouds.

Route: Grass Approach → Bell Pool → Last Repair Camp → Avenue of the Keepers → Lantern Cut → Source Court. The aqueduct is scenery, not a walking deck; the broad cut climbs the mesa beside it.

Events: the pool bell is answered from the source tower; arriving at the cut lights the way uphill; a crank at the source wakes the tower beacon and turns the light toward evening. No puzzle locks, narrator, or written lore.

Past, in five lines:
The tower gathered water above the dry plain.
Keepers walked the avenue to tend the channel and its lamps.
The pool bell called uphill when the water failed.
Repairers brought a crane and camped beside the fallen spans, then left.
The channel still flows, and the old signals still answer.

Sound: quiet open-country wind and grass, waterfall at the pool, close bell and distant answer, lantern catches and beacon chime. No music.

2026-12-07 21:44:36–22:16 PST — Built and verified; 7 shots runs + 2 walk runs = 9 render runs, plus one terminated perf attempt. Final check passed and all 13 walk legs passed. No subagents, play, or commits. Finished before the 23:15 feature cutoff and 23:35 hard stop.

The finished route uses existing relics, events, water, terrain and nature kits. Local additions are the hand-authored pool coping and scene arrangement, local look/ground materials, and a pale straw card made with the shared make_moor_tufts.py generator (seed 29, 110 blades). No per-level GDScript, new external assets, or edits outside this place. The tower is an exterior destination; the route stays beside the channel rather than walking its deck. These are unconfirmed design choices made during the unattended run.

Final verification: check passed; the final walk passed all 13 legs in 193 seconds at normal speed (about 464 m walked). The final full shot set is _shots/20261207-220919-shots/, inspected at full resolution, with sheet.png and before/after event views. The water probe places the 31.6 m waterfall foot on bell_pool. All three event sequences start and complete under the existing probe. The trigger-scanning probe reported a previously freed instance at core/kit/events/probe.gd:97 after activating the controls; direct sequence runs completed but reported ObjectDB/resource cleanup warnings at exit. The walk logs the existing agent_radius-to-cell-size rounding warning. These shared tools were not edited.

Failures and recovered tooling issues: the ./wander wrapper could not write its uv cache, and its escalation request failed; the already approved equivalent uv run --quiet --project tools wander command worked. Initial reads guessed nonexistent showroom/event/environment/check paths; corrected by reading the actual source paths. An initial shots image path did not exist, and large contact sheets exceeded image-tool output limits; exact timestamp paths and smaller contact-sheet review copies worked. System Python lacked Pillow; the repository virtualenv supplied it. The single final perf invocation exited 143 before producing a report (_shots/20261207-221155-perf/ is empty); frame time remains unmeasured.

Known limits: the photographed clouds are less towering than the concepts, the distant grass and rock faces remain simplified, and the pool reflection can look silvery. A surviving pier stands in the pool. Human play still needs to verify bell-answer audibility, wind/water balance, actual interaction ray reach and discoverability, grass/bird/water motion, and the sky-transition timing (the two looks use different HDR panoramas). Next: strengthen the mesa's close rock detail; improve the cloud bank and pool reflection; tune sound and event timing after a human walk.
