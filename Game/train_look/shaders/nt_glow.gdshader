shader_type spatial;
// Flames, lit windows and runes. Always full colour, never shaded.
render_mode unshaded, cull_disabled;
uniform vec4 glow_color : source_color = vec4(1.0, 0.6, 0.25, 1.0);
/** Higher is brighter and spreads a wider halo. */
uniform float energy : hint_range(0.0, 16.0) = 2.0;
/** Higher makes the light flicker more. */
uniform float flicker : hint_range(0.0, 1.0) = 0.15;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float f = 1.0 + flicker * sin(TIME * 7.0 + wpos.x * 3.1 + wpos.z * 1.7) * sin(TIME * 4.3 + wpos.x);
	float up = clamp(NORMAL.z * 0.5 + 0.5, 0.0, 1.0);
	ALBEDO = glow_color.rgb * energy * f * mix(0.65, 1.1, up);
	ROUGHNESS = 0.5;
}
