shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Ghostly ribbons and motes that drift out from under the train. build_scenes.gd makes the mesh.
// They start outside the hull and add very little light near it, so the wheels stay dark.
#include "nt_noise.gdshaderinc"
/** Higher makes the wisps brighter. 0 turns them off. */
uniform float strength : hint_range(0.0, 4.0) = 1.0;
/** How hard the wisps are swept back: 0 when the train stands still, 1 at full speed. */
uniform float drag : hint_range(0.0, 1.0) = 0.35;
/** Seconds a wisp takes to appear, drift and dissolve. Higher is slower and calmer. */
uniform float life_seconds = 5.5;
uniform vec4 faint : source_color = vec4(0.05, 0.42, 0.78, 1.0);
uniform vec4 pale : source_color = vec4(0.55, 0.90, 1.0, 1.0);
varying float v_life;
varying vec4 v_id;

vec3 along(vec3 root, vec3 out_dir, float u, vec4 id, float life) {
	float size = mix(0.6, 1.5, id.g);
	float a = TIME * 0.9 + id.r * 40.0;
	vec3 p = root + out_dir * size * (0.15 + 2.1 * pow(max(u, 0.0), 0.75)) * mix(0.55, 1.0, life);
	p.z += size * u * mix(1.4, 6.5, drag) * mix(0.6, 1.0, life);
	p.y += 0.05 + size * u * u * mix(1.7, 0.8, drag) * mix(0.5, 1.2, life);
	// The free end curls, the root stays put.
	p.x += out_dir.x * 0.55 * u * sin(u * 5.0 - a) * size;
	p.z += 0.60 * u * sin(u * 4.0 - a * 0.8 + 1.3) * size;
	p.y += 0.22 * u * (1.0 + sin(u * 6.0 - a * 1.2 + id.g * 9.0)) * size;
	return p;
}

void vertex() {
	v_id = COLOR;
	float turn = TIME / (life_seconds * mix(0.7, 1.3, COLOR.g)) + COLOR.r * 7.0;
	v_life = fract(turn);
	vec3 cam = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	float side = UV.y * 2.0 - 1.0;
	if (COLOR.b > 0.5) {
		vec3 p = VERTEX + NORMAL * v_life * 1.2 + vec3(0.0, 0.1 + v_life * mix(0.6, 2.2, COLOR.g), v_life * mix(0.5, 6.0, drag));
		p.x += 0.25 * sin(TIME * 1.3 + COLOR.r * 30.0);
		vec3 look = normalize(cam - p); vec3 sx = normalize(cross(vec3(0.0, 1.0, 0.0), look)); vec3 sy = cross(look, sx);
		float s = mix(0.05, 0.12, COLOR.g);
		VERTEX = p + (sx * (UV.x * 2.0 - 1.0) + sy * side) * s;
	} else {
		vec3 p = along(VERTEX, NORMAL, UV.x, COLOR, v_life);
		vec3 q = along(VERTEX, NORMAL, UV.x + 0.03, COLOR, v_life);
		vec3 across = normalize(cross(normalize(q - p), normalize(cam - p)));
		float w = mix(0.22, 0.62, COLOR.g) * (0.35 + 0.65 * sin(3.14159 * clamp(UV.x * 0.9 + 0.08, 0.0, 1.0)));
		VERTEX = p + across * side * w;
	}
}

void fragment() {
	float show = sin(3.14159 * v_life);
	float v = UV.y * 2.0 - 1.0;
	if (v_id.b > 0.5) {
		float r = length(vec2(UV.x * 2.0 - 1.0, v));
		ALBEDO = pale.rgb * exp(-r * r * 5.0) * show * 0.8 * strength;
	} else {
		float u = UV.x;
		float ends = smoothstep(0.03, 0.40, u) * pow(max(1.0 - u, 0.0), 1.3);
		float len = mix(3.0, 7.0, v_id.g);
		// Smoke-like body with holes in it.
		float n = fbm(vec2(u * len * 1.1 - TIME * 0.45 + v_id.r * 50.0, v * 1.4 + v_id.r * 20.0));
		float body = exp(-v * v * 3.5) * smoothstep(0.36, 0.72, n);
		// Two hair-thin threads that wander inside it.
		float t1 = 0.45 * sin(u * 7.0 + v_id.r * 30.0 - TIME * 0.7);
		float t2 = 0.55 * sin(u * 5.0 + v_id.g * 40.0 + TIME * 0.5);
		float thread = exp(-(v - t1) * (v - t1) * 121.0) + 0.6 * exp(-(v - t2) * (v - t2) * 196.0);
		thread *= smoothstep(0.30, 0.60, n);
		ALBEDO = (faint.rgb * body * 0.75 + pale.rgb * thread * 0.40) * ends * show * smoothstep(1.0, 0.75, abs(v)) * strength;
	}
}
