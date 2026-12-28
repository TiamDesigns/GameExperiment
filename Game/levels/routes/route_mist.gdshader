shader_type canvas_item;
// Drifting mist over every part of the route map that nobody has seen. It leaves the black fog alone.

uniform sampler2D seen_map : filter_linear, repeat_disable;
uniform sampler2D noise_map : filter_linear, repeat_enable;
uniform vec2 region_size = vec2(1600.0, 1000.0);
uniform float fog_x = -200.0;
uniform vec4 mist : source_color = vec4(0.62, 0.70, 0.80, 1.0);

void fragment() {
	vec2 at = UV * region_size;
	float slow = texture(noise_map, at / 620.0 + vec2(TIME * 0.004, TIME * 0.0016)).r;
	float quick = texture(noise_map, at / 240.0 - vec2(TIME * 0.007, -TIME * 0.003)).r;
	float seen = texture(seen_map, UV + (vec2(slow, quick) - 0.5) * 0.02).r;
	float hidden = 1.0 - smoothstep(0.25, 0.75, seen);
	float thick = 0.42 + 0.55 * smoothstep(0.3, 0.75, slow * 0.6 + quick * 0.4);
	float clear_of_fog = smoothstep(-20.0, 60.0, at.x - fog_x);
	COLOR = vec4(mist.rgb * (0.72 + 0.4 * quick), hidden * thick * 0.8 * clear_of_fog);
}
