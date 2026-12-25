shader_type spatial;
// 16-bit pixel art: three hard light steps. st_screen.gdshader then makes the pixels and the small palette.
render_mode cull_disabled;
#include "st_base.gdshaderinc"
uniform vec4 shadow : source_color = vec4(0.30, 0.32, 0.62, 1.0);
void vertex() {
	if (role == 0 && hide_rivets && UV2.x > 0.5) { VERTEX = vec3(0.0); }
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_face = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 c = st_color(UV, COLOR);
	float gleam = st_shine(st_metal(UV, COLOR).x, (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz, 0.02);
	c = mix(c * mix(1.0, 0.60, st_metal(UV, COLOR).x), c * 1.5 + vec3(0.10, 0.08, 0.04), gleam);
	ALBEDO = c;
	EMISSION = st_glow(UV);
	ROUGHNESS = role == 1 ? 0.5 : (role == 3 ? 0.5 : 1.0);
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) {
		float x = role == 3 ? dot(NORMAL, LIGHT) * 0.5 + 0.5 : n * ATTENUATION;
		float lit = st_step(x, 0.18, 0.02) * 0.45 + st_step(x, 0.50, 0.02) * 0.30 + st_step(x, 0.80, 0.02) * 0.25;
		DIFFUSE_LIGHT += lc * mix(shadow.rgb * 0.55, vec3(1.0), lit);
	} else { DIFFUSE_LIGHT += lc * ATTENUATION * st_step(n * 0.6 + 0.4, 0.5, 0.05); }
}
