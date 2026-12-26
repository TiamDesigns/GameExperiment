shader_type spatial;
// Painted ground: sand by day, or a dirt track through dark grass at night. Position is in metres, so it never needs UVs.
render_mode diffuse_burley;
#include "nt_light.gdshaderinc"
#include "nt_town_paths.gdshaderinc"
uniform vec4 base : source_color = vec4(0.80, 0.63, 0.39, 1.0);
uniform vec4 light_stroke : source_color = vec4(0.87, 0.71, 0.47, 1.0);
uniform vec4 dark_stroke : source_color = vec4(0.70, 0.50, 0.29, 1.0);
uniform vec4 speck : source_color = vec4(0.50, 0.34, 0.20, 1.0);
/** Higher covers more of the ground in grass. 0 is bare sand. */
uniform float grass : hint_range(0.0, 1.0) = 0.0;
uniform vec4 grass_dark : source_color = vec4(0.16, 0.17, 0.10, 1.0);
uniform vec4 grass_light : source_color = vec4(0.33, 0.33, 0.17, 1.0);
/** Half width in metres of the bare strip along the railway. */
uniform float strip = 9.0;
uniform float rail_x = 0.0;
uniform vec4 sett_dark : source_color = vec4(0.27, 0.26, 0.28, 1.0);
uniform vec4 sett_light : source_color = vec4(0.45, 0.42, 0.41, 1.0);
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 p = wp.xz;
	// Long wind-blown strokes, bent so they do not look ruled.
	vec2 w = p + 6.0 * vec2(fbm(p * 0.045), fbm(p * 0.045 + 31.0));
	float broad = fbm(w * vec2(0.045, 0.030));
	float mid = fbm(w * vec2(0.20, 0.09) + 9.0);
	float fine = fbm(w * vec2(1.1, 0.5) + 3.0);
	vec3 c = base.rgb;
	c = mix(c, light_stroke.rgb, smoothstep(0.50, 0.66, broad * 0.85 + mid * 0.15) * 0.8);
	c = mix(c, dark_stroke.rgb, smoothstep(0.50, 0.40, broad * 0.8 + mid * 0.2) * 0.65);
	c = mix(c, dark_stroke.rgb, smoothstep(0.60, 0.72, mid) * 0.12);
	c *= mix(0.965, 1.035, smoothstep(0.35, 0.65, fine));
	// Coal dust and churned ground along the line.
	float worn = smoothstep(11.0, 5.0, abs(p.x - rail_x) + (fbm(p * vec2(0.5, 0.12)) - 0.5) * 9.0);
	c = mix(c, dark_stroke.rgb * 0.92, worn * 0.45);
	// Small stones and grains, fewer far away.
	float cam = length(wp - CAMERA_POSITION_WORLD);
	float gfade = 1.0 - smoothstep(40.0, 90.0, cam);
	vec2 sp = p * 3.2; vec2 id = floor(sp); vec2 f = fract(sp) - 0.5;
	float r = nh(id); vec2 o = (vec2(nh(id + 7.0), nh(id + 13.0)) - 0.5) * 0.6;
	float dense = smoothstep(0.45, 0.70, fbm(p * 0.12 + 50.0));
	float dotm = smoothstep(0.02, 0.0, length((f - o) * vec2(1.0, 1.5)) - 0.05 - 0.10 * nh(id + 3.0)) * step(0.80 - 0.18 * dense, r);
	c = mix(c, speck.rgb, dotm * 0.55 * gfade);
	float g = 0.0;
	if (grass > 0.0) {
		float d = nt_grass_distance(p, rail_x, strip);
		g = smoothstep(0.4, 1.4, d) * grass;
		float blade = fbm(p * vec2(5.0, 1.8) + fbm(p) * 3.0);
		float clump = fbm(p * 0.6 + 80.0);
		vec3 gc = mix(grass_dark.rgb, grass_light.rgb, smoothstep(0.38, 0.62, clump * 0.6 + blade * 0.4));
		c = mix(c, gc, g);
		c *= 1.0 - 0.35 * smoothstep(0.5, 0.0, abs(d - 0.7)) * grass;
	}
	if (nt_path_count > 0) {
		// Worn stone setts. Each has its own shade, and they break up into dirt at the edges.
		float edge = nt_paving_distance(p) + (fbm(p * 0.8) - 0.5) * 1.6;
		vec2 b = (p + (vec2(fbm(p * 0.5), fbm(p * 0.5 + 17.0)) - 0.5) * 0.5) / vec2(0.78, 0.52);
		b.x += 0.5 * mod(floor(b.y), 2.0) + 0.2 * nh(vec2(floor(b.y), 3.0));
		vec2 cell = floor(b); vec2 in_cell = abs(fract(b) - 0.5);
		float shade = nh(cell);
		float joint = max(smoothstep(0.40, 0.47, in_cell.x), smoothstep(0.36, 0.45, in_cell.y));
		vec3 stone = mix(sett_dark.rgb, sett_light.rgb, shade * 0.7 + 0.3 * smoothstep(0.35, 0.65, fine));
		stone = mix(stone, sett_dark.rgb * 0.45, joint * 0.75 * (1.0 - smoothstep(45.0, 110.0, cam)));
		float laid = smoothstep(0.35, -0.35, edge + (shade - 0.5) * 1.2);
		c = mix(c, stone * mix(0.86, 1.1, smoothstep(0.38, 0.62, broad)), laid);
	}
	ALBEDO = c;
	ROUGHNESS = 0.5;
	SPECULAR = 0.0;
}

void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += lc * smoothstep(0.25, 0.75, ATTENUATION) * n; }
	else { DIFFUSE_LIGHT += lc * ATTENUATION * smoothstep(0.0, 0.3, n); }
}
