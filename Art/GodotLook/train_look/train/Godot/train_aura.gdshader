shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The spirit aura under the train. It only adds light, so it never darkens the ground.

uniform sampler2D aura_texture : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
// A higher value makes the glow brighter. 0 turns it off.
uniform float strength : hint_range(0.0, 4.0) = 1.0;
// Texture lengths per second. One length is 16.8 m. A higher value streams back faster.
uniform float stream_speed = 0.06;

void fragment() {
	vec4 aura = texture(aura_texture, UV + vec2(TIME * stream_speed, 0.0));
	ALBEDO = aura.rgb * aura.a * strength;
}
