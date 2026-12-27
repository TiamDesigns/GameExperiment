shader_type spatial;
// Painted leaves for The Night Train: cut-out cards that share one neutral texture and take their color from vertex colors.
// Normals come from the whole clump, so a tree is lit as a few soft masses instead of thousands of small leaves.
// ROUGHNESS carries the number that tells the ink pass which object this is, so a line runs round a tree but not inside it.
render_mode cull_disabled, diffuse_burley;
#include "nt_light.gdshaderinc"

uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
/** Higher pushes the painted light and dark strokes apart. */
uniform float contrast : hint_range(0.5, 2.0) = 1.0;
uniform float saturation : hint_range(0.0, 2.0) = 1.0;
/** Leaf size at a distance. Higher keeps far trees fuller. */
uniform float far_cover : hint_range(0.0, 1.0) = 0.35;
/** How far leaves sway, in meters. 0 turns the wind off. */
uniform float sway : hint_range(0.0, 0.3) = 0.035;
/** Higher lets more light through leaves that face away from it. */
uniform float through : hint_range(0.0, 1.0) = 0.35;
/** Number that tells the ink pass which object this is. nt_look.gd sets it. */
uniform float object_id : hint_range(0.0, 1.0) = 1.0;
varying float v_jit;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float high = clamp(VERTEX.y * 0.6, 0.0, 1.0);
	float a = TIME * 1.1 + w.x * 0.55 + w.z * 0.4;
	VERTEX.x += (sin(a) + 0.4 * sin(a * 2.7 + w.y * 2.0)) * sway * high;
	VERTEX.z += cos(a * 0.8 + w.y) * sway * high * 0.6;
}

void fragment() {
	vec4 t = texture(albedo_tex, UV);
	vec2 px = UV * vec2(textureSize(albedo_tex, 0));
	float lod = max(0.0, 0.5 * log2(max(dot(dFdx(px), dFdx(px)), dot(dFdy(px), dFdy(px)))));
	ALPHA = t.a * (1.0 + lod * far_cover);
	ALPHA_SCISSOR_THRESHOLD = 0.4;
	// A card seen edge-on is only a broken row of dots, and each dot would get an ink line.
	vec3 face = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	if (abs(dot(face, normalize(VERTEX))) < 0.16) { discard; }
	vec3 c = t.rgb * COLOR.rgb * tint.rgb;
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(vec3(l), c, saturation);
	ALBEDO = max(c * pow(max(l, 0.002) / 0.12, contrast - 1.0), vec3(0.0));
	v_jit = clamp(dot(t.rgb, vec3(0.3333)) / 0.55 - 1.0, -1.0, 1.0) * 0.14;
	// Cards are seen from both sides. Both use the clump's own outward normal.
	if (!FRONT_FACING) NORMAL = -NORMAL;
	// Grass blades sit in their own cell of the shared texture. They are thinner than the ink, so they get none.
	bool grass = UV.y > 0.75 && UV.x > 0.375 && UV.x < 0.625;
	ROUGHNESS = grass ? 0.2 : mix(0.55, 1.0, object_id);
	SPECULAR = 0.0;
}

void light() {
	float n = clamp(mix(dot(NORMAL, LIGHT), 1.0, through * 0.5), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += lc * nt_steps(n * mix(ATTENUATION, 1.0, 0.12), v_jit);
	} else {
		DIFFUSE_LIGHT += lc * ATTENUATION * nt_steps(n * 0.8 + 0.2, v_jit);
	}
}
