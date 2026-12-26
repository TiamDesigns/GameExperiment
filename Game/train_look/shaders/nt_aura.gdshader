shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The spirit aura under the train. It only adds light, so it never darkens the ground.
#include "nt_noise.gdshaderinc"
uniform sampler2D aura_texture : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color = vec4(0.20, 0.62, 1.0, 1.0);
/** Higher makes the glow brighter. 0 turns it off. */
uniform float strength : hint_range(0.0, 4.0) = 1.0;
/** Texture lengths per second. One length is 16.8 m. Higher streams back faster. */
uniform float stream_speed = 0.06;
varying vec3 v_at;
varying vec3 v_local;
/** Higher leaves a wider band of light outside the hull. 1 is the picture's amount. */
uniform float spill : hint_range(0.2, 3.0) = 1.0;
void vertex() { v_local = VERTEX; v_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 a = texture(aura_texture, UV + vec2(TIME * stream_speed, 0.0));
	a.a *= smoothstep(0.02, 0.08, a.a);
	float l = max(max(a.r, max(a.g, a.b)) * a.a - 0.02, 0.0);
	// Hide everything under the hull, so the wheels stay dark and light only spills out past the edge.
	float hull = v_local.z < -8.0 ? mix(5.9, 0.2, clamp((-8.0 - v_local.z) / 8.2, 0.0, 1.0)) : 5.9;
	float out_m = abs(v_local.x) - hull;
	l *= smoothstep(-0.9, 0.0, out_m);
	float wide = smoothstep(1.9 * spill, 0.2, out_m);
	// Drifting gaps break the wide glow into wisps. Thin threads are left whole.
	float wisp = fbm(vec2(v_at.z * 0.55 - TIME * 0.9, v_at.x * 1.5 + v_at.z * 0.2));
	float broad = smoothstep(0.30, 0.75, l);
	l *= mix(1.0, wide, broad);
	l *= mix(1.0, mix(0.30, 1.15, smoothstep(0.34, 0.62, wisp)), broad);
	// Deep blue at the edges, cyan inside, nearly white only in the hottest threads.
	vec3 c = tint.rgb * l * 1.5;
	c += vec3(0.05, 0.42, 0.55) * smoothstep(0.35, 0.85, l);
	c += vec3(0.35, 0.40, 0.30) * smoothstep(0.85, 1.12, l);
	// A soft haze close to the hull ties the threads together.
	c += tint.rgb * 0.30 * smoothstep(1.7 * spill, 0.0, out_m) * smoothstep(-0.6, 0.1, out_m) * (0.5 + wisp) * smoothstep(0.0, 0.05, a.a);
	ALBEDO = c * strength;
}
