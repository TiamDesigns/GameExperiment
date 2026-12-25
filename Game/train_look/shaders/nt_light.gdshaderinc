// Shared cel light for The Night Train. Include it in any spatial shader and call nt_light() from light().
// Shadows keep a tint instead of going black, and light falls in three painted steps.
global uniform vec4 nt_shadow_tint;
global uniform float nt_band_soft;

float nt_band(float x, float a, float b, float s) {
	float m = (a + b) * 0.5;
	float h = max((b - a) * 0.5 * s, 0.004);
	return smoothstep(m - h, m + h, x);
}

/** x: how much light reaches the point, 0 to 1. jitter: paint strokes that roughen the light edge. */
float nt_steps(float x, float jitter) {
	float j = x > 0.02 ? x + jitter : 0.0;
	return 0.55 * nt_band(j, 0.06, 0.14, nt_band_soft)
		+ 0.32 * nt_band(j, 0.46, 0.56, nt_band_soft)
		+ 0.13 * nt_band(j, 0.84, 0.92, nt_band_soft);
}
