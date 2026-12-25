// Where the night town has bare ground. Shared by the ground and the grass tufts, so both agree.
#include "nt_noise.gdshaderinc"
float path(vec2 p, vec2 a, vec2 b, float w) {
	vec2 d = b - a; float t = clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0);
	return length(p - a - d * t) - w;
}

/** Metres from bare ground into grass. Negative is bare. p is the position on the ground (x, z). */
float nt_grass_distance(vec2 p, float rail_x, float strip) {
	float d = abs(p.x - rail_x) - strip;
	// Worn paths join the houses to the line.
	d = min(d, path(p, vec2(8.0, 3.2), vec2(26.0, -1.5), 1.6));
	d = min(d, path(p, vec2(14.0, 3.0), vec2(16.0, 12.0), 0.8));
	d = min(d, path(p, vec2(-8.0, -2.4), vec2(-44.0, 0.0), 1.9));
	d = min(d, path(p, vec2(-8.0, -9.0), vec2(-13.0, -9.0), 2.0));
	d = min(d, path(p, vec2(-12.0, 0.0), vec2(-14.0, 26.0), 1.8));
	d += (fbm(p * 0.35) - 0.5) * 6.0 + (fbm(p * 1.6) - 0.5) * 1.6;
	return d;
}
