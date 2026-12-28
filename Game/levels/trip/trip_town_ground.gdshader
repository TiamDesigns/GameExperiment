shader_type spatial;
// A copy of train_look/shaders/nt_ground.gdshader for a town that is not in the middle of the world. Positions are the town's own.
// Painted ground: sand by day, or a dirt track through dark grass at night. Position is in metres, so it never needs UVs.
render_mode diffuse_burley;
#include "res://train_look/shaders/nt_light.gdshaderinc"
#include "res://train_look/shaders/nt_town_paths.gdshaderinc"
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
/** Lower takes painted strokes, specks and paving joints out of the ground. 0 leaves plain, even colors. */
uniform float detail : hint_range(0.0, 1.0) = 1.0;
/** How thick the grass grows, 0 to 1, made by build_town.gd. Thick grass stands on darker ground. */
uniform sampler2D meadow : filter_linear, repeat_disable, hint_default_black;
/** Corner and size in metres of the area the meadow picture covers. A size of 0 leaves it out. */
uniform vec4 meadow_area = vec4(0.0);
/** The region's own ground. The town's ground fades into it at the edge. */
uniform vec4 land : source_color = vec4(0.26, 0.34, 0.22, 1.0);
/** The edges of the town's ground in the game's directions: lowest x and z, highest x and z. */
uniform vec4 area = vec4(-120.0, -100.0, 45.0, 45.0);
/** Higher starts the fade further inside the town, in metres. */
uniform float fade = 22.0;
varying vec3 wp;
varying vec3 world;
void vertex() { wp = VERTEX; world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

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
	float cam = length(world - CAMERA_POSITION_WORLD);
	float gfade = 1.0 - smoothstep(40.0, 90.0, cam);
	vec2 sp = p * 3.2; vec2 id = floor(sp); vec2 f = fract(sp) - 0.5;
	float r = nh(id); vec2 o = (vec2(nh(id + 7.0), nh(id + 13.0)) - 0.5) * 0.6;
	float dense = smoothstep(0.45, 0.70, fbm(p * 0.12 + 50.0));
	float dotm = smoothstep(0.02, 0.0, length((f - o) * vec2(1.0, 1.5)) - 0.05 - 0.10 * nh(id + 3.0)) * step(0.80 - 0.18 * dense, r);
	c = mix(c, speck.rgb, dotm * 0.55 * gfade);
	c = mix(base.rgb, c, detail);
	float g = 0.0;
	if (grass > 0.0) {
		float d = nt_grass_distance(p, rail_x, strip);
		g = smoothstep(0.4, 1.4, d) * grass;
		float blade = fbm(p * vec2(5.0, 1.8) + fbm(p) * 3.0);
		float clump = fbm(p * 0.6 + 80.0);
		vec3 gc = mix(grass_dark.rgb, grass_light.rgb, mix(0.5, smoothstep(0.38, 0.62, clump * 0.6 + blade * 0.4), detail));
		if (meadow_area.z > 0.0) {
			vec2 at = (p - meadow_area.xy) / meadow_area.zw;
			gc = mix(gc, mix(grass_light.rgb, grass_dark.rgb, textureLod(meadow, at, 0.0).r), 0.9);
			// Hilltops catch a little more light, so gentle rises can be seen from high above.
			gc *= mix(0.88, 1.18, smoothstep(0.0, 4.5, wp.y));
		}
		c = mix(c, gc, g);
		c *= 1.0 - 0.35 * smoothstep(0.5, 0.0, abs(d - 0.7)) * grass * detail;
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
		stone = mix(mix(sett_dark.rgb, sett_light.rgb, 0.45 + 0.12 * shade), stone, detail);
		stone = mix(stone, sett_dark.rgb * 0.45, joint * mix(0.32, 0.75, detail) * (1.0 - smoothstep(45.0, 110.0, cam)));
		float laid = smoothstep(0.35, -0.35, edge + (shade - 0.5) * 1.2);
		c = mix(c, stone * mix(1.0, mix(0.86, 1.1, smoothstep(0.38, 0.62, broad)), detail), laid);
	}
	vec2 at_land = vec2(-p.y, p.x);
	vec2 from_edge = min(at_land - area.xy, area.zw - at_land);
	float inside = min(from_edge.x, from_edge.y) + (broad - 0.5) * 16.0;
	c = mix(land.rgb * mix(0.89, 1.12, smoothstep(0.38, 0.64, broad * 0.7 + mid * 0.3)), c, smoothstep(2.0, fade, inside));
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
