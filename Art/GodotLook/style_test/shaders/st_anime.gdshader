shader_type spatial;
// Anime / Ghibli painterly: clean local color, one soft-edged shadow, cool shadows and a light sky rim.
render_mode cull_disabled;
#include "st_base.gdshaderinc"
uniform vec4 shadow : source_color = vec4(0.42, 0.50, 0.78, 1.0);
varying float v_wash;
void vertex() {
	if (role == 0 && hide_rivets && UV2.x > 0.5) { VERTEX = vec3(0.0); }
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_face = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 c = st_color(UV, COLOR);
	float gleam = st_shine(st_metal(UV, COLOR).x, (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz, 0.10);
	c = mix(c * mix(1.0, 0.62, st_metal(UV, COLOR).x), c * 1.5 + vec3(0.10, 0.08, 0.04), gleam);
	vec2 q = vec2(v_world.z + v_world.x * 0.6, v_world.y + v_world.x * 0.35);
	// Broad watercolor pools, much larger than any scratch.
	v_wash = (fbm(q * vec2(0.35, 0.8)) - 0.5) * 0.35;
	c *= 1.0 + v_wash * 0.55;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0) * clamp(v_face.y * 0.5 + 0.5, 0.0, 1.0);
	EMISSION = st_glow(UV) + vec3(0.30, 0.42, 0.55) * rim * (role == 1 ? 0.0 : 0.16);
	ALBEDO = c;
	ROUGHNESS = role == 1 ? 0.5 : (role == 3 ? 0.5 : 1.0);
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) {
		float x = (role == 3 ? dot(NORMAL, LIGHT) * 0.5 + 0.5 : n * ATTENUATION) + v_wash * 0.35;
		float lit = role == 3 ? st_step(x, 0.60, 0.07) * 0.65 + st_step(x, 0.86, 0.06) * 0.35 : st_step(x, 0.24, 0.08) * 0.75 + st_step(x, 0.72, 0.08) * 0.25;
		DIFFUSE_LIGHT += lc * mix(shadow.rgb * 0.62, vec3(1.0), lit);
	} else { DIFFUSE_LIGHT += lc * ATTENUATION * (n * 0.6 + 0.4); }
}
