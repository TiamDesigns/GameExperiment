shader_type spatial;
// Stylized graphic / Arcane: brush strokes break up a hard key light, shadows are deep violet and a colored rim cuts the shape out.
render_mode cull_disabled;
#include "st_base.gdshaderinc"
uniform vec4 shadow : source_color = vec4(0.30, 0.22, 0.58, 1.0);
uniform vec4 rim_color : source_color = vec4(0.62, 0.36, 1.0, 1.0);
/** Blue light from the spirits that fades out up the side of the train. */
uniform vec4 under_color : source_color = vec4(0.10, 0.42, 1.0, 1.0);
/** Higher makes the brush strokes more visible. */
uniform float brush : hint_range(0.0, 2.0) = 1.0;
varying float v_stroke;
void vertex() {
	if (role == 0 && hide_rivets && UV2.x > 0.5) { VERTEX = vec3(0.0); }
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_face = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 c = st_color(UV, COLOR);
	float gleam = st_shine(st_metal(UV, COLOR).x, (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz, 0.05);
	c = mix(c * mix(1.0, 0.50, st_metal(UV, COLOR).x), c * 1.5 + vec3(0.10, 0.08, 0.04), gleam);
	vec2 q = vec2(v_world.z + v_world.x * 0.7, v_world.y + v_world.x * 0.25);
	// Long diagonal strokes, laid the way a painter would block in a plate.
	vec2 d = vec2(q.x * 0.55 + q.y * 0.85, q.y * 0.55 - q.x * 0.85);
	v_stroke = (fbm(d * vec2(0.5, 2.6)) - 0.5) * brush;
	// Quieter on the ground and the deck, where players stand.
	v_stroke *= role == 1 ? 0.3 : mix(1.0, 0.45, abs(v_face.y));
	c *= 1.0 + v_stroke * 0.9;
	c = mix(c, c * vec3(0.86, 0.86, 1.22), clamp(-v_stroke * 2.0, 0.0, 1.0));
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float rim = st_step(edge + v_stroke * 0.25, 0.72, 0.06) * (role == 1 ? 0.0 : 1.0);
	float low = role == 1 ? 0.0 : smoothstep(3.2, 0.2, v_world.y) * clamp(0.65 - v_face.y, 0.0, 1.0) * clamp(abs(v_face.x) + 0.3, 0.0, 1.0);
	EMISSION = st_glow(UV) + rim_color.rgb * rim * 0.16 + under_color.rgb * low * (0.16 + v_stroke * 0.25);
	ALBEDO = c;
	ROUGHNESS = role == 1 ? 0.5 : (role == 3 ? 0.5 : 1.0);
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) {
		float x = (role == 3 ? dot(NORMAL, LIGHT) * 0.5 + 0.5 : n * ATTENUATION) + v_stroke * 0.30;
		float lit = st_step(x, 0.30, 0.03) * 0.55 + st_step(x, 0.66, 0.03) * 0.45;
		DIFFUSE_LIGHT += lc * mix(shadow.rgb * 0.55, vec3(1.0), lit);
	} else { DIFFUSE_LIGHT += lc * ATTENUATION * st_step(n * 0.6 + 0.4 + v_stroke * 0.3, 0.5, 0.05); }
}
