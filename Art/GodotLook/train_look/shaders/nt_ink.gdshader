shader_type spatial;
// Ink lines, drawn over the whole screen from depth and surface direction.
// Put it on a 2 x 2 quad under the camera. It runs before smoke and glow effects, so they stay unlined.
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;
uniform vec4 ink_color : source_color = vec4(0.075, 0.05, 0.07, 1.0);
/** Line width in pixels at 1080p, for the outside edge of things. */
uniform float outline_px : hint_range(0.0, 6.0) = 2.6;
/** Line width in pixels at 1080p, for corners inside a thing. */
uniform float crease_px : hint_range(0.0, 6.0) = 1.3;
/** How far apart two surfaces must be, in metres, before a line is drawn between them. */
uniform float step_metres : hint_range(0.01, 1.0) = 0.045;
/** Lines are full strength up to this distance, then fade. */
uniform float fade_start = 70.0;
uniform float fade_end = 240.0;

void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }

vec3 vpos(vec2 uv, mat4 ip) {
	float d = textureLod(depth_tex, uv, 0.0).r;
	vec4 v = ip * vec4(uv * 2.0 - 1.0, d, 1.0);
	return v.xyz / v.w;
}

void fragment() {
	float k = VIEWPORT_SIZE.y / 1080.0;
		vec3 p = vpos(SCREEN_UV, INV_PROJECTION_MATRIX);
	vec4 nr = textureLod(normal_tex, SCREEN_UV, 0.0);
	vec3 n = normalize(nr.xyz * 2.0 - 1.0);
	float z = -p.z;
	// Far things get thinner lines, so small parts do not fill up with ink.
	vec2 px = k / VIEWPORT_SIZE * clamp(46.0 / max(z, 1.0), 0.5, 1.25);
	float outl = 0.0;
	float cre = 0.0;
	float thr = step_metres * clamp(z / 30.0, 0.6, 6.0);
	bool leaf = nr.a < 0.75;
	for (int i = 0; i < 12; i++) {
		float a = float(i) * 0.5235988;
		vec2 dir = vec2(cos(a), sin(a));
		for (int r = 0; r < 2; r++) {
			float w = r == 0 ? 0.5 : 1.0;
			vec2 uo = SCREEN_UV + dir * px * outline_px * 0.5 * w;
			vec3 q = vpos(uo, INV_PROJECTION_MATRIX);
			vec4 mr = textureLod(normal_tex, uo, 0.0);
			vec3 m = normalize(mr.xyz * 2.0 - 1.0);
			// Distance to each other's plane is zero on flat ground, however steep the view.
			float gap = max(abs(dot(n, q - p)), 0.0);
			float gap2 = max(abs(dot(m, p - q)), 0.0);
			float g = min(max(gap, 0.0), max(gap2, 0.0));
			bool both_leaf = leaf && mr.a < 0.75;
			// Grass (roughness near 0.2) is never outlined.
			outl += smoothstep(thr, thr * 2.0, both_leaf ? g * 0.22 : g) * step(0.35, min(nr.a, mr.a));
			vec2 uc = SCREEN_UV + dir * px * crease_px * 0.5 * w;
			vec4 cr = textureLod(normal_tex, uc, 0.0);
			vec3 c = normalize(cr.xyz * 2.0 - 1.0);
			if (!leaf && cr.a >= 0.75) { cre += smoothstep(0.22, 0.42, 1.0 - dot(n, c)); }
		}
	}
	float e = max(smoothstep(1.0, 7.0, outl), smoothstep(1.0, 8.0, cre) * 0.8);
	ALBEDO = ink_color.rgb;
	ALPHA = e * ink_color.a * (1.0 - smoothstep(fade_start, fade_end, z));
}
