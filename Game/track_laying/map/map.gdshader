shader_type canvas_item;
// Draws the land as a survey map: flat colors, simple pen marks, a veil over what nobody has seen, and the black fog.

uniform sampler2D ground_map : filter_nearest, repeat_disable; // red: exact ground, green: the old map's guess
uniform sampler2D height_map : filter_linear, repeat_disable;
uniform sampler2D seen_map : filter_linear, repeat_disable;
uniform sampler2D noise_map : filter_linear, repeat_enable;
uniform vec2 region_size = vec2(1600.0, 1000.0);
uniform float fog_x = -200.0;
uniform vec4 ink : source_color;
uniform vec4 flats : source_color;
uniform vec4 dunes : source_color;
uniform vec4 rock : source_color;
uniform vec4 canyon : source_color;
uniform vec4 water : source_color;
uniform vec4 oasis : source_color;
uniform vec4 hills : source_color;
uniform vec4 veil : source_color;
uniform vec4 black_fog : source_color;

float line(float distance_to_line, float half_width) {
	float soft = fwidth(distance_to_line) + 0.0001;
	return 1.0 - smoothstep(half_width - soft * 0.5, half_width + soft * 0.5, distance_to_line);
}

int kind_of(float value) {
	return int(floor(value * 255.0 / 32.0 + 0.5));
}

vec3 color_of(int kind) {
	if (kind == 1) return dunes.rgb;
	if (kind == 2) return rock.rgb;
	if (kind == 3) return canyon.rgb;
	if (kind == 4) return water.rgb;
	if (kind == 5) return oasis.rgb;
	if (kind == 6) return hills.rgb;
	return flats.rgb;
}

// How much ink a spot gets. The place is in meters.
float marks(int kind, vec2 at, float height) {
	if (kind == 1) {
		float row = floor(at.y / 17.0);
		vec2 q = vec2(fract(at.x / 34.0 + row * 0.5), fract(at.y / 17.0));
		return 0.42 * line(abs(length((q - vec2(0.5, 1.15)) * vec2(1.0, 0.8)) - 0.56), 0.035) * step(abs(q.x - 0.5), 0.4);
	}
	if (kind == 2) {
		float level = fract(height * 9.0);
		return 0.55 * line(min(level, 1.0 - level) / 9.0, 0.007);
	}
	if (kind == 3) {
		return 0.45 * line(abs(fract((at.x + at.y) / 13.0) - 0.5) * 13.0, 1.1);
	}
	if (kind == 4) {
		float wave = fract((at.y + sin(at.x / 7.0) * 2.0) / 14.0);
		return 0.4 * line(abs(wave - 0.5) * 14.0, 0.9);
	}
	if (kind == 5) {
		float row = floor(at.y / 15.0);
		vec2 q = vec2(fract(at.x / 18.0 + row * 0.5), fract(at.y / 15.0)) - 0.5;
		return 0.5 * line(length(q * vec2(18.0, 15.0)), 2.2);
	}
	if (kind == 6) {
		// Small peaks, so a climb doesn't look like dunes or rock.
		float row = floor(at.y / 20.0);
		vec2 q = vec2(fract(at.x / 26.0 + row * 0.5) - 0.5, fract(at.y / 20.0));
		return 0.6 * line(abs(q.y - 0.25 - abs(q.x) * 1.5) * 14.0, 1.0) * step(abs(q.x), 0.34);
	}
	return 0.0;
}

void fragment() {
	vec2 at = UV * region_size;
	vec4 grain = texture(noise_map, at / 520.0);
	vec4 fine = texture(noise_map, at / 130.0 + 0.37);
	float wobble = grain.r - 0.5;
	float wobble_2 = texture(noise_map, at.yx / 520.0 + 0.21).r - 0.5;

	// What someone has really seen, with slightly uneven borders between kinds of ground.
	vec2 near = (at + vec2(wobble, wobble_2) * 22.0) / region_size;
	int exact_kind = kind_of(texture(ground_map, near).r);
	float height = texture(height_map, UV).r;
	vec3 exact = color_of(exact_kind);
	exact = mix(exact, ink.rgb, marks(exact_kind, at, height));
	// A pen line where the ground changes.
	vec2 texel = vec2(3.0) / region_size;
	int right = kind_of(texture(ground_map, near + vec2(texel.x, 0.0)).r);
	int below = kind_of(texture(ground_map, near + vec2(0.0, texel.y)).r);
	if (right != exact_kind || below != exact_kind) {
		exact = mix(exact, ink.rgb, 0.7);
	}

	// What the old map says: wide smudges without any marks.
	vec2 rough = (at + vec2(wobble, wobble_2) * 120.0 + (fine.rg - 0.5) * 16.0) / region_size;
	int rough_kind = kind_of(texture(ground_map, rough).g);
	vec3 guess = mix(color_of(rough_kind), veil.rgb, 0.5);
	float hatch = line(abs(fract((at.x - at.y) / 11.0) - 0.5) * 11.0, 0.7);
	guess = mix(guess, ink.rgb, hatch * 0.1);
	// The same pen marks, but fainter. Rock gets plain strokes, because its height is still a secret.
	float rough_marks = rough_kind == 2 ? 0.5 * line(abs(fract((at.x + at.y * 0.6) / 17.0) - 0.5) * 17.0, 1.2) * step(fract(at.y / 19.0), 0.55) : marks(rough_kind, at, 0.0);
	guess = mix(guess, ink.rgb, rough_marks * 0.6);

	float seen = texture(seen_map, UV).r + (fine.r - 0.5) * 0.35;
	float shown = smoothstep(0.42, 0.52, seen);
	float rim = shown * (1.0 - smoothstep(0.52, 0.66, seen));
	vec3 result = mix(guess, exact, shown);
	result = mix(result, ink.rgb, rim * 0.35);
	result *= 0.97 + 0.06 * fine.r;

	// The black fog, with an edge that boils slowly.
	float edge = fog_x + (texture(noise_map, vec2(TIME * 0.006, at.y / 420.0)).r - 0.5) * 110.0 + (texture(noise_map, vec2(at.x / 160.0 - TIME * 0.02, at.y / 150.0)).r - 0.5) * 60.0;
	float dark = smoothstep(26.0, 0.0, at.x - edge);
	result = mix(result, black_fog.rgb, dark * 0.96);
	COLOR = vec4(result, 1.0);
}
