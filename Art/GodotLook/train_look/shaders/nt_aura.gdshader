shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The spirit light on the ground around the train: thin drifting threads in a faint mist. It only adds light, so it never darkens the ground.
// nt_wisp.gdshader adds the ribbons that rise from it.
#include "nt_noise.gdshaderinc"
/** Kept so old scenes still load. The threads are now drawn by the shader. */
uniform sampler2D aura_texture : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color = vec4(0.08, 0.50, 0.90, 1.0);
uniform vec4 pale : source_color = vec4(0.55, 0.90, 1.0, 1.0);
/** Higher makes the glow brighter. 0 turns it off. */
uniform float strength : hint_range(0.0, 4.0) = 1.0;
/** Metres per second. Higher makes the threads drift back faster. */
uniform float stream_speed = 0.5;
/** Higher lets the threads reach further from the hull. 1 is about 3 m. */
uniform float spill : hint_range(0.2, 3.0) = 1.0;
varying vec3 v_at;
varying vec3 v_local;
void vertex() { v_local = VERTEX; v_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

float threads(vec2 q, float seed) {
	// The middle line of a bent noise field is a long, thin, wandering curve.
	q += 1.3 * (vec2(fbm(q * 0.6 + seed), fbm(q * 0.6 + seed + 23.0)) - 0.5);
	float f = abs(fbm(q + seed * 3.0) - 0.5);
	return smoothstep(0.022, 0.0, f) + 0.22 * smoothstep(0.10, 0.0, f);
}

void fragment() {
	// Hide everything under the hull, so the wheels stay dark and light only spills out past the edge.
	float hull = v_local.z < -8.0 ? mix(5.9, 0.2, clamp((-8.0 - v_local.z) / 8.2, 0.0, 1.0)) : 5.9;
	float out_m = abs(v_local.x) - hull;
	float outside = smoothstep(-0.5, 0.5, out_m);
	float reach = exp(-max(out_m, 0.0) / (1.25 * spill)) * smoothstep(4.3, 2.6, out_m);
	float side = sign(v_local.x) * 40.0;
	// Threads lean away from the hull as they trail back.
	vec2 q = vec2(v_at.z * 0.26 - TIME * stream_speed * 0.26, out_m * 0.75 - v_at.z * 0.05 + side);
	float patches = smoothstep(0.38, 0.66, fbm(vec2(v_at.z * 0.16 - TIME * 0.10, out_m * 0.35 + side)));
	float t = threads(q, 2.0) + 0.6 * threads(q * 1.7 + vec2(-TIME * 0.06, 0.0), 9.0);
	float mist = smoothstep(0.30, 0.75, fbm(vec2(v_at.z * 0.40 - TIME * 0.35, out_m * 0.9 + side)));
	vec3 c = tint.rgb * mist * 0.28 * reach;
	c += mix(tint.rgb, pale.rgb, 0.55) * t * patches * reach * 0.46;
	// Fade at the front and back ends of the whole sheet.
	ALBEDO = c * outside * smoothstep(-19.7, -17.5, v_local.z) * strength;
}
