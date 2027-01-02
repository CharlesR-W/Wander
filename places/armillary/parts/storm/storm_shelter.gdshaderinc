// Volumes that keep the rain out (Indoors boxes and StormShelter nodes), packed by storm.gd:
// xyz part = world to local metres; the spare w of each column = kind, then half-sizes.
uniform mat4 shelters[24];
uniform int shelter_count = 0;
bool sheltered(vec3 p) {
	for (int i = 0; i < shelter_count; i++) {
		mat4 m = shelters[i];
		vec3 l = (m * vec4(p, 1.0)).xyz; vec3 s = vec3(m[1].w, m[2].w, m[3].w);
		int k = int(m[0].w + 0.5);
		if (k == 0) { if (all(lessThan(abs(l), s))) return true; }              // box: half sizes
		else if (k == 1) { if (length(l.xz) < s.x && abs(l.y) < s.y) return true; } // drum: radius, half height
		else if (k == 2) { if (length(l) < s.x) return true; }                  // globe: radius
		else if (abs(length(l.xz) - s.x) < s.z && abs(l.y) < s.y) return true;  // ring: radius, half height, half width
	}
	return false;
}
