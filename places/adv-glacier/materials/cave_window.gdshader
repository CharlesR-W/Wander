// Glacier ice you can see into (GlacierCave `windows`): the same ice as glacier_ice.gdshader, but what is set in
// the ice behind it (a ship, a lamp) shows through, tinted and fogged by the metres of ice between (red first,
// so a few metres in warm light read amber-green and ten metres read as plain blue ice). Vertex COLOR.a =
// window weight (GlacierCave feathers it to 0 at the window's edges, where the face turns opaque), so the
// window has no outline. Reads the screen and depth textures (one screen copy per frame while in view).
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled;
#define WINDOW
#include "res://places/adv-glacier/materials/cave_ice.gdshaderinc"
