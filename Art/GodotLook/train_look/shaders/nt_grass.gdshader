shader_type spatial;
// Grass tufts. Lit from above as one patch, so blades do not flicker. Tufts on bare ground shrink to nothing.
render_mode cull_disabled, diffuse_burley;
#include "nt_town_paths.gdshaderinc"
uniform vec4 low : source_color = vec4(0.17, 0.18, 0.09, 1.0);
uniform vec4 high : source_color = vec4(0.50, 0.50, 0.25, 1.0);
/** On when the tufts were already kept off bare ground, which is much quicker to draw. */
uniform bool placed = false;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	if (!placed) { VERTEX *= smoothstep(0.8, 1.6, nt_grass_distance(at.xz, 0.0, 9.0)); }
	VERTEX.xz += UV.y * 0.05 * sin(TIME * 1.6 + at.x);
}
void fragment() {
	ALBEDO = mix(low.rgb, high.rgb, UV.y * (0.35 + 0.65 * COLOR.r));
	ROUGHNESS = 0.2;
	SPECULAR = 0.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
