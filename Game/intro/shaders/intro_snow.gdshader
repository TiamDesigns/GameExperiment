shader_type spatial;
// Wind-blown snow on the ground, dirty and trodden along the railway.
render_mode diffuse_burley;
#include "res://train_look/shaders/nt_light.gdshaderinc"
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform vec4 base : source_color = vec4(0.36, 0.42, 0.52, 1.0);
uniform vec4 light_stroke : source_color = vec4(0.52, 0.59, 0.69, 1.0);
uniform vec4 dark_stroke : source_color = vec4(0.22, 0.27, 0.37, 1.0);
uniform vec4 trodden : source_color = vec4(0.19, 0.19, 0.23, 1.0);
/** Metres to each side of the line where the snow is trodden away. */
uniform float path_width = 9.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = wp.xz;
	vec2 w = p + 7.0 * vec2(fbm(p * 0.05), fbm(p * 0.05 + 31.0));
	float broad = fbm(w * vec2(0.030, 0.055));
	float mid = fbm(w * vec2(0.10, 0.34) + 9.0);
	vec3 c = mix(base.rgb, light_stroke.rgb, smoothstep(0.48, 0.60, broad * 0.6 + mid * 0.4));
	c = mix(c, dark_stroke.rgb, smoothstep(0.47, 0.38, broad * 0.55 + mid * 0.45) * 0.8);
	float worn = smoothstep(path_width + 1.5, path_width - 2.0, abs(p.y) + (fbm(p * vec2(0.22, 0.5)) - 0.5) * 8.0);
	float patches = smoothstep(0.40, 0.56, fbm(p * vec2(0.5, 0.9) + 60.0));
	c = mix(c, trodden.rgb, worn * mix(0.45, 0.92, patches));
	ALBEDO = c;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += lc * nt_steps(n * ATTENUATION, 0.0); }
	else { DIFFUSE_LIGHT += lc * ATTENUATION * nt_steps(n * 0.8 + 0.2, 0.0); }
}
