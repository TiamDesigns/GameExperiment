// When everything happens to a row of track, as a share of its progress from 0 (nothing there) to 1 (finished).
// Rails go by the progress of the last row in their bar, which is up to 0.35 behind (NTTrackBuilder.BAR_GAP).
const float NT_SLEEPER_APPEARS = 0.06;
const float NT_SLEEPER_FALLS = 0.24;
const float NT_SLEEPER_LANDS = 0.36;
const float NT_RAIL_APPEARS = 0.10;
const float NT_RAIL_FALLS = 0.34;
const float NT_RAIL_LANDS = 0.47;
const float NT_SPIKES_APPEAR = 0.62;
const float NT_FIRST_HIT = 0.84;
const float NT_BETWEEN_HITS = 0.035;
const float NT_HIT = 0.03;

/** The progress of each row in red and of its rails in green, with one pixel for each row. */
uniform sampler2D nt_rows : filter_nearest, repeat_disable;
uniform vec3 nt_light_color : source_color = vec3(1.0, 0.72, 0.28);
/** Higher makes the pieces appear in brighter light. */
uniform float nt_light_strength = 2.4;

vec2 nt_get_progress(vec4 mark) {
	return texelFetch(nt_rows, ivec2(int(mark.x + 0.5), int(mark.y + 0.5)), 0).rg;
}

float nt_random(vec2 seed) {
	return fract(sin(dot(seed, vec2(12.9898, 78.233))) * 43758.5453);
}

/** Goes from 0 to 1 between two times. */
float nt_between(float from, float to, float now) {
	return clamp((now - from) / (to - from), 0.0, 1.0);
}
