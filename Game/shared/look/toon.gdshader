shader_type spatial;
// The game's look: three hard bands of light and a violet shadow (Art/Style/README.md).

uniform vec4 color : source_color = vec4(1.0);
uniform sampler2D color_texture : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D glow_texture : source_color, hint_default_black;
uniform float glow_strength = 2.0;
uniform vec3 shadow_tint : source_color = vec3(0.36, 0.33, 0.58);

void fragment() {
	ALBEDO = color.rgb * texture(color_texture, UV).rgb;
	EMISSION = texture(glow_texture, UV).rgb * glow_strength;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float lit = dot(NORMAL, LIGHT) * ATTENUATION;
	float band = lit > 0.45 ? 1.0 : (lit > 0.08 ? 0.6 : 0.0);
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * mix(shadow_tint * 0.35, vec3(1.0), band);
}
