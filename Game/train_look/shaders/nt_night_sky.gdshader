shader_type sky;
// Deep blue night with small stars and slow painted cloud banks.
#include "nt_noise.gdshaderinc"
uniform vec4 zenith : source_color = vec4(0.075, 0.135, 0.27, 1.0);
uniform vec4 horizon : source_color = vec4(0.16, 0.26, 0.40, 1.0);
uniform vec4 cloud : source_color = vec4(0.24, 0.33, 0.47, 1.0);
void sky() {
	float h = clamp(EYEDIR.y + 0.30, 0.0, 1.0); // The picture's camera looks down, so its sky starts below the true horizon.
	vec3 c = mix(horizon.rgb, zenith.rgb, smoothstep(0.0, 0.30, h));
	vec2 uv = vec2(atan(EYEDIR.x, -EYEDIR.z) * 6.0, EYEDIR.y * 16.0);
	float f = fbm(uv * vec2(0.7, 1.3) + vec2(TIME * 0.004, 0.0) + fbm(uv) * 0.7);
	c = mix(c, cloud.rgb, smoothstep(0.46, 0.56, f) * 0.55);
	c = mix(c, cloud.rgb * 1.25, smoothstep(0.56, 0.62, f) * 0.45);
	vec2 s = vec2(atan(EYEDIR.x, -EYEDIR.z), asin(EYEDIR.y)) * 90.0; vec2 i = floor(s);
	float r = nh(i); vec2 o = vec2(nh(i + 5.0), nh(i + 9.0)) * 0.7 + 0.15;
	float st = smoothstep(0.10, 0.02, length(fract(s) - o)) * step(0.82, r) * (1.0 - smoothstep(0.48, 0.58, f));
	COLOR = c + st * vec3(0.7, 0.8, 0.95) * mix(0.3, 1.0, nh(i + 2.0));
}
