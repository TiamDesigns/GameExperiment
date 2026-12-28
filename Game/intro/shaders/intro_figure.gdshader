shader_type spatial;
// The painted look of the heroes in the intro: brush strokes, stepped light and an edge light in the color of the class.
// Stand-ins keep their colors in COLOR, with glow in UV2.x and how much a part sways in UV2.y. Finished models use a picture.
render_mode cull_disabled, diffuse_burley;
#include "res://train_look/shaders/nt_light.gdshaderinc"
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform bool has_picture = false;
uniform vec4 accent : source_color = vec4(1.0);
/** 1 is the hero that is looked at. */
uniform float highlight : hint_range(0.0, 1.0) = 0.0;
/** Lower leaves the hero in the dark. */
uniform float lit : hint_range(0.0, 2.0) = 1.0;
varying vec3 at;
void vertex() {
	at = VERTEX;
	if (!has_picture) {
		VERTEX.x += UV2.y * sin(TIME * 1.7 + VERTEX.y * 2.4 + VERTEX.x) * 0.10;
		VERTEX.z += UV2.y * sin(TIME * 1.3 + VERTEX.y * 3.1) * 0.05;
	}
}
void fragment() {
	vec3 c = texture(albedo_tex, UV).rgb;
	if (!has_picture) {
		// Long strokes down the cloth, then broad patches of light and shadow paint.
		float around = atan(at.x, at.z);
		float stroke = fbm(vec2(around * 5.0 + at.x * 4.0, at.y * 2.2) + COLOR.r * 23.0);
		float patch = fbm(vec2(at.x * 3.0 + at.z * 2.0, at.y * 1.6) + COLOR.g * 41.0);
		float t = stroke * 0.6 + patch * 0.4;
		c = COLOR.rgb * (0.80 + 0.36 * smoothstep(0.42, 0.50, t) + 0.28 * smoothstep(0.58, 0.64, t));
		c = mix(c, c * vec3(0.62, 0.66, 0.86), smoothstep(0.42, 0.34, t) * 0.7);
		c *= mix(0.62, 1.0, smoothstep(0.0, 0.9, at.y));
		EMISSION = COLOR.rgb * UV2.x * (0.92 + 0.08 * sin(TIME * 6.0 + at.x * 5.0));
	}
	ALBEDO = c * lit;
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	EMISSION += accent.rgb * highlight * nt_band(edge, 0.60, 0.74, 1.0) * 0.55;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += lc * nt_steps(n * ATTENUATION, 0.0); }
	else { DIFFUSE_LIGHT += lc * ATTENUATION * nt_steps(n * 0.85 + 0.15, 0.0); }
}
