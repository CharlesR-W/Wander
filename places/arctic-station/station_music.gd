extends Node
## Arctic Station music: one composed piece per area, played through once when the player arrives.
##
## TO CHANGE A TRACK: edit the path in TRACKS below (one line per area). Round-3 candidates (pieces with an arc,
## 2026-12-10) are in audio/music/candidates3/<area>/ and on the audition page
## ~/Results/Wander/arctic-music-audition-3/index.html (tools/music/README.md, "Round 3"). Paths are literal
## preloads so the exporter finds them. The round-2 loops are still in audio/music/candidates2/; the comment
## after each line names its round-2 file (without res://, so the exporter does not pack it), so going back is a
## one-line edit. A loop put back plays once too, ending with `end_fade`, as it has no ending of its own.
##
## Which area the player is in: the wings' AmbientZone boxes (room tones) say which wing, and WING_AREA maps
## wing -> area (ZONE_AREA overrides single zones; the smallest box containing the player wins). Inside the
## rail car: "rail". Outside every zone on the surface: "arrival" (the storm). Underground between zones:
## the current track carries on. An area of "" is silence (the tower: its radio is the music there).
## All players are on the "Music" bus (M mutes it); the bus falls back to Master if it does not exist.
##
## How it plays (2026-12-10, round 3: the user asked for "real tracks ... both punch and arc"):
##  - Pieces, not loops: entering an area starts its piece from the top (the REVEAL areas' zones begin where
##    the space opens up, so their piece lands on the reveal, with a quicker fade). It plays through once.
##  - Rest: when a piece ends, room tone has the floor for `rest` s before any other piece may start (a REVEAL
##    area heard for the first time is the exception: its reveal is the moment). The same piece waits
##    `replay_after` s before it plays again, so lingering in one place does not repeat it; staying on past
##    that starts it again from the top.
##  - Equal-power crossfade between areas: each track has a fade position x in 0..1 and plays at
##    sin(x * pi/2) (amplitude), so the sum stays level. Arrivals quick (`fade_in`, `fade_in_reveal`),
##    departures slower (`fade_out`). A doorway dither just reverses the fades from where they are.
##  - Resume: a piece faded out mid-way is paused, not stopped. Back within `resume_window` s it carries on where
##    it was; later it starts again from the top.
##  - Level: every round-3 file has its loud section (95th percentile of 3 s loudness) at -14 LUFS, so the
##    peaks are equal and the quiet openings sit below as composed; `volume_db` puts that peak at about
##    -23 LUFS indoors (round 2's bed was -31, its swell -27; room tones -45, outdoor wind about -31).
## WANDER_MUSIC_LOG=1 prints area changes and piece starts/ends; =levels also prints each audible track's
## level every 0.5 s.

const TRACKS := {
	"arrival": preload("res://places/arctic-station/audio/music/candidates3/arrival/s02.ogg"),  # Stable Audio 3, round 2's opening piece, played once; round 2: candidates2/arrival/s02.ogg
	"commons": preload("res://places/arctic-station/audio/music/candidates3/commons/h-sb-amberlight.ogg"),  # Scott Buckley, Amberlight (CC BY 4.0); round 2: candidates2/commons/s03.ogg
	"library": preload("res://places/arctic-station/audio/music/candidates3/library/h-sb-echoes.ogg"),  # Scott Buckley, Echoes (CC BY 4.0); round 2: candidates2/library/s04.ogg
	"observatory": preload("res://places/arctic-station/audio/music/candidates3/observatory/h-km-frost-waltz.ogg"),  # Kevin MacLeod, Frost Waltz (CC BY 4.0); round 2: candidates2/observatory/s02.ogg
	"rail": preload("res://places/arctic-station/audio/music/candidates3/rail/g02.ogg"),  # Stable Audio 3, peaks mid-ride; round 2: candidates2/rail/s04.ogg
	"far-room": preload("res://places/arctic-station/audio/music/candidates3/far-room/h-sb-in-this-moment.ogg"),  # Scott Buckley, In This Moment (CC BY 4.0); round 2: candidates2/far-room/s03.ogg
	"cavern": preload("res://places/arctic-station/audio/music/candidates3/cavern/h-sb-titan.ogg"),  # Scott Buckley, Titan (CC BY 4.0); round 2: candidates2/cavern/s04.ogg
	"cavern-room": preload("res://places/arctic-station/audio/music/candidates3/cavern-room/h-sb-first-snow.ogg"),  # Scott Buckley, First Snow (CC BY 4.0); round 2: candidates2/cavern-room/s01.ogg
}
## Per-track trim in dB on top of `volume_db`: outdoors (under the wind, about -31 LUFS) and on the ride sit lower.
const TRIM := {"arrival": -4.0, "rail": -3.0}
## Areas entered at a reveal (the library nave, the dome, the cavern, the far room, the cavern room): the piece
## lands faster, on the moment of seeing, and its first hearing is not held back by another piece's rest.
const REVEAL := ["library", "observatory", "cavern", "far-room", "cavern-room"]

const WING_AREA := {
	"Arrival": "arrival", "Commons": "commons", "L1": "commons", "Library": "library",
	"LibraryCentre": "library", "Tower": "", "Observatory": "observatory", "Crossing": "rail",
	"FarRoom": "far-room", "Cavern": "cavern",
}
## Zone path relative to the place root -> area, where it differs from its wing's.
const ZONE_AREA := {
	"Cavern/House/HouseTone": "cavern-room",
}

## Level of each piece's loud section is about -14 LUFS in the file + volume_db (+ TRIM).
@export var volume_db := -9.0
@export var fade_in := 3.0
@export var fade_in_reveal := 1.2
@export var fade_out := 6.0
## Last seconds of a piece fade to silence (round-3 files already end softly; a round-2 loop put back does not).
@export var end_fade := 3.0
## Seconds the player must stay in a new area before its piece starts (a step through a doorway and back
## does nothing; longer dithers just reverse the fades).
@export var hold_time := 0.5
@export var resume_window := 120.0
## Room tone only, after a piece ends, before another piece may start.
@export var rest := 90.0
## Before the same piece plays again (staying in its area that long starts it again from the top).
@export var replay_after := 600.0
@export var rail_car: NodePath = ^"../Crossing/RailCar"

var _zones: Array = []          # [AABB, area, volume]
var _players := {}              # area -> AudioStreamPlayer
var _x := {}                    # area -> fade position 0..1
var _left := {}                 # area -> time it faded out mid-piece (paused)
var _ended := {}                # area -> time its piece last played to the end
var _rest_until := -INF
var _current := "?"
var _pending := ""
var _pending_t := 0.0
var _tick := 0.0
var _time := 0.0
var _log := ""
var _log_t := 0.0


func _ready() -> void:
	if Engine.is_editor_hint(): return
	_log = OS.get_environment("WANDER_MUSIC_LOG")
	for a in TRACKS:
		var p := AudioStreamPlayer.new()
		var s: AudioStream = TRACKS[a]
		if "loop" in s:
			s.loop = false                        # pieces play once; _on_finished starts the rest
		p.stream = s
		p.bus = &"Music"
		p.volume_db = -80.0
		p.name = "Music_" + String(a).replace("-", "_")
		p.finished.connect(_on_finished.bind(a))
		add_child(p)
		_players[a] = p
		_x[a] = 0.0
		_left[a] = -INF
		_ended[a] = -INF
	# Wings build their zones in _ready; collect them a few frames later.
	for i in 3: await get_tree().process_frame
	_collect()


func _collect() -> void:
	var root := get_parent()
	for wing_name in WING_AREA:
		var w := root.get_node_or_null(NodePath(wing_name))
		if w == null: continue
		for z in w.find_children("*", "Area3D", true, false):
			var sc: Script = z.get_script()
			if sc == null or not sc.resource_path.ends_with("ambient_zone.gd"): continue
			var rel := String(root.get_path_to(z))
			var area: String = ZONE_AREA.get(rel, WING_AREA[wing_name])
			for cs in z.find_children("*", "CollisionShape3D", true, false):
				var shape := (cs as CollisionShape3D).shape
				if shape == null: continue
				var local := AABB(-(shape as BoxShape3D).size * 0.5, (shape as BoxShape3D).size) if shape is BoxShape3D \
					else shape.get_debug_mesh().get_aabb()
				var box: AABB = (cs as Node3D).global_transform * local
				_zones.append([box, area, box.get_volume()])
	if _log != "":
		print("station_music: %d zone boxes" % _zones.size())

func _process(dt: float) -> void:
	if _zones.is_empty(): return
	_time += dt
	_fade(dt)
	_tick += dt
	if _tick < 0.1: return
	var step := _tick
	_tick = 0.0
	_maybe_start()
	var pl := get_tree().get_first_node_in_group("player") as Node3D
	if pl == null: return
	var want := area_at(pl.global_position)
	if want == "?" or want == _current:
		_pending = ""; return
	if _current == "?":       # first pick: start at once
		_switch(want); return
	if want != _pending:
		_pending = want; _pending_t = 0.0
	_pending_t += step
	if _pending_t >= hold_time:
		_switch(want)

## The area for a world position: "" = silence, "?" = keep what is playing.
func area_at(p: Vector3) -> String:
	var car := get_node_or_null(rail_car) as Node3D
	if car:
		var local := car.global_transform.affine_inverse() * p
		if absf(local.x) < 1.25 and absf(local.z) < 1.9 and local.y > -0.5 and local.y < 2.8:
			return "rail"
	var best := "?"; var bv := INF
	var chest := p + Vector3(0, 1.0, 0)     # the player's origin may sit at floor level, on a zone's bottom face
	for z in _zones:
		var box: AABB = z[0]
		if (box.has_point(p) or box.has_point(chest)) and float(z[2]) < bv:
			bv = z[2]; best = z[1]
	if best == "?" and p.y > -2.0:
		return "arrival"
	return best

func _switch(area: String) -> void:
	if _log != "":
		print("station_music: t=%.1f %s -> %s" % [_time, _current, area])
	_current = area
	_pending = ""
	if area == "" or not _players.has(area): return
	var p: AudioStreamPlayer = _players[area]
	if float(_x[area]) > 0.02 and p.playing:
		return                                    # still sounding (a turn back mid-fade): just fade up again
	if p.stream_paused and _time - float(_left[area]) < resume_window:
		p.stream_paused = false                   # back soon: carry on where it was
		_say("resume", area)
		return
	p.stop()
	p.stream_paused = false
	_maybe_start()


## Start the current area's piece from the top if it is silent and allowed to play now.
func _maybe_start() -> void:
	var a := _current
	if a == "" or not _players.has(a): return
	var p: AudioStreamPlayer = _players[a]
	if p.playing or p.stream_paused: return
	if _time - float(_ended[a]) < replay_after: return
	var first_reveal := REVEAL.has(a) and is_inf(float(_ended[a]))
	if _time < _rest_until and not first_reveal: return
	_x[a] = 0.0
	p.play()
	_say("start", a)


func _on_finished(a: String) -> void:
	# A piece played to its end: room tone has the floor for a while.
	_ended[a] = _time
	_rest_until = _time + rest
	_x[a] = 0.0
	(_players[a] as AudioStreamPlayer).volume_db = -80.0
	_say("end", a)


func _say(what: String, a: String) -> void:
	if _log != "":
		print("station_music: t=%.1f %s %s" % [_time, what, a])


func _fade(dt: float) -> void:
	for a in _players:
		var p: AudioStreamPlayer = _players[a]
		var x: float = _x[a]
		var on: bool = a == _current and p.playing and not p.stream_paused
		if not on and x <= 0.0: continue
		if on:
			x = minf(x + dt / (fade_in_reveal if REVEAL.has(a) else fade_in), 1.0)
		else:
			x = maxf(x - dt / fade_out, 0.0)
		_x[a] = x
		if x <= 0.0:
			p.volume_db = -80.0
			if p.playing:
				p.stream_paused = true            # keeps its place for a return within resume_window
				_left[a] = _time
			continue
		var amp := sin(x * PI * 0.5)              # equal-power: the two amplitudes' squares sum to 1
		var left := p.stream.get_length() - p.get_playback_position()
		if end_fade > 0.0 and left < end_fade:
			amp *= clampf(left / end_fade, 0.0, 1.0)
		p.volume_db = volume_db + float(TRIM.get(a, 0.0)) + linear_to_db(maxf(amp, 0.0001))
	if _log == "levels":
		_log_t += dt
		if _log_t >= 0.5:
			_log_t = 0.0
			var parts := []
			for a in _players:
				if float(_x[a]) > 0.0: parts.append("%s %.1f" % [a, (_players[a] as AudioStreamPlayer).volume_db])
			print("station_music: t=%.1f [%s] %s" % [_time, _current, ", ".join(parts)])
