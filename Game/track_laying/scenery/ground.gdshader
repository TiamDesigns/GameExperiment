shader_type spatial;
// The land in the game's look: one color per kind of ground, three hard bands of light and a violet shadow, as in shared/look/toon.gdshader.

// UV.x is the kind of ground, UV.y a small change in brightness.
uniform vec4 colors[8] : source_color;
uniform vec3 shadow_tint : source_color = vec3(0.36, 0.33, 0.58);

void fragment() {
	ALBEDO = colors[int(UV.x + 0.5)].rgb * UV.y;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float lit = dot(NORMAL, LIGHT) * ATTENUATION;
	float band = lit > 0.45 ? 1.0 : (lit > 0.08 ? 0.6 : 0.0);
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * mix(shadow_tint * 0.35, vec3(1.0), band);
}
