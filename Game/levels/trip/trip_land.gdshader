shader_type spatial;
// The land between the towns, painted like the ground of train_look's town. The color of every corner says what kind of ground it is.
render_mode diffuse_burley;
#include "res://train_look/shaders/nt_light.gdshaderinc"
#include "res://train_look/shaders/nt_noise.gdshaderinc"
/** Higher shows more painted strokes. 0 leaves plain, even colors. */
uniform float strokes : hint_range(0.0, 1.0) = 0.55;
/** Bare faces of cliffs and cuttings. */
uniform vec4 cliff : source_color = vec4(0.32, 0.30, 0.33, 1.0);
varying vec3 world;
varying float steep;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	steep = 1.0 - NORMAL.y;
}

void fragment() {
	vec2 p = world.xz;
	vec2 bent = p + 6.0 * vec2(fbm(p * 0.045), fbm(p * 0.045 + 31.0));
	float broad = fbm(bent * vec2(0.045, 0.030));
	float mid = fbm(bent * vec2(0.20, 0.09) + 9.0);
	vec3 c = COLOR.rgb;
	c *= mix(1.0, mix(0.80, 1.22, smoothstep(0.38, 0.64, broad * 0.7 + mid * 0.3)), strokes);
	// Cliffs get level bands, as if the rock was laid down in layers.
	float band = fbm(vec2(world.y * 1.6, (p.x + p.y) * 0.05));
	vec3 rock = mix(cliff.rgb, COLOR.rgb, 0.35) * mix(0.78, 1.2, smoothstep(0.40, 0.60, band));
	c = mix(c, rock, smoothstep(0.12, 0.30, steep + (mid - 0.5) * 0.1));
	ALBEDO = c;
	ROUGHNESS = 0.5;
	SPECULAR = 0.0;
}

void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += lc * smoothstep(0.25, 0.75, ATTENUATION) * n; }
	else { DIFFUSE_LIGHT += lc * ATTENUATION * smoothstep(0.0, 0.3, n); }
}
