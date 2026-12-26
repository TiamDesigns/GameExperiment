// Where the night town has bare ground. Shared by the ground and the grass tufts, so both agree.
#include "nt_noise.gdshaderinc"
float path(vec2 p, vec2 a, vec2 b, float w) {
	vec2 d = b - a; float t = clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0);
	return length(p - a - d * t) - w;
}

/** Streets of a planned town: x and z of both ends. */
uniform vec4 nt_paths[32];
/** Half width in metres, then 1 for paved or 0 for dirt. */
uniform vec4 nt_path_info[32];
/** How many streets are used. 0 keeps the first night town's dirt paths. */
uniform int nt_path_count = 0;
/** Metres outside the paving. Negative is on it. */
float nt_paving_distance(vec2 p) {
	float d = 1000.0;
	for (int i = 0; i < nt_path_count; i++) { if (nt_path_info[i].y > 0.5) { d = min(d, path(p, nt_paths[i].xy, nt_paths[i].zw, nt_path_info[i].x)); } }
	return d;
}

/** Metres from bare ground into grass. Negative is bare. p is the position on the ground (x, z). */
float nt_grass_distance(vec2 p, float rail_x, float strip) {
	float d = abs(p.x - rail_x) - strip;
	if (nt_path_count > 0) {
		// A planned town: bare or paved streets come from the scene instead of the list below.
		float ragged = (fbm(p * 0.35) - 0.5) * 3.0 + (fbm(p * 1.6) - 0.5) * 1.2;
		d += ragged;
		for (int i = 0; i < nt_path_count; i++) { d = min(d, path(p, nt_paths[i].xy, nt_paths[i].zw, nt_path_info[i].x) + ragged * mix(0.7, 0.2, nt_path_info[i].y)); }
		return d;
	}
	// Worn paths join the houses to the line.
	d = min(d, path(p, vec2(8.0, 3.2), vec2(26.0, -1.5), 1.6));
	d = min(d, path(p, vec2(14.0, 3.0), vec2(16.0, 12.0), 0.8));
	d = min(d, path(p, vec2(-8.0, -2.4), vec2(-44.0, 0.0), 1.9));
	d = min(d, path(p, vec2(-8.0, -9.0), vec2(-13.0, -9.0), 2.0));
	d = min(d, path(p, vec2(-12.0, 0.0), vec2(-14.0, 26.0), 1.8));
	d += (fbm(p * 0.35) - 0.5) * 6.0 + (fbm(p * 1.6) - 0.5) * 1.6;
	return d;
}
