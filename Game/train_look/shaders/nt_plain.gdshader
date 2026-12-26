shader_type spatial;
// Painted wood, stone or steel for simple shapes without a texture. Strokes run along the longest side of each piece.
// COLOR.r gives each plank or block its own shade. UV is in metres along the piece.
render_mode diffuse_burley;
#include "nt_light.gdshaderinc"
#include "nt_noise.gdshaderinc"
uniform vec4 dark : source_color = vec4(0.14, 0.09, 0.07, 1.0);
uniform vec4 mid : source_color = vec4(0.29, 0.19, 0.14, 1.0);
uniform vec4 pale : source_color = vec4(0.42, 0.29, 0.21, 1.0);
/** Stroke length and width in strokes per metre. */
uniform vec2 stroke = vec2(0.8, 14.0);
void fragment() {
	float n = fbm(UV * stroke + COLOR.r * 91.0);
	float m = fbm(UV * stroke * 0.3 + COLOR.r * 37.0);
	float t = n * 0.6 + m * 0.4 + (COLOR.r - 0.5) * 0.28;
	vec3 c = mix(dark.rgb, mid.rgb, smoothstep(0.30, 0.44, t));
	c = mix(c, pale.rgb, smoothstep(0.54, 0.68, t));
	ALBEDO = c * COLOR.g;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += lc * nt_steps(n * ATTENUATION, 0.0); }
	else { DIFFUSE_LIGHT += lc * ATTENUATION * nt_steps(n * 0.8 + 0.2, 0.0); }
}
