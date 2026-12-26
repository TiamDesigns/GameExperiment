shader_type spatial;
// Desert sand with paved paths, and an optional measuring grid.
render_mode diffuse_lambert, specular_disabled;
uniform vec3 sand_dark : source_color = vec3(0.56, 0.43, 0.37);
uniform vec3 sand_light : source_color = vec3(0.70, 0.56, 0.45);
uniform vec3 stone_dark : source_color = vec3(0.45, 0.42, 0.44);
uniform vec3 stone_light : source_color = vec3(0.60, 0.56, 0.53);
uniform float grid = 0.0;
uniform float band_amount = 1.0;
uniform vec3 shadow_color : source_color = vec3(0.36, 0.33, 0.58);
uniform float shadow_light = 0.35;
uniform float saturation = 1.0;
varying vec3 world;

const vec4 PATHS[7] = vec4[](vec4(-45.0, -4.5, 45.0, -4.5), vec4(0.0, 6.0, 0.0, -33.0), vec4(-38.0, -20.5, 22.0, -20.5), vec4(-17.0, -5.0, -17.0, -20.0), vec4(20.5, -5.0, 20.5, -20.0), vec4(20.5, -9.0, 44.0, -9.0), vec4(-0.1, -12.5, 0.1, -12.5));
const float WIDTHS[7] = float[](1.9, 2.4, 1.7, 1.4, 1.5, 1.3, 7.2);

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec2 hash2(vec2 p) { return vec2(hash(p), hash(p + 17.3)); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float path_distance(vec2 p) {
	float best = 1000.0;
	for (int i = 0; i < 7; i++) {
		vec2 a = PATHS[i].xy; vec2 d = PATHS[i].zw - a;
		best = min(best, distance(p, a + d * clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0)) - WIDTHS[i]);
	}
	return best;
}
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = world.xz;
	float patches = smoothstep(0.42, 0.52, noise(p * 0.22)) * 0.5 + smoothstep(0.5, 0.58, noise(p * 0.6 + 40.0)) * 0.3;
	vec3 color = mix(sand_dark, sand_light, 0.35 + patches * 0.65);
	if (path_distance(p) + (noise(p * 1.3) - 0.5) * 1.4 < 0.0) {
		vec2 cell = floor(p * 0.95); vec2 inside = fract(p * 0.95);
		float first = 8.0; float second = 8.0; vec2 id = vec2(0.0);
		for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
			vec2 n = vec2(float(x), float(y));
			float d = distance(n + 0.12 + 0.76 * hash2(cell + n), inside);
			if (d < first) { second = first; first = d; id = cell + n; } else second = min(second, d);
		}
		vec3 stone = mix(stone_dark, stone_light, 0.35 + 0.65 * hash(id + 3.0));
		color = mix(stone * 0.80, stone, smoothstep(0.04, 0.09, second - first));
	}
	vec2 one = abs(fract(p - 0.5) - 0.5) / fwidth(p);
	vec2 five = abs(fract(p / 5.0 - 0.5) - 0.5) / fwidth(p / 5.0);
	float lines = max((1.0 - min(min(one.x, one.y), 1.0)) * 0.25, 1.0 - min(min(five.x, five.y) * 0.6, 1.0));
	color = mix(color, vec3(0.05, 0.03, 0.08), lines * grid * 0.7);
	ALBEDO = max(mix(vec3(dot(color, vec3(0.2126, 0.7152, 0.0722))), color, saturation), vec3(0.0));
	ROUGHNESS = 1.0;
}
void light() {
	float facing = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	if (LIGHT_IS_DIRECTIONAL) {
		// The ground is flat, so only shadows matter. Banding its facing would change all of it at once.
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * mix(shadow_color * shadow_light, vec3(mix(facing, 0.35 + 0.65 * facing, band_amount)), ATTENUATION);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * ATTENUATION * facing;
	}
}
