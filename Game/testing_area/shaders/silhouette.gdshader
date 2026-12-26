shader_type spatial;
// Draws the hero in one flat color, only where scenery is in front.
render_mode unshaded, depth_test_disabled, shadows_disabled, fog_disabled, cull_back;

uniform sampler2D depth_map : hint_depth_texture, filter_nearest;
uniform vec4 color : source_color = vec4(1.0, 0.82, 0.45, 1.0);
uniform float strength = 0.0;           // 0 off, 1 solid.
uniform float gap = 1.2;                // Meters the scenery must be in front, so the hero never covers itself.
uniform bool stripes = false;

void fragment() {
	vec4 scene = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_map, SCREEN_UV).r, 1.0);
	if (strength <= 0.0 || scene.z / scene.w < VERTEX.z + gap) discard;
	if (stripes && mod(FRAGCOORD.x + FRAGCOORD.y, 8.0) > 4.0) discard;
	ALBEDO = color.rgb;
	ALPHA = strength;
}
