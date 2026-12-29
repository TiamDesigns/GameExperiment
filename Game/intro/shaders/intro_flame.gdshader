shader_type spatial;
// A painted flame in three flat colours that always faces the camera and stands upright. UV.y is 0 at the tip.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://train_look/shaders/nt_noise.gdshaderinc"
/** Higher is brighter and spreads a wider halo. */
uniform float energy : hint_range(0.0, 8.0) = 2.2;
/** Higher makes the flame move faster. Big fires look slow. */
uniform float speed = 1.0;
varying float seed;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	seed = fract(at.x * 0.173 + at.z * 0.391) * 20.0;
	vec3 to_camera = CAMERA_POSITION_WORLD - at;
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), to_camera));
	vec3 w = at + side * VERTEX.x * length(MODEL_MATRIX[0].xyz) + vec3(0.0, VERTEX.y * length(MODEL_MATRIX[1].xyz), 0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() {
	float up = 1.0 - UV.y;
	float t = TIME * speed + seed;
	float x = (UV.x - 0.5) * 2.0;
	x += (vn(vec2(up * 2.6 - t * 1.7, seed)) - 0.5) * 0.9 * up;
	float tongues = fbm(vec2(UV.x * 3.4 + seed, up * 2.0 - t * 1.5));
	float shape = 0.62 * sqrt(clamp(up * 5.0, 0.0, 1.0)) * pow(clamp(1.0 - up, 0.0, 1.0), 0.75);
	float d = shape - abs(x) * 0.72 + (tongues - 0.5) * 0.55 * smoothstep(0.05, 0.5, up);
	vec3 c = vec3(0.85, 0.16, 0.03);
	c = mix(c, vec3(1.0, 0.45, 0.08), smoothstep(0.13, 0.17, d));
	c = mix(c, vec3(1.0, 0.84, 0.42), smoothstep(0.29, 0.33, d - up * 0.12));
	ALBEDO = c * energy;
	ALPHA = smoothstep(0.03, 0.07, d) * smoothstep(0.0, 0.04, up);
}
