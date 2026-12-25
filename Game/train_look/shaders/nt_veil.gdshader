shader_type spatial;
// Soft magic light inside a gateway: bright at the edges and the ground, clear in the middle.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
#include "nt_noise.gdshaderinc"
uniform vec4 glow_color : source_color = vec4(0.16, 0.75, 1.0, 1.0);
uniform float energy : hint_range(0.0, 4.0) = 0.55;
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float n = fbm(vec2(lp.x * 1.3 + lp.z, lp.y * 0.6 - TIME * 0.35));
	float low = exp(-max(lp.y, 0.0) * 0.55);
	ALBEDO = glow_color.rgb * energy * (0.10 + 0.9 * low) * (0.5 + n);
}
