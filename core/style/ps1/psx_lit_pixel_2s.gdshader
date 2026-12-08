// PS1 surface, two-sided (foliage, cloth), per-pixel lambert, receives shadows (pools of light on big quads; cheap at a 270-line internal resolution). See psx_base.gdshaderinc.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled, depth_draw_opaque;
#include "res://core/style/ps1/psx_base.gdshaderinc"
