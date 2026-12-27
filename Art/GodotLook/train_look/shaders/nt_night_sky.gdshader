shader_type sky;
// Deep blue night with small stars and slow painted cloud banks.
#include "nt_noise.gdshaderinc"
uniform vec4 zenith : source_color = vec4(0.075, 0.135, 0.27, 1.0);
uniform vec4 horizon : source_color = vec4(0.16, 0.26, 0.40, 1.0);
uniform vec4 cloud : source_color = vec4(0.24, 0.33, 0.47, 1.0);
// How cloudy the sky is in a direction. The angle runs from -PI to PI.
float cloudiness(float angle, float up) {
	vec2 uv = vec2(angle * 6.0, up * 16.0);
	return fbm(uv * vec2(0.7, 1.3) + vec2(TIME * 0.004, 0.0) + fbm(uv) * 0.7);
}

void sky() {
	float h = clamp(EYEDIR.y + 0.30, 0.0, 1.0); // The picture's camera looks down, so its sky starts below the true horizon.
	vec3 c = mix(horizon.rgb, zenith.rgb, smoothstep(0.0, 0.30, h));
	float angle = atan(EYEDIR.x, -EYEDIR.z);
	float f = cloudiness(angle, EYEDIR.y);
	// The clouds fade into their other end where the angle jumps from PI to -PI, so no line shows behind the viewer.
	float turn = smoothstep(PI - 0.7, PI, angle);
	if (turn > 0.0) f = mix(f, cloudiness(angle - TAU, EYEDIR.y), turn);
	c = mix(c, cloud.rgb, smoothstep(0.46, 0.56, f) * 0.55);
	c = mix(c, cloud.rgb * 1.25, smoothstep(0.56, 0.62, f) * 0.45);
	// 565 stars' places fit exactly around the horizon.
	vec2 s = vec2(angle / TAU * 565.0, asin(EYEDIR.y) * 90.0); vec2 i = floor(s); i.x = mod(i.x, 565.0);
	float r = nh(i); vec2 o = vec2(nh(i + 5.0), nh(i + 9.0)) * 0.7 + 0.15;
	float st = smoothstep(0.10, 0.02, length(fract(s) - o)) * step(0.82, r) * (1.0 - smoothstep(0.48, 0.58, f));
	COLOR = c + st * vec3(0.7, 0.8, 0.95) * mix(0.3, 1.0, nh(i + 2.0));
}
