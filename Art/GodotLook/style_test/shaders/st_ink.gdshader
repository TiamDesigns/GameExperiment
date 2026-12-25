shader_type spatial;
// Dark gothic ink and wash: a gray wash with pen hatching. Shade is drawn with lines that get thicker, then cross.
render_mode cull_disabled;
#include "st_base.gdshaderinc"
/** Gap between pen lines, in pixels at 1080p. */
uniform float hatch_px : hint_range(2.0, 20.0) = 6.0;
/** Higher draws thicker, darker hatching. */
uniform float hatch : hint_range(0.0, 1.0) = 0.8;
varying vec2 v_pen;
void vertex() {
	if (role == 0 && hide_rivets && UV2.x > 0.5) { VERTEX = vec3(0.0); }
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_face = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 c = st_color(UV, COLOR);
	vec3 a = abs(v_face);
	vec2 p = a.y > max(a.x, a.z) ? v_world.xz : vec2(a.x > a.z ? v_world.z : v_world.x, v_world.y * 1.15);
	// Pen lines keep about the same gap on screen at any distance, in steps of two so they never crawl.
	float px_per_m = abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y * 0.5 / max(length(VERTEX), 0.1);
	float f = exp2(floor(log2(px_per_m / (hatch_px * VIEWPORT_SIZE.y / 1080.0)) + 0.5));
	vec2 bend = vec2(vn(p * f * 0.10), vn(p * f * 0.10 + 50.0)) * 1.1;
	float one = dot(p, normalize(vec2(1.0, 0.55))) * f + bend.x;
	float two = dot(p, normalize(vec2(0.65, -1.0))) * f + bend.y;
	v_pen = vec2(abs(fract(one) - 0.5), abs(fract(two) - 0.5)) * 2.0;
	ALBEDO = c * (1.0 + (fbm(p * 0.7) - 0.5) * 0.5);
	EMISSION = st_glow(UV);
	ROUGHNESS = role == 1 ? 0.5 : 1.0;
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) {
		float t = role == 3 ? clamp(dot(NORMAL, LIGHT) * 0.6 + 0.45, 0.0, 1.0) : n * ATTENUATION;
		float first = smoothstep(0.85, 0.10, t) * hatch;
		float second = smoothstep(0.42, 0.0, t) * hatch * 0.75;
		float ink = max(1.0 - smoothstep(first - 0.14, first + 0.14, v_pen.x), 1.0 - smoothstep(second - 0.14, second + 0.14, v_pen.y));
		ink *= step(0.02, first);
		DIFFUSE_LIGHT += lc * mix(0.42, 1.0, smoothstep(0.1, 0.8, t)) * (1.0 - ink * 0.92);
	} else { DIFFUSE_LIGHT += lc * ATTENUATION * (n * 0.6 + 0.4); }
}
