class_name FootstepLibrary
## Maps a surface kind ("concrete", "wood", "carpet", "metal", "grass", "gravel", "tile")
## to an AudioStreamRandomizer built from files in res://core/audio/footsteps/<kind>/.
## Missing kinds fall back to "default"; no files at all -> silence.

static var _cache := {}

static func get_stream(kind: String) -> AudioStream:
	if _cache.has(kind):
		return _cache[kind]
	var s := _load(kind)
	if s == null and kind != "default":
		s = _load("default")
	_cache[kind] = s
	return s

static func _load(kind: String) -> AudioStream:
	var dir := "res://core/audio/footsteps/%s" % kind
	if not DirAccess.dir_exists_absolute(dir):
		return null
	var r := AudioStreamRandomizer.new()
	r.random_pitch = 1.08
	r.random_volume_offset_db = 2.0
	for f in DirAccess.get_files_at(dir):
		f = f.trim_suffix(".import").trim_suffix(".remap")
		if f.get_extension() in ["ogg", "wav", "mp3"]:
			var st = load(dir + "/" + f)
			if st and r.streams_count < 64:
				r.add_stream(-1, st)
	return r if r.streams_count > 0 else null
