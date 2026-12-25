shader_type spatial;
// The spirit light that streams back along the train, as ribbons. Every style uses the same ribbons.
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled, blend_mix;
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform vec4 core : source_color = vec4(0.85, 0.97, 1.0, 1.0);
uniform vec4 edge : source_color = vec4(0.35, 0.65, 1.0, 1.0);
/** 0 is soft smoke. 1 is a flat cut-out shape. */
uniform float hard : hint_range(0.0, 1.0) = 0.0;
/** Dark pen lines along the ribbon, for the ink style. */
uniform float pen : hint_range(0.0, 1.0) = 0.0;
/** 1 shades each facet by itself, for low-poly. */
uniform float facets : hint_range(0.0, 1.0) = 0.0;
uniform float alpha : hint_range(0.0, 1.0) = 0.8;
uniform float energy : hint_range(0.0, 6.0) = 1.0;
void fragment() {
	float across = abs(UV.y - 0.5) * 2.0;
	float n = fbm(vec2(UV.x * 26.0 - TIME * 1.2, UV.y * 3.5 + UV.x * 3.0));
	float body = 1.0 - across + (n - 0.5) * mix(1.1, 0.8, hard);
	float a = mix(smoothstep(0.05, 0.75, body), smoothstep(0.24, 0.27, body), hard);
	float hot = mix(smoothstep(0.35, 1.0, body), smoothstep(0.60, 0.63, body), hard);
	vec3 c = mix(edge.rgb, core.rgb, hot);
	float strand = abs(fract(UV.y * 5.0 + n * 1.6) - 0.5) * 2.0;
	c *= 1.0 - pen * (1.0 - smoothstep(0.08, 0.26, strand)) * 0.85;
	if (facets > 0.5) {
		vec3 f = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
		c = mix(edge.rgb, core.rgb, clamp(abs(f.y) * 0.8 + f.x * 0.5, 0.0, 1.0));
		a = 1.0;
	}
	ALBEDO = c * energy;
	ALPHA = a * alpha * (facets > 0.5 ? 1.0 : smoothstep(0.0, 0.05, UV.x) * smoothstep(1.0, 0.72, UV.x));
}
