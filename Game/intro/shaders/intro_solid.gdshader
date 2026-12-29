shader_type spatial;
// Painted iron, brass and timber for the hangar and the wall's fittings, with snow lying on whatever faces up.
// COLOR.r gives each piece its own shade and COLOR.g darkens it. UV is in metres along the piece.
render_mode cull_disabled, diffuse_burley;
#include "res://train_look/shaders/nt_light.gdshaderinc"
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform vec4 dark : source_color = vec4(0.07, 0.08, 0.10, 1.0);
uniform vec4 mid : source_color = vec4(0.15, 0.17, 0.21, 1.0);
uniform vec4 pale : source_color = vec4(0.26, 0.29, 0.34, 1.0);
uniform vec4 snow_color : source_color = vec4(0.40, 0.46, 0.56, 1.0);
/** Stroke length and width in strokes per metre. */
uniform vec2 stroke = vec2(0.35, 2.2);
/** Higher leaves snow on steeper surfaces. 0 is bare. */
uniform float snow : hint_range(0.0, 1.0) = 0.0;
/** Metres between rivets along both edges of a piece. 0 has none. */
uniform float rivet_gap = 0.0;
/** Width in metres of a piece with rivets. */
uniform float rivet_width = 1.0;
varying vec3 wp;
varying vec3 wn;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	float t = fbm(UV * stroke + COLOR.r * 91.0) * 0.6 + fbm(UV * stroke * 0.3 + COLOR.r * 37.0) * 0.4 + (COLOR.r - 0.5) * 0.25;
	vec3 c = mix(dark.rgb, mid.rgb, smoothstep(0.32, 0.46, t));
	c = mix(c, pale.rgb, smoothstep(0.56, 0.70, t));
	if (rivet_gap > 0.0) {
		vec2 q = vec2(fract(UV.x / rivet_gap) - 0.5, (0.5 - abs(UV.y / rivet_width - 0.5)) * rivet_width / rivet_gap - 0.45);
		float d = length(q);
		c = mix(c, dark.rgb * 0.5, smoothstep(0.27, 0.23, d));
		c = mix(c, pale.rgb * 1.25, smoothstep(0.19, 0.15, length(q - vec2(0.0, -0.04))));
	}
	c *= COLOR.g;
	float lies = wn.y + (fbm(wp.xz * 0.35 + wp.y * 0.2) - 0.5) * 0.9 * (1.0 - smoothstep(0.93, 1.0, wn.y) * 0.5);
	c = mix(c, snow_color.rgb, smoothstep(1.0 - snow, 1.04 - snow, lies) * step(0.001, snow) * (FRONT_FACING ? 1.0 : 0.0));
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
