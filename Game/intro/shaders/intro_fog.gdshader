shader_type spatial;
// The black fog behind the wall: towering banks that boil slowly upward. Black in the middle, with cold light on their edges.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform vec4 body : source_color = vec4(0.012, 0.013, 0.022, 1.0);
uniform vec4 edge : source_color = vec4(0.10, 0.14, 0.22, 1.0);
/** Height in metres of the top of the bank. */
uniform float top = 400.0;
/** Metres the towers rise and sink around that height. */
uniform float towers = 110.0;
uniform float seed = 0.0;
/** Higher boils faster. */
uniform float speed = 1.0;
/** Orange light from the beacons at the foot of the bank. */
uniform float ember = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
// Rounded lumps, like smoke that piles up.
float lumps(vec2 p) {
	float s = 0.0; float a = 0.55;
	for (int i = 0; i < 4; i++) {
		s += a * (1.0 - abs(vn(p) * 2.0 - 1.0));
		p = p * 2.1 + vec2(3.7, 1.9); a *= 0.48;
	}
	return s;
}
float density(vec2 p) {
	float t = TIME * speed;
	vec2 q = p / 95.0 + seed;
	q += 0.35 * vec2(vn(q * 1.3 + t * 0.03), vn(q * 1.3 + 8.0 - t * 0.035));
	float puff = lumps(q + vec2(t * 0.006, -t * 0.022));
	float line = top + (vn(vec2(p.x / 210.0 + seed * 3.0, t * 0.012)) - 0.5) * 2.0 * towers;
	return (line - p.y) / 85.0 + (puff - 0.58) * 1.5;
}
void fragment() {
	vec2 p = wp.zy;
	float d = density(p);
	// The side towards the moon is a little less dense, which gives every lump a lit edge.
	float shade = d - density(p + vec2(9.0, 13.0));
	float rim = smoothstep(0.06, 0.34, shade) * 0.9 + smoothstep(0.30, 0.0, d) * 0.35;
	vec3 c = mix(body.rgb, edge.rgb, clamp(rim, 0.0, 1.0));
	c += vec3(1.0, 0.38, 0.12) * ember * exp(-max(p.y - 225.0, 0.0) / 26.0) * (0.35 + max(shade, 0.0));
	ALBEDO = c;
	ALPHA = smoothstep(0.0, 0.34, d) * smoothstep(1250.0, 900.0, abs(p.x));
}
