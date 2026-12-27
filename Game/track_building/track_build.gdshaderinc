// Lets a piece of track appear in light, fly in, and drop into its place. NTTrackBuildingParts adds it to the paint of the track.
// Moves are worked out in world space: up, away from the other set of tracks, and along the line.
#include "res://track_building/track_build_times.gdshaderinc"

/** 0 sleeper, 1 rail, 2 joint, 3 rod, 4 stone bed. */
uniform int nt_part = 0;
/** Higher lets the pieces appear further above the ground, in meters. */
uniform float nt_drop_height = 2.4;
/** Higher makes the spikes larger before they are hit. */
uniform float nt_spike_size = 2.6;
/** The model's spikes start at this height, in meters. */
const float NT_SPIKE_FOOT = -0.1;
/** Height of the part of a spike below its head, in meters. */
const float NT_SPIKE_NECK = 0.02;

/** How much of the piece is there, from 0 to 1. */
varying float nt_there;
/** How much it still glows. */
varying float nt_heat;
varying vec3 nt_at;

/** Height of a small bounce after landing, from 1 down to 0. */
float nt_bounce(float now) {
	return now <= 0.0 || now >= 1.0 ? 0.0 : sin(now * 3.14159) * (1.0 - now);
}

/** Height of one end of a bar of rail that lands at a given time. */
float nt_bar_height(float lands, float now) {
	float fall = nt_between(NT_RAIL_FALLS, lands, now);
	return (1.0 - fall * fall) * nt_drop_height * 0.75 + 0.05 * nt_bounce(nt_between(lands, lands + 0.05, now));
}

void nt_build(vec4 mark, vec4 loose, mat3 to_world, inout vec3 vertex, out vec3 move, out float there, out float heat, out vec3 at) {
	vec2 progress = nt_get_progress(mark);
	float p = progress.x;
	float row = mark.x + mark.y * 1024.0;
	float dice = nt_random(vec2(row, mark.z));
	move = vec3(0.0);
	at = vertex + vec3(dice * 7.0, 0.0, row * 0.84);
	there = 1.0;
	heat = 0.0;
	if (nt_part == 0 && loose.x < 0.5) {
		there = nt_between(NT_SLEEPER_APPEARS, 0.22, p);
		float glide = 1.0 - smoothstep(NT_SLEEPER_APPEARS, NT_SLEEPER_FALLS + 0.04, p);
		float fall = nt_between(NT_SLEEPER_FALLS, NT_SLEEPER_LANDS, p);
		float air = 1.0 - fall * fall;
		// It tips over a little on its way, and lies flat when it lands.
		float tip = (dice - 0.5) * 1.1 * air;
		vertex.yz = mat2(vec2(cos(tip), sin(tip)), vec2(-sin(tip), cos(tip))) * (vertex.yz + vec2(0.2, 0.0)) - vec2(0.2, 0.0);
		move = vec3(glide * 1.6, air * nt_drop_height * mix(0.55, 0.8, dice) + 0.09 * nt_bounce(nt_between(NT_SLEEPER_LANDS, 0.44, p)), 0.0);
		heat = 1.0 - smoothstep(0.14, NT_SLEEPER_LANDS, p);
	} else if (nt_part == 0) {
		// A long glowing spike stands above its place, and one hit drives it in.
		float hit = NT_FIRST_HIT + loose.y * NT_BETWEEN_HITS;
		float drive = nt_between(hit, hit + NT_HIT, p);
		drive *= drive;
		float wind_up = smoothstep(hit - 0.07, hit, p) * (1.0 - drive);
		// It waits until the rail is almost down, so the bar doesn't fall through it.
		there = min(nt_between(NT_SPIKES_APPEAR + loose.y * 0.015, 0.72 + loose.y * 0.015, p), nt_between(NT_RAIL_LANDS - 0.07, NT_RAIL_LANDS, progress.y));
		// Above the ground the short neck is a long nail with a point. The point goes into the sleeper, where nobody sees it.
		float neck = clamp((vertex.y - NT_SPIKE_FOOT) / NT_SPIKE_NECK, 0.0, 1.0);
		float nail = 1.0 - smoothstep(0.95, 1.0, nt_between(hit, hit + NT_HIT, p));
		float wide = mix(nt_spike_size, 1.0, drive) * mix(1.0, mix(0.1, 0.6, neck), nail);
		vertex.xz = loose.zw + (vertex.xz - loose.zw) * wide;
		vertex.y = NT_SPIKE_FOOT + (vertex.y - NT_SPIKE_FOOT) * mix(nt_spike_size, 1.0, drive) - 0.17 * nt_spike_size * nail * (1.0 - neck);
		// It appears high up, waits just above its place, and swings back a little before the hit.
		move.y = (1.0 - drive) * (0.2 * nt_spike_size + 0.3 * (1.0 - smoothstep(NT_SPIKES_APPEAR, 0.76, p))) + wind_up * 0.35;
		heat = max(max(1.0 - smoothstep(0.68, 0.8, p), 0.5 * (1.0 - drive)), (1.0 - smoothstep(hit + NT_HIT, min(hit + NT_HIT + 0.05, 1.0), p)) * smoothstep(hit - 0.03, hit, p));
	} else if (nt_part == 1) {
		float q = progress.y;
		// How far this point is along its bar of ten pieces. A new bar starts at every joint, after five rows.
		float along = (mod(row - 5.0, 10.0) + 0.5 - vertex.z / 0.84) / 10.0;
		there = nt_between(0.0, 0.35, nt_between(NT_RAIL_APPEARS, 0.30, q) - along * 0.65);
		float glide = 1.0 - smoothstep(NT_RAIL_APPEARS, NT_RAIL_FALLS + 0.05, q);
		// The end near the train touches down first. Mixing the heights of both ends keeps the bar straight.
		float height = mix(nt_bar_height(NT_RAIL_LANDS - 0.05, q), nt_bar_height(NT_RAIL_LANDS, q), along);
		move = vec3(glide * 2.6, height, glide * 1.2);
		heat = 1.0 - smoothstep(0.26, 0.52, q);
	} else if (nt_part == 2) {
		// The bars and bolts of a joint come from above when the rails lie still, and close around them.
		float close = nt_between(0.80, 0.9, p);
		close *= close;
		there = nt_between(0.72, 0.8, p);
		move.y = (1.0 - close) * 0.35;
		heat = 0.5 * (1.0 - smoothstep(0.88, 0.98, p));
	} else if (nt_part == 3) {
		// The rod slides in under the place of the rails from the outside.
		there = nt_between(0.38, 0.46, p);
		move.x = 1.4 * (1.0 - smoothstep(0.40, 0.54, p));
		heat = 1.0 - smoothstep(0.46, 0.6, p);
	} else if (loose.x < 0.5) {
		there = nt_between(0.0, 0.16, p);
		vertex.y -= 0.12 * (1.0 - smoothstep(0.0, 0.18, p));
		heat = 0.6 * (1.0 - smoothstep(0.1, 0.24, p));
	} else {
		// Stones drop in one by one.
		float start = 0.04 + loose.y * 0.14;
		float fall = nt_between(start, start + 0.09, p);
		there = nt_between(start, start + 0.03, p);
		move.y = (1.0 - fall * fall) * 0.8 + 0.06 * nt_bounce(nt_between(start + 0.09, start + 0.13, p));
		heat = 0.6 * (1.0 - fall);
	}
	vec3 away = normalize(to_world[0]) * mark.z;
	vec3 ahead = normalize(cross(vec3(0.0, 1.0, 0.0), to_world[0])) * -1.0;
	move = away * move.x + vec3(0.0, move.y, 0.0) + ahead * move.z;
	if (there <= 0.0) {
		// All corners in one place draw nothing.
		vertex = vec3(0.0);
		move = vec3(0.0);
	}
}

/** Soft spots, a few centimeters wide. */
float nt_spots(vec3 at) {
	vec2 q = vec2(at.z + at.x * 0.7, at.y * 1.4 + at.x * 0.6) * 9.0;
	vec2 i = floor(q);
	vec2 f = fract(q);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(nt_random(i), nt_random(i + vec2(1.0, 0.0)), f.x), mix(nt_random(i + vec2(0.0, 1.0)), nt_random(i + vec2(1.0, 1.0)), f.x), f.y);
}

#define NT_BUILD_VERTEX { vec3 nt_move; vec3 nt_point = VERTEX; vec3 nt_place; float nt_now; float nt_glow; mat3 nt_world = mat3(MODEL_MATRIX); nt_build(INSTANCE_CUSTOM, CUSTOM0, nt_world, nt_point, nt_move, nt_now, nt_glow, nt_place); VERTEX = nt_point + inverse(nt_world) * nt_move; nt_there = nt_now; nt_heat = nt_glow; nt_at = nt_place; }
#define NT_BUILD_FRAGMENT { float nt_left = nt_there * 1.02 - nt_spots(nt_at); if (nt_there < 0.999 && nt_left < 0.0) { discard; } float nt_edge = nt_there < 0.999 ? 1.0 - smoothstep(0.0, 0.18, nt_left) : 0.0; EMISSION += nt_light_color * nt_light_strength * (nt_edge * 1.6 + nt_heat * 0.3); }
