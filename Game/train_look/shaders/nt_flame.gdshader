shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Flames and sparks over a bed of coal. nt_furnace_fire.gd makes the mesh: VERTEX is where a flame stands,
// UV runs across and up it, COLOR.r is a random number, COLOR.g its size and COLOR.b is 1 for a spark.
#include "nt_noise.gdshaderinc"
/** Higher makes the flames taller and brighter. 0 puts the fire out. */
uniform float level : hint_range(0.0, 1.5) = 1.0;
/** 0 is a normal orange fire and 1 the blue perfect burn. */
uniform float perfect : hint_range(0.0, 1.0) = 0.0;
varying vec4 v_id;
varying float v_life;

void vertex() {
	v_id = COLOR;
	vec3 cam = normalize((inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz - VERTEX);
	vec3 across = normalize(cross(vec3(0.0, 1.0, 0.0), cam));
	float x = UV.x * 2.0 - 1.0;
	if (COLOR.b > 0.5) {
		// Sparks ride the hot air up and die.
		v_life = fract(TIME * mix(0.35, 0.8, COLOR.g) + COLOR.r * 9.0);
		float turn = TIME * 2.0 + COLOR.r * 40.0;
		vec3 p = VERTEX + vec3(0.35 * sin(turn), v_life * mix(1.8, 3.8, COLOR.g), 0.35 * cos(turn * 0.8)) * vec3(v_life, 1.0, v_life);
		float s = mix(0.014, 0.030, COLOR.g) * step(0.05, level);
		VERTEX = p + across * x * s + cross(cam, across) * (UV.y * 2.0 - 1.0) * s * 1.8;
	} else {
		v_life = 0.0;
		// Seen from above an upright flame looks short, so its tip leans a little towards the top of the picture.
		vec3 up = normalize(vec3(0.0, 1.0, 0.0) + cross(cam, across) * 0.55);
		float puff = 0.90 + 0.10 * sin(TIME * (5.0 + COLOR.r * 5.0) + COLOR.r * 30.0) * (1.0 - 0.7 * perfect);
		float high = mix(1.0, 2.9, COLOR.g) * mix(0.25, 1.0, min(level, 1.0)) * max(level, 1.0) * puff;
		float wide = mix(0.38, 0.74, COLOR.g) * mix(0.6, 1.0, min(level, 1.0)) * mix(1.0, 0.82, perfect);
		VERTEX += across * x * wide + up * (UV.y * high - 0.12);
	}
}

vec3 heat_color(float h) {
	vec3 warm = mix(vec3(0.30, 0.020, 0.004), vec3(0.95, 0.20, 0.018), smoothstep(0.05, 0.42, h));
	warm = mix(warm, vec3(1.0, 0.56, 0.12), smoothstep(0.40, 0.70, h));
	warm = mix(warm, vec3(1.0, 0.90, 0.55), smoothstep(0.80, 1.05, h));
	vec3 blue = mix(vec3(0.020, 0.030, 0.36), vec3(0.030, 0.24, 1.0), smoothstep(0.05, 0.42, h));
	blue = mix(blue, vec3(0.16, 0.62, 1.0), smoothstep(0.40, 0.70, h));
	blue = mix(blue, vec3(0.70, 0.95, 1.0), smoothstep(0.74, 1.0, h));
	return mix(warm, blue, perfect);
}

void fragment() {
	float x = UV.x * 2.0 - 1.0;
	float y = UV.y;
	if (v_id.b > 0.5) {
		float r = length(vec2(x, y * 2.0 - 1.0));
		ALBEDO = heat_color(0.75) * smoothstep(1.0, 0.2, r) * smoothstep(1.0, 0.55, v_life) * 1.6 * min(level, 1.0);
	} else {
		float seed = v_id.r * 61.0;
		// A clean fire burns steadier than a smoky one.
		float wild = mix(1.0, 0.55, perfect);
		float t = TIME * mix(1.5, 1.9, perfect);
		// The whole tongue sways, and its tip more than its foot.
		x += (fbm(vec2(seed, y * 1.3 - t * 0.9)) - 0.5) * 1.9 * y * wild;
		float shape = 0.80 * pow(max(1.0 - y, 0.0), 0.75) * smoothstep(-0.12, 0.22, y);
		// Holes rise through the flame and tear pieces off its tip.
		float n = fbm(vec2(x * 1.5 + seed, y * 2.6 - t * 1.7));
		float lick = fbm(vec2(x * 3.4 - seed, y * 4.6 - t * 2.9));
		float d = shape - abs(x) * 0.95 + (n - 0.52) * mix(0.55, 1.5, y) * wild + (lick - 0.5) * 0.45 * wild;
		float body = smoothstep(0.0, 0.10, d);
		// Hottest low in the middle. Soft steps keep it looking painted.
		float h = clamp(d * 1.45, 0.0, 1.0) * mix(1.0, 0.45, y);
		h = mix(h, floor(h * 5.0 + 0.5) / 5.0, 0.55);
		float foot = smoothstep(0.0, 0.16, y);
		float edges = smoothstep(1.0, 0.85, abs(UV.x * 2.0 - 1.0)) * smoothstep(1.0, 0.9, y);
		ALBEDO = heat_color(h) * body * foot * edges * mix(0.34, 0.62, h) * smoothstep(0.0, 0.25, level);
	}
}
