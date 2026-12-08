// PS1 surface, per-vertex lighting (the authentic look; coarse on big quads). See psx_base.gdshaderinc.
shader_type spatial;
render_mode vertex_lighting, diffuse_lambert, specular_disabled, shadows_disabled, cull_back, depth_draw_opaque;
#include "res://core/style/ps1/psx_base.gdshaderinc"
