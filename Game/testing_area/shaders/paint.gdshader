shader_type spatial;
// Tiam's look: painted color, three light bands, violet-blue shadow. Numbers start from Art/Environment/source/nt_look.py.
render_mode diffuse_lambert, specular_disabled;
#include "see_through.gdshaderinc"

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, hint_default_white;
uniform sampler2D glow_map : source_color, filter_linear_mipmap, hint_default_black;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 glow_color : source_color = vec3(0.0);
uniform float glow_strength = 1.0;
uniform bool is_scenery = true;
uniform bool two_sided = true;
uniform float band_amount = 1.0;        // 0 smooth light, 1 hard bands.
uniform float band_softness = 0.06;
uniform vec3 shadow_color : source_color = vec3(0.36, 0.33, 0.58);
uniform float shadow_light = 0.35;      // How bright the shadow side is.
uniform float saturation = 1.0;
uniform float self_light = 0.0;         // For heroes: 0 lit by the scene, 1 only the light painted on them.

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float solid = 1.0;
	if (is_scenery && !IN_SHADOW_PASS) {
		solid = solidness(world, VERTEX.z, SCREEN_UV, VIEWPORT_SIZE, VIEW_MATRIX, PROJECTION_MATRIX);
		if (solid < 1.0 && solid <= dither_step(FRAGCOORD.xy)) discard;
	}
	vec3 color = texture(paint, UV).rgb * tint;
	color = max(mix(vec3(dot(color, vec3(0.2126, 0.7152, 0.0722))), color, saturation), vec3(0.0));
	ALBEDO = color * (1.0 - self_light);
	// The ink pass reads this. 1 gets lines. 0.2 gets none: heroes have their own, and half-open walls would turn black.
	ROUGHNESS = is_scenery && solid >= 1.0 ? 1.0 : 0.2;
	EMISSION = (texture(glow_map, UV).rgb + glow_color) * glow_strength + color * self_light;
}

float bands(float lit) {
	float s = band_softness;
	return 0.55 * smoothstep(0.09 - s, 0.09 + s, lit) + 0.31 * smoothstep(0.53 - s, 0.53 + s, lit) + 0.14 * smoothstep(0.88 - s, 0.88 + s, lit);
}

void light() {
	float facing = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	if (LIGHT_IS_DIRECTIONAL) {
		float lit = facing * ATTENUATION;
		float amount = mix(lit, bands(lit), band_amount);
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * mix(shadow_color * shadow_light, vec3(1.0), amount);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * ATTENUATION * mix(facing, bands(facing), band_amount);
	}
}
