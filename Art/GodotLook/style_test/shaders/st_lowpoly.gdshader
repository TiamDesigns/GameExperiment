shader_type spatial;
// Cozy low-poly: one color for each face, no texture, no lines, soft light and warm bounce from the ground.
render_mode cull_disabled;
#include "st_base.gdshaderinc"
uniform vec4 sky_light : source_color = vec4(0.62, 0.72, 0.95, 1.0);
uniform vec4 ground_light : source_color = vec4(0.62, 0.52, 0.38, 1.0);
/** Higher fills shadows with more sky and ground light. */
uniform float fill : hint_range(0.0, 1.0) = 0.42;
void vertex() {
	if (role == 0 && hide_rivets && UV2.x > 0.5) { VERTEX = vec3(0.0); }
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_face = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	// The normal comes from the triangle itself, so every face is one shade.
	if (role != 1) { NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(NORMAL, VIEW) < 0.0) { NORMAL = -NORMAL; } }
	vec3 up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vec3 c = st_color(UV, COLOR);
	ALBEDO = c;
	EMISSION = st_glow(UV) + c * mix(ground_light.rgb, sky_light.rgb, up.y * 0.5 + 0.5) * fill;
	ROUGHNESS = 0.2;
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT) * 0.85 + 0.15, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * ATTENUATION * n;
}
