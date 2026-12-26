// The ways to see a hero behind scenery. Shared by the paint and the ink outline, so both open together.
// Every value here is set by nt_test_look.gd.

uniform int see_mode = 0;               // 0 nothing, 1 round hole, 2 cut the top off, 3 fade the whole object.
uniform float see_open = 0.0;           // 0 closed to 1 open. It moves, so the view doesn't snap.
uniform vec3 hero_feet = vec3(0.0);
uniform vec3 hero_middle = vec3(0.0, 0.9, 0.0);
uniform float hole_radius = 0.16;       // Share of the screen's height.
uniform float hole_softness = 0.35;     // 0 hard edge, 1 soft all the way in.
uniform float cut_height = 1.2;         // Meters above the hero's feet.
uniform float cut_radius = 14.0;        // Meters around the hero.
uniform float left_over = 0.0;          // How much of the scenery stays visible, 0 to 1.
instance uniform float fade : hint_range(0.0, 1.0) = 0.0; // Only for mode 3, set on each object in the way.

float dither_step(vec2 pixel) {
	const float pattern[16] = float[](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);
	return (pattern[(int(pixel.y) % 4) * 4 + int(pixel.x) % 4] + 0.5) / 16.0;
}

// How solid the scenery is at this point: 1 solid, 0 gone.
float solidness(vec3 world, float view_z, vec2 screen_uv, vec2 screen_size, mat4 view, mat4 projection) {
	float gone = 0.0;
	if (see_mode == 1 && see_open > 0.0) {
		vec4 hero_view = view * vec4(hero_middle, 1.0);
		vec4 clip = projection * hero_view;
		vec2 away = (screen_uv - (clip.xy / clip.w * 0.5 + 0.5)) * vec2(screen_size.x / screen_size.y, 1.0);
		bool in_front = view_z > hero_view.z + 0.7 && world.y > hero_feet.y + 0.15;
		float radius = hole_radius * see_open;
		if (in_front) gone = 1.0 - smoothstep(radius * (1.0 - hole_softness) - 0.0001, radius, length(away));
	} else if (see_mode == 2 && see_open > 0.0) {
		float near_hero = 1.0 - smoothstep(cut_radius * 0.9, cut_radius, distance(world.xz, hero_feet.xz));
		if (world.y > hero_feet.y + cut_height) gone = see_open * near_hero;
	} else if (see_mode == 3) {
		gone = fade;
	}
	return 1.0 - gone * (1.0 - left_over);
}
