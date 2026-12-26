shader_type spatial;
// Thin ink line around the outside of each object, and nowhere else. No lines on corners, beams or bricks inside it.
// Put it on a 2 x 2 quad under the camera. It runs before smoke and glow effects, so they stay unlined.
// Every model under an nt_look.gd node writes its own number into ROUGHNESS (0.55 to 1.0). A line needs two different numbers and a gap in depth.
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;
uniform vec4 ink_color : source_color = vec4(0.075, 0.05, 0.07, 1.0);
/** Line width in pixels at 1080p. Higher is thicker. */
uniform float outline_px : hint_range(0.0, 6.0) = 1.3;
/** How far behind an object the next surface must be, in metres, before it gets a line. */
uniform float step_metres : hint_range(0.01, 1.0) = 0.10;
/** Lines are full strength up to this distance in metres, then fade. */
uniform float fade_start = 70.0;
uniform float fade_end = 240.0;

void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }

vec3 vpos(vec2 uv, mat4 ip) {
	// The sky has depth 0, which would put it infinitely far away.
	float d = max(textureLod(depth_tex, uv, 0.0).r, 0.00001);
	vec4 v = ip * vec4(uv * 2.0 - 1.0, d, 1.0);
	return v.xyz / v.w;
}

void fragment() {
	vec2 px = VIEWPORT_SIZE.y / 1080.0 / VIEWPORT_SIZE * outline_px;
	vec3 p = vpos(SCREEN_UV, INV_PROJECTION_MATRIX);
	vec4 nr = textureLod(normal_tex, SCREEN_UV, 0.0);
	vec3 n = normalize(nr.xyz * 2.0 - 1.0);
	float line = 0.0;
	for (int i = 0; i < 12; i++) {
		float a = float(i) * 0.5235988;
		vec2 uo = SCREEN_UV + vec2(cos(a), sin(a)) * px;
		vec3 q = vpos(uo, INV_PROJECTION_MATRIX);
		vec4 mr = textureLod(normal_tex, uo, 0.0);
		// The line sits just outside the nearer object, so thin rails and posts keep their own color.
		if (q.z <= p.z || mr.a < 0.52 || abs(mr.a - nr.a) < 0.006) { continue; }
		vec3 m = normalize(mr.xyz * 2.0 - 1.0);
		// Distance to each other's plane is zero where a wall meets the ground, so there is no line along its foot.
		float gap = min(abs(dot(n, q - p)), abs(dot(m, p - q)));
		// The sky has no surface direction.
		if (p.z < -1000.0) { gap = 1000.0; }
		float thr = step_metres * clamp(-q.z / 30.0, 0.6, 6.0);
		// Far things get fainter lines, so small wheels and railings do not fill up with ink.
		line += smoothstep(thr, thr * 2.0, gap) * clamp(50.0 / -q.z, 0.3, 1.0) * (1.0 - smoothstep(fade_start, fade_end, -q.z));
	}
	ALBEDO = ink_color.rgb;
	ALPHA = smoothstep(0.0, 2.5, line) * ink_color.a;
}
