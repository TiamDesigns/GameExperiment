shader_type canvas_item;
// The last step for styles that treat the whole picture: brush dabs, pixels or paper.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear, repeat_disable;
/** 1 brush dabs, 2 pixels, 3 paper grain. */
uniform int mode = 0;
/** Brush size in pixels at 1080p. */
uniform float dab_px : hint_range(1.0, 8.0) = 3.0;
/** How many big pixels fit in the height of the screen. */
uniform float pixel_rows : hint_range(90.0, 720.0) = 270.0;
uniform vec3 palette[40];
uniform int palette_size = 0;
/** Higher mixes neighboring palette colors in a checker pattern more often. */
uniform float dither : hint_range(0.0, 1.0) = 0.5;
uniform float grain : hint_range(0.0, 0.3) = 0.08;
uniform vec4 paper : source_color = vec4(1.0, 0.96, 0.88, 1.0);

float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }

// Kuwahara filter: each point takes the calmest of the four areas around it, which looks like flat dabs of paint.
vec3 dabs(vec2 uv, vec2 px) {
	vec3 best = vec3(0.0);
	float calm = 1e9;
	for (int k = 0; k < 4; k++) {
		vec2 dir = vec2(k % 2 == 0 ? -1.0 : 1.0, k < 2 ? -1.0 : 1.0);
		vec3 sum = vec3(0.0);
		vec3 sq = vec3(0.0);
		for (int i = 0; i < 4; i++) {
			for (int j = 0; j < 4; j++) {
				vec3 s = textureLod(screen_tex, uv + dir * vec2(float(i), float(j)) * px * dab_px / 3.0, 0.0).rgb;
				sum += s;
				sq += s * s;
			}
		}
		sum /= 16.0;
		vec3 v = abs(sq / 16.0 - sum * sum);
		if (v.r + v.g + v.b < calm) { calm = v.r + v.g + v.b; best = sum; }
	}
	return best;
}

vec3 pixels(vec2 uv, vec2 size) {
	float block = size.y / pixel_rows;
	vec2 cell = floor(uv * size / block);
	vec3 c = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		for (int j = 0; j < 4; j++) { c += textureLod(screen_tex, (cell + (vec2(float(i), float(j)) + 0.5) / 4.0) * block / size, 0.0).rgb; }
	}
	c /= 16.0;
	ivec2 b = ivec2(cell) % 2;
	float threshold = (float(b.x * 2 + b.y * 3 - 4 * b.x * b.y) + 0.5) / 4.0;
	// The two nearest palette colors, mixed by a 2 x 2 pattern.
	float d1 = 1e9; float d2 = 1e9; vec3 p1 = c; vec3 p2 = c;
	for (int i = 0; i < palette_size; i++) {
		vec3 e = (palette[i] - c) * vec3(0.9, 1.2, 0.8);
		float d = dot(e, e);
		if (d < d1) { d2 = d1; p2 = p1; d1 = d; p1 = palette[i]; }
		else if (d < d2) { d2 = d; p2 = palette[i]; }
	}
	float share = sqrt(d1) / max(sqrt(d1) + sqrt(d2), 1e-5);
	return share * dither > threshold * 0.5 + 0.12 ? p2 : p1;
}

void fragment() {
	vec2 size = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 px = SCREEN_PIXEL_SIZE * size.y / 1080.0;
	vec3 c = textureLod(screen_tex, SCREEN_UV, 0.0).rgb;
	if (mode == 1) { c = dabs(SCREEN_UV, px); }
	else if (mode == 2) { c = pixels(SCREEN_UV, size); }
	if (mode == 1 || mode == 3) {
		vec2 p = SCREEN_UV * size / size.y * 1080.0;
		float g = h(floor(p)) * 0.6 + h(floor(p * 0.5) + 9.0) * 0.4 - 0.5;
		c = c * paper.rgb * (1.0 + g * grain * 2.0) + g * grain * 0.12;
	}
	COLOR = vec4(c, 1.0);
}
