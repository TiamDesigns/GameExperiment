shader_type sky;
// A backdrop painted in screen space, because the camera looks down and rarely sees a real horizon.
uniform vec4 top : source_color = vec4(0.05, 0.15, 0.32, 1.0);
uniform vec4 low : source_color = vec4(0.16, 0.30, 0.36, 1.0);
uniform float stars : hint_range(0.0, 1.0) = 0.0;
/** Poster light rays. */
uniform float rays : hint_range(0.0, 1.0) = 0.0;
/** Pen hatching. */
uniform float hatch : hint_range(0.0, 1.0) = 0.0;
/** Soft banks of cloud. */
uniform float cloud : hint_range(0.0, 1.0) = 0.0;
uniform vec4 cloud_color : source_color = vec4(0.3, 0.4, 0.5, 1.0);
#include "res://train_look/shaders/nt_noise.gdshaderinc"
void sky() {
	vec2 p = SCREEN_UV * vec2(1.333, 1.0);
	vec3 c = mix(top.rgb, low.rgb, smoothstep(0.0, 0.42, p.y + (fbm(p * 5.0) - 0.5) * 0.12 * cloud));
	c = mix(c, cloud_color.rgb, cloud * smoothstep(0.48, 0.72, fbm(p * vec2(3.0, 8.0) + 3.0)) * 0.6);
	vec2 g = p * 70.0;
	float r = nh(floor(g));
	c += stars * step(0.985, r) * smoothstep(0.16, 0.05, length(fract(g) - 0.5)) * 0.8;
	float angle = atan(p.y + 0.35, p.x - 1.75);
	c = mix(c, c * 1.9 + 0.012, rays * step(0.55, fract(angle * 7.0)) * smoothstep(0.55, 0.0, p.y));
	// Short broken strokes in patches. Each patch leans its own way.
	float lean = 0.5;
	vec2 pen = mat2(vec2(cos(lean), sin(lean)), vec2(-sin(lean), cos(lean))) * p;
	float line = abs(fract(pen.x * 120.0 + fbm(p * 14.0) * 2.0) - 0.5) * 2.0;
	c += hatch * 0.035 * (1.0 - smoothstep(0.08, 0.30, line)) * smoothstep(0.42, 0.60, fbm(pen * vec2(30.0, 7.0)));
	COLOR = c;
}
