shader_type spatial;
// Art deco poster: flat shapes, three hard tones and a sprayed grain where one tone meets the next.
render_mode cull_disabled;
#include "st_base.gdshaderinc"
uniform vec4 shadow : source_color = vec4(0.20, 0.34, 0.44, 1.0);
/** Speed stripes on the ground beside the track. 0 turns them off. */
uniform float stripes : hint_range(0.0, 1.0) = 1.0;
uniform vec4 stripe_color : source_color = vec4(0.72, 0.60, 0.36, 1.0);
varying float v_spray;
void vertex() {
	if (role == 0 && hide_rivets && UV2.x > 0.5) { VERTEX = vec3(0.0); }
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_face = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 c = st_color(UV, COLOR);
	float gleam = st_shine(st_metal(UV, COLOR).x, (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz, 0.01);
	c = mix(c * mix(1.0, 0.66, st_metal(UV, COLOR).x), c * 1.5 + vec3(0.10, 0.08, 0.04), gleam);
	v_spray = (nh(floor(FRAGCOORD.xy * 1080.0 / VIEWPORT_SIZE.y)) - 0.5);
	if (role == 1) {
		float x = abs(v_world.x);
		float band = step(12.5, x) * step(x, 15.5) + step(19.0, x) * step(x, 26.0);
		c = mix(c, ground_mark.rgb, band * stripes);
		float line = step(abs(x - 12.2), 0.09) + step(abs(x - 16.2), 0.09) + step(abs(x - 18.4), 0.06);
		c = mix(c, stripe_color.rgb, clamp(line, 0.0, 1.0) * stripes);
	}
	ALBEDO = c;
	EMISSION = st_glow(UV);
	ROUGHNESS = role == 1 ? 0.5 : (role == 3 ? 0.5 : 1.0);
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) {
		float x = (role == 3 ? dot(NORMAL, LIGHT) * 0.5 + 0.5 : n * ATTENUATION) + v_spray * 0.10;
		float lit = role == 3 ? st_step(x, 0.45, 0.01) * 0.5 + st_step(x, 0.74, 0.01) * 0.5 : st_step(x, 0.22, 0.01) * 0.55 + st_step(x, 0.66, 0.01) * 0.45;
		DIFFUSE_LIGHT += lc * mix(shadow.rgb, vec3(1.0), lit);
	} else { DIFFUSE_LIGHT += lc * ATTENUATION * st_step(n * 0.6 + 0.4, 0.5, 0.02); }
}
