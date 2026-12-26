// Shared by all six style shaders: what color a surface has before the style lights it.
#include "res://train_look/shaders/nt_noise.gdshaderinc"

/** 0 models, 1 ground, 2 plain color (track), 3 smoke, 4 leaves, 5 ice. */
uniform int role = 0;
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D metal_tex : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D emission_tex : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
/** 0 paints each face one flat color. 1 is the model's own painted texture, with its scratches and rust. */
uniform float detail : hint_range(0.0, 1.0) = 0.5;
/** Higher smears small marks in the texture away. */
uniform float blur : hint_range(0.0, 6.0) = 0.0;
/** The train's parts carry a flat color on each face. Other models don't, so theirs comes from a very blurred texture. */
uniform bool face_colors = true;
/** Pulls every color toward this one, so a whole forest fits the style. The alpha says how far. */
uniform vec4 wash : source_color = vec4(0.5, 0.5, 0.5, 0.0);
/** Colors grass by itself, because the shared grass is dry gold. The alpha says how far. */
uniform vec4 grass_color : source_color = vec4(0.4, 0.5, 0.2, 0.0);
/** How far leaves sway, in meters. */
uniform float sway : hint_range(0.0, 0.3) = 0.035;
/** Leaves only: shows the solid middle of each clump instead of its small leaf cards, for simple round crowns. */
uniform bool blobs = false;
/** How far the solid middle is pushed out to fill the space of the hidden cards, in meters. */
uniform float blob_grow = 0.14;
/** Ice only: the color of its cracks, and how strongly they show. */
uniform vec4 crack_color : source_color = vec4(0.95, 0.98, 1.0, 1.0);
uniform float crack_energy : hint_range(0.0, 1.0) = 0.6;
uniform bool hide_rivets = false;
uniform vec4 bronze : source_color = vec4(0.72, 0.48, 0.18, 1.0);
uniform vec4 steel : source_color = vec4(0.30, 0.31, 0.35, 1.0);
/** Multiplies wood, cloth and paint. */
uniform vec4 other_tint : source_color = vec4(1.0);
uniform float saturation : hint_range(0.0, 2.0) = 1.0;
uniform vec4 plain : source_color = vec4(0.4, 0.3, 0.25, 1.0);
uniform float emission_energy : hint_range(0.0, 16.0) = 2.0;
/** Higher lights the amber glass in the nose more. */
uniform float glass_glow : hint_range(0.0, 8.0) = 2.0;
uniform vec4 ground_path : source_color = vec4(0.4, 0.33, 0.27, 1.0);
uniform vec4 ground_far : source_color = vec4(0.25, 0.35, 0.2, 1.0);
uniform vec4 ground_mark : source_color = vec4(0.2, 0.28, 0.18, 1.0);
/** Half width in meters of the bare strip along the track. */
uniform float path_half_m = 10.0;
/** 1 breaks the edge of the strip up with noise. 0 is a clean fade. */
uniform float ground_rough : hint_range(0.0, 1.0) = 1.0;

/** Higher lays more low mist over the ground beside the track. */
uniform float mist : hint_range(0.0, 1.0) = 0.0;
uniform vec4 mist_color : source_color = vec4(0.5, 0.65, 0.7, 1.0);

/** The part of the shared leaf texture that covers the solid middle of a clump. */
bool st_is_core(vec2 uv) { return uv.x > 0.625 && uv.y > 0.5 && uv.y < 0.875; }

varying vec3 v_world;
varying vec3 v_face;
varying float v_rivet;

vec3 st_to_linear(vec3 c) { return pow(c, vec3(2.2)); }
float st_lum(vec3 c) { return dot(c, vec3(0.3, 0.59, 0.11)); }

/** Tints a color with the style's wash and keeps how light it is. */
vec3 st_washed(vec3 c) { return mix(c, wash.rgb * st_lum(c) / max(st_lum(wash.rgb), 0.01), wash.a); }

vec3 st_ground(vec2 p) {
	float wander = (fbm(p * vec2(0.22, 0.09)) - 0.5) * 9.0 * ground_rough;
	float far = smoothstep(-1.0 - 5.0 * (1.0 - ground_rough), 1.0 + 5.0 * (1.0 - ground_rough), abs(p.x) - path_half_m + wander);
	vec3 c = mix(ground_path.rgb, ground_far.rgb, far);
	float tuft = fbm(p * vec2(0.55, 0.40) + 40.0) * 0.6 + fbm(p * vec2(2.2, 1.3)) * 0.4;
	c = mix(c, ground_mark.rgb, smoothstep(0.47, 0.56, tuft) * mix(0.35, 0.9, far) * ground_rough);
	// Banks of low mist on both sides, away from the track.
	float bank = smoothstep(0.40, 0.68, fbm(p * vec2(0.10, 0.05) + 12.0)) * smoothstep(10.0, 20.0, abs(p.x) + wander * 0.5);
	c = mix(c, mist_color.rgb, bank * mist);
	// Darker ballast under the rails keeps the track readable in every style.
	return c * mix(0.72, 1.0, smoothstep(5.6, 7.2, abs(p.x) + wander * 0.12));
}

/** How much of this point is bronze (x) and steel (y). The model's metal map is sharper than the type stored on the face. */
vec2 st_metal(vec2 uv, vec4 face_color) {
	if (role != 0) { return vec2(0.0); }
	float kind = uv.x > -0.5 ? texture(metal_tex, uv).b : face_color.a;
	return vec2(smoothstep(0.68, 0.80, kind), smoothstep(0.18, 0.30, kind) * smoothstep(0.80, 0.68, kind));
}

/** face_color is the flat color of the face from make_style_meshes.py, with the material type in alpha. */
vec3 st_color(vec2 uv, vec4 face_color) {
	if (role == 1) { return st_ground(v_world.xz); }
#ifdef ST_LEAVES
	// The leaf texture is a neutral gray and the real color is in the vertex colors.
	float shade = mix(0.55, dot(texture(albedo_tex, uv).rgb, vec3(0.3333)), detail);
	vec3 leaf = face_color.rgb * shade * other_tint.rgb;
	bool grass = uv.x > 0.375 && uv.x < 0.625 && uv.y > 0.75;
	if (grass) { leaf = mix(leaf, grass_color.rgb * st_lum(leaf) / 0.16, grass_color.a); }
	leaf = max(mix(vec3(st_lum(leaf)), leaf, saturation), vec3(0.0));
	// Snow on branches stays white, whatever the forest's tint is.
	float snow = smoothstep(0.35, 0.55, min(face_color.r, min(face_color.g, face_color.b)));
	return mix(st_washed(leaf), leaf * mix(1.0, 1.35, float(blobs)), snow);
#endif
	if (role == 2 || role == 3) { return plain.rgb; }
	if (role == 5) {
		// Ice: the model's own light and dark in the style's color, with a few long cracks from the world position.
		vec3 t = mix(textureLod(albedo_tex, uv, 6.0).rgb, texture(albedo_tex, uv, blur).rgb, detail);
		vec3 own_ice = mix(vec3(st_lum(t)), t, saturation);
		vec3 ice = mix(plain.rgb * clamp(st_lum(t) / 0.55, 0.45, 1.5), own_ice, 0.35);
		vec2 q = vec2(v_world.x + v_world.y * 0.6, v_world.z - v_world.y * 0.8);
		float vein = abs(fbm(q * 0.55) - 0.5);
		return mix(ice, crack_color.rgb, smoothstep(0.016, 0.006, vein) * crack_energy);
	}
	if (!face_colors) {
		vec2 kind = st_metal(uv, vec4(0.0));
		vec3 calm = textureLod(albedo_tex, uv, 5.0).rgb;
		vec3 mixed = mix(calm, texture(albedo_tex, uv, blur).rgb, detail) * plain.rgb;
		mixed = mix(mixed, bronze.rgb * clamp(st_lum(mixed) / 0.13, 0.5, 1.5), kind.x);
		mixed = mix(mixed, steel.rgb * clamp(st_lum(mixed) / 0.075, 0.5, 1.5), kind.y * 0.6);
		return max(st_washed(mix(vec3(st_lum(mixed)), mixed * other_tint.rgb, saturation)), vec3(0.0));
	}
	vec2 metal = st_metal(uv, face_color);
	vec3 own = st_to_linear(face_color.rgb);
	// Yellow paint on steel, around the fuel hole, keeps its own color.
	float yellow = step(0.52, own.g / max(own.r, 0.001)) * step(own.b, own.r * 0.35) * step(0.14, own.r) * step(face_color.a, 0.75);
	metal *= 1.0 - yellow;
	float l = st_lum(own);
	vec3 plate = steel.rgb * clamp(pow(l / 0.075, 0.45), 0.7, 1.35);
	// The deck is brownish gray with a non-metal type. Dull colors take the steel's hue, so the deck and hull match.
	float dull = 1.0 - smoothstep(0.42, 0.62, 1.0 - own.b / max(own.r, 0.001));
	metal.y = max(metal.y, dull * 0.8 * (1.0 - metal.x) * (1.0 - yellow));
	vec3 flat_c = mix(mix(own * other_tint.rgb, plate, metal.y), bronze.rgb, metal.x);
	vec3 c = flat_c;
	if (uv.x > -0.5) {
		// Only the light and dark of the texture is used on metal, so each style keeps its own bronze and steel.
		vec3 t = texture(albedo_tex, uv, blur).rgb;
		vec3 painted = mix(t * other_tint.rgb, plate * clamp(st_lum(t) / max(l, 0.004), 0.3, 2.2), metal.y);
		painted = mix(painted, bronze.rgb * clamp(st_lum(t) / 0.13, 0.35, 1.8), metal.x);
		c = mix(flat_c, painted, detail);
	}
	return max(mix(vec3(st_lum(c)), c, saturation), vec3(0.0));
}

/** Painted shine on bronze, from 0 to 1. up_dir is the reflected view direction in the world. */
float st_shine(float bronze_amount, vec3 up_dir, float soft) {
	float stroke = fbm(vec2(v_world.z + v_world.x * 0.7, v_world.y + v_world.x * 0.3) * vec2(0.7, 2.0)) - 0.5;
	float up = up_dir.y + stroke * 1.1;
	return bronze_amount * (0.45 * smoothstep(0.15 - soft, 0.15 + soft, up) + 0.55 * smoothstep(0.80 - soft, 0.80 + soft, up));
}

vec3 st_glow(vec2 uv) {
	if (role == 5) { return plain.rgb * 0.16; }
	if (role != 0 || uv.x < -0.5) { return vec3(0.0); }
	vec3 e = texture(emission_tex, uv).rgb * emission_energy;
	if (!face_colors) { return e; }
	// Amber glass without a mark in the glow map still gets some light. It is the only strong amber that is not metal.
	vec3 g = texture(albedo_tex, uv).rgb;
	float amber = step(g.b, g.r * 0.085) * step(g.r * 0.24, g.g) * step(g.g, g.r * 0.46) * step(0.09, g.r) * step(texture(metal_tex, uv).b, 0.1);
	// Glass that the glow map already lights must not be lit twice.
	amber *= 1.0 - smoothstep(0.02, 0.10, st_lum(e));
	return e + amber * glass_glow * g * vec3(1.35, 0.95, 0.75);
}

float st_step(float x, float at, float soft) { return smoothstep(at - soft, at + soft, x); }

#define ST_VERTEX_BASE if (role == 0 && hide_rivets && UV2.x > 0.5) { VERTEX = vec3(0.0); } \
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; \
	v_face = normalize(mat3(MODEL_MATRIX) * NORMAL);

#ifdef ST_LEAVES
// Leaves sway, and a card seen edge-on is dropped, because it would only be a broken row of dots.
#define ST_VERTEX if (blobs) { if (st_is_core(UV)) { VERTEX += NORMAL * blob_grow; } else if (UV.y < 0.5) { VERTEX = vec3(0.0); } } \
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; \
	float swing = TIME * 1.1 + at.x * 0.55 + at.z * 0.4; \
	VERTEX.x += (sin(swing) + 0.4 * sin(swing * 2.7 + at.y * 2.0)) * sway * clamp(VERTEX.y * 0.6, 0.0, 1.0); \
	ST_VERTEX_BASE
#define ST_CUT vec2 leaf_px = UV * vec2(textureSize(albedo_tex, 0)); \
	float leaf_lod = max(0.0, 0.5 * log2(max(dot(dFdx(leaf_px), dFdx(leaf_px)), dot(dFdy(leaf_px), dFdy(leaf_px))))); \
	if (!(blobs && st_is_core(UV)) && texture(albedo_tex, UV).a * (1.0 + leaf_lod * 0.35) < 0.4) { discard; } \
	if (!blobs && abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), normalize(VERTEX))) < 0.16) { discard; } \
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
#define ST_LEAF_END ROUGHNESS = 0.5;
#else
#define ST_VERTEX ST_VERTEX_BASE
#define ST_CUT
#define ST_LEAF_END
#endif
