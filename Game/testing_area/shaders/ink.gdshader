shader_type spatial;
// The ink outline: the model again, pushed outward by a fixed number of pixels and drawn inside out.
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
#include "see_through.gdshaderinc"

uniform float width_px = 2.0;           // At 1080p. It scales with the window.
uniform vec3 ink : source_color = vec3(0.102, 0.071, 0.125);
uniform bool is_scenery = true;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 packed = UV2 * 2.0 - 1.0;
	vec3 direction = vec3(packed, 1.0 - abs(packed.x) - abs(packed.y));
	float under = clamp(-direction.z, 0.0, 1.0);
	direction.xy -= sign(direction.xy) * under;
	vec4 clip = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 view_direction = normalize(MODELVIEW_NORMAL_MATRIX * normalize(direction));
	vec2 push = (PROJECTION_MATRIX * vec4(view_direction, 0.0)).xy * VIEWPORT_SIZE;
	push = push / max(length(push), 0.0001);
	clip.xy += push * width_px * (VIEWPORT_SIZE.y / 1080.0) * 2.0 / VIEWPORT_SIZE * clip.w;
	POSITION = clip;
}

void fragment() {
	if (width_px < 0.05) discard;
	if (is_scenery) {
		float solid = solidness(world, VERTEX.z, SCREEN_UV, VIEWPORT_SIZE, VIEW_MATRIX, PROJECTION_MATRIX);
		if (solid < 1.0 && solid <= dither_step(FRAGCOORD.xy)) discard;
	}
	ALBEDO = ink;
}
