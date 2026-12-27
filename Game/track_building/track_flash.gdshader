shader_type spatial;
// The flash and sparks where a spike is hit, and the dust under a sleeper that lands. NTTrackBuildingParts makes the squares.
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, depth_draw_never;
#include "res://track_building/track_build_times.gdshaderinc"

varying flat float v_kind;
varying float v_age;

void vertex() {
	float p = nt_get_progress(INSTANCE_CUSTOM).x;
	float row = INSTANCE_CUSTOM.x + INSTANCE_CUSTOM.y * 1024.0;
	v_kind = CUSTOM0.x;
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 right = INV_VIEW_MATRIX[0].xyz;
	vec3 up = INV_VIEW_MATRIX[1].xyz;
	if (v_kind < 4.5) {
		// Squares that face the camera.
		float hit = NT_FIRST_HIT + CUSTOM0.y * NT_BETWEEN_HITS + NT_HIT * 0.8;
		v_age = nt_between(hit, min(hit + 0.055, 1.0), p);
		if (v_kind < 0.5) {
			at += (right * UV.x + up * UV.y) * mix(0.30, 0.62, sqrt(v_age));
		} else {
			// Each spark flies its own way and falls down again.
			float turn = nt_random(vec2(row + CUSTOM0.y * 3.1, v_kind)) * 6.2832;
			vec3 way = vec3(cos(turn), 1.6 + nt_random(vec2(v_kind, row)) * 1.2, sin(turn));
			vec3 now = way * v_age * 0.62 - vec3(0.0, 1.5 * v_age * v_age, 0.0);
			vec3 along = way * 0.62 - vec3(0.0, 3.0 * v_age, 0.0);
			vec3 side = normalize(cross(along, INV_VIEW_MATRIX[2].xyz) + vec3(0.0001));
			at += now + normalize(along) * UV.y * 0.11 + side * UV.x * 0.022;
		}
	} else {
		v_age = nt_between(NT_SLEEPER_LANDS, 0.56, p);
		// The puff lies almost flat and spreads out.
		float size = mix(0.35, 1.0, sqrt(v_age));
		at += vec3(right.x, 0.0, right.z) * UV.x * size + (up * 0.6 + vec3(0.0, 0.1, 0.0)) * UV.y * size * 0.7 + vec3(0.0, 0.15 + 0.35 * v_age, 0.0);
	}
	if (v_age <= 0.0 || v_age >= 1.0) {
		at = vec3(0.0);
	}
	VERTEX = (inverse(MODEL_MATRIX) * vec4(at, 1.0)).xyz;
}

void fragment() {
	float far = length(UV);
	float left = 1.0 - v_age;
	if (v_kind < 0.5) {
		// A star with four long points, in hard steps like the painted light.
		float star = 0.09 / (abs(UV.x * UV.y) * 9.0 + 0.09) * (1.0 - far);
		float body = max(star, 1.0 - far * 3.2);
		float shape = step(0.45 * v_age + 0.16, body);
		ALBEDO = mix(nt_light_color, vec3(1.0, 0.96, 0.85), step(0.42, body)) * (1.0 + nt_light_strength * 0.6);
		ALPHA = shape * smoothstep(0.0, 0.35, left);
	} else if (v_kind < 4.5) {
		ALBEDO = nt_light_color * (1.0 + nt_light_strength * 0.6);
		ALPHA = step(abs(UV.x), 1.0 - abs(UV.y)) * step(0.05, left);
	} else {
		float puff = 1.0 - smoothstep(0.35, 1.0, far + 0.16 * sin(atan(UV.y, UV.x) * 5.0));
		ALBEDO = vec3(0.72, 0.62, 0.50);
		ALPHA = puff * left * 0.30;
	}
}
