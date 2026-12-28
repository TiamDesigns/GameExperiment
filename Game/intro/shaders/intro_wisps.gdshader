shader_type spatial;
// Thin black fog that spills over the wall and thins out on its way down. UV.y is 0 at the top.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform vec4 body : source_color = vec4(0.012, 0.013, 0.022, 1.0);
/** Higher lets the fog reach further down. */
uniform float reach : hint_range(0.0, 1.0) = 0.6;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = wp.zy;
	float bend = (vn(vec2(p.x * 0.02, p.y * 0.012 + TIME * 0.03)) - 0.5) * 30.0;
	float thread = fbm(vec2((p.x + bend) * 0.055, p.y * 0.013 + TIME * 0.055));
	float place = vn(vec2(p.x * 0.011 + 4.0, TIME * 0.01));
	float length_here = reach * mix(0.25, 1.0, smoothstep(0.35, 0.8, place));
	float thin = 1.0 - smoothstep(0.0, length_here, UV.y);
	float a = smoothstep(0.62 - thin * 0.34, 0.80 - thin * 0.30, thread) * thin;
	ALBEDO = mix(body.rgb, vec3(0.055, 0.075, 0.12), smoothstep(0.5, 0.1, a) * 0.6);
	ALPHA = a * 0.93 * smoothstep(0.0, 0.03, UV.y);
}
