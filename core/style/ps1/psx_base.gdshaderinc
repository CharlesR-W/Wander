// PS1-style lit surface body (included by psx_lit*.gdshader) for Wander's opt-in PS1 look (core/style/ps1/).
// Adapted from MenacingMecha/godot-psx-style-demo v2 (MIT, see LICENSE-godot-psx-style-demo.txt;
// https://github.com/MenacingMecha/godot-psx-style-demo, commit 91bd249), shaders/psx_base.gdshaderinc.
// Changes: per-material uniforms instead of the global `precision_multiplier`; affine mapping done with
// the UV*w / w varying trick (keeps proper near-plane clipping, which the original's POSITION /= w lost);
// an affine strength; per-vertex box-projected world UVs for Wander's triplanar library materials;
// alpha scissor folded in as a uniform. Lighting is per vertex, no shadows received, no specular.

uniform vec4 modulate_color : source_color = vec4(1.0);
// nearest texels, but with mipmaps: unmipped minification shimmers badly in motion at 270 lines.
uniform sampler2D albedoTex : source_color, filter_nearest_mipmap, repeat_enable;
uniform bool has_texture = true;
uniform vec2 uv_scale = vec2(1.0);
uniform vec2 uv_offset = vec2(0.0);
// Box-projected world UVs per vertex (for materials that were world-triplanar): metres -> uv.
uniform bool world_uv = false;
uniform bool local_projection = false;   // triplanar in object space (moving doors), not world
uniform vec2 world_uv_scale = vec2(0.5);
// Vertex snap grid in NDC half-units (screen pixels / 2 at the PS1 resolution). 0 = off.
uniform vec2 snap_res = vec2(160.0, 90.0);
// Metres to pull vertices toward the camera (flat overlays: pictures, signs; see ps1_style.gd).
uniform float pull = 0.0;
uniform float affine_strength : hint_range(0.0, 1.0) = 1.0;
uniform float alpha_scissor : hint_range(0.0, 1.0) = 0.0;   // 0 = opaque

varying vec3 affine_uv;   // (uv * w, w): interpolated perspective-correctly, ratio = affine screen-space uv
varying vec2 persp_uv;

void vertex() {
	vec2 uv = UV * uv_scale + uv_offset;
	if (world_uv) {
		vec3 wp = local_projection ? VERTEX : (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 wn = abs(normalize(local_projection ? NORMAL : MODEL_NORMAL_MATRIX * NORMAL));
		vec2 p = wn.x > wn.y && wn.x > wn.z ? vec2(-wp.z, -wp.y) : (wn.y > wn.z ? wp.xz : vec2(wp.x, -wp.y));
		uv = p * world_uv_scale + uv_offset;
	}
	vec4 vp = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	if (pull > 0.0) vp.xyz -= normalize(vp.xyz) * pull;
	vec4 clip = PROJECTION_MATRIX * vp;
	if (snap_res.x > 0.0 && clip.w > 0.0) {
		vec2 ndc = clip.xy / clip.w;
		ndc = floor(ndc * snap_res + 0.5) / snap_res;
		clip.xy = ndc * clip.w;
	}
	POSITION = clip;
	persp_uv = uv;
	affine_uv = vec3(uv * clip.w, clip.w);
}

void fragment() {
	vec2 uv = mix(persp_uv, affine_uv.xy / affine_uv.z, affine_strength);
	vec4 c = COLOR * modulate_color;
	if (has_texture) c *= texture(albedoTex, uv);
	ALBEDO = c.rgb;
	if (alpha_scissor > 0.0) {
		ALPHA = c.a;
		ALPHA_SCISSOR_THRESHOLD = alpha_scissor;
	}
}
