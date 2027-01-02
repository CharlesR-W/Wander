shader_type spatial;
// Pen arm: pivots at its own origin, nib at `reach` along -Z or wherever the mesh is longest; swings x by the trace.
#include "trace.gdshaderinc"
uniform float speed = .004; uniform float start = 40.0; uniform float ch = 0.0; uniform float swing = .042; uniform float reach = .16;
void vertex() { VERTEX.x += trace(start+TIME*speed, ch)*swing*length(VERTEX.yz)/reach; }
void fragment() { ALBEDO = vec3(.45,.44,.42); METALLIC = .8; ROUGHNESS = .35; }
