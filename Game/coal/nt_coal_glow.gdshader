shader_type spatial;
render_mode unshaded, shadows_disabled;
// One piece of coal in the furnace: a dark crust with glowing cracks. It is unlit, so players can count the pieces in any light.
#include "res://train_look/shaders/nt_noise.gdshaderinc"
/** How bright the furnace burns. 0 leaves the coal black. */
uniform float level : hint_range(0.0, 1.5) = 1.0;
/** 0 is a normal orange fire. 1 is the blue perfect burn. */
uniform float perfect : hint_range(0.0, 1.0) = 0.0;
varying vec3 v_at;
varying vec3 v_up;

void vertex() {
	v_at = VERTEX;
	v_up = NORMAL;
}

void fragment() {
	vec2 q = (v_at.xz + v_at.y * vec2(0.7, -0.4)) * 6.0 + dot(MODEL_MATRIX[0].xyz, vec3(3.0, 5.0, 7.0));
	float crack = smoothstep(0.075, 0.0, abs(fbm(q) - 0.5));
	// The bottom sits in the fire, and heat creeps through the rest.
	float low = smoothstep(0.10, -0.12, v_at.y);
	float creep = 0.65 + 0.35 * sin(TIME * 1.7 + q.x * 0.8) * sin(TIME * 1.1 + q.y);
	float heat = clamp((crack * 0.9 + low * 0.75) * creep, 0.0, 1.0) * clamp(level * 1.2, 0.0, 1.0);
	vec3 warm = mix(vec3(0.55, 0.05, 0.01), vec3(1.0, 0.62, 0.16), heat);
	vec3 blue = mix(vec3(0.02, 0.10, 0.70), vec3(0.45, 0.88, 1.0), heat);
	vec3 crust = mix(vec3(0.006, 0.005, 0.006), vec3(0.026, 0.022, 0.024), smoothstep(0.1, 0.9, v_up.y));
	ALBEDO = crust + mix(warm, blue, perfect) * smoothstep(0.08, 0.7, heat) * 1.5;
}
