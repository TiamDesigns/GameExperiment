shader_type spatial;
// Draws the back of the model a little larger, so a dark line shows around it.
// The line keeps its width in pixels at any distance.
render_mode unshaded, cull_front, shadows_disabled;

uniform float width_pixels = 2.0;
uniform vec3 line_color : source_color = vec3(0.102, 0.071, 0.125);

void vertex() {
	vec4 clip = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 view_normal = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
	vec2 out_direction = normalize((PROJECTION_MATRIX * vec4(view_normal, 0.0)).xy + vec2(0.00001));
	clip.xy += out_direction * width_pixels * 2.0 / VIEWPORT_SIZE * clip.w;
	POSITION = clip;
}

void fragment() {
	ALBEDO = line_color;
}
