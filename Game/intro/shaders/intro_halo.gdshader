shader_type spatial;
// The soft light in the air around a lamp or fire. It always faces the camera.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec4 glow_color : source_color = vec4(1.0, 0.45, 0.16, 1.0);
uniform float energy : hint_range(0.0, 4.0) = 0.4;
/** Metres from the camera at which the halo starts to go away. 0 keeps it. */
uniform float fade_distance = 0.0;
varying float far;
void vertex() {
	vec3 at = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0)).xyz;
	far = fade_distance > 0.0 ? smoothstep(fade_distance * 0.4, fade_distance * 1.6, -at.z) : 1.0;
	POSITION = PROJECTION_MATRIX * vec4(at + vec3(VERTEX.xy * length(MODEL_MATRIX[0].xyz), 0.0), 1.0);
}
void fragment() {
	float d = clamp(1.0 - length(UV - 0.5) * 2.0, 0.0, 1.0);
	ALBEDO = glow_color.rgb * energy * far * d * d * d * (0.94 + 0.06 * sin(TIME * 6.0));
}
