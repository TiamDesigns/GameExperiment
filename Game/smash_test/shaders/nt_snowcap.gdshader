shader_type spatial;
// Snow lying on top of any model. Set it as a mesh's material overlay.
render_mode diffuse_burley, depth_draw_never;
#include "res://train_look/shaders/nt_light.gdshaderinc"
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform vec4 snow : source_color = vec4(0.80, 0.87, 0.97, 1.0);
/** Higher covers steeper slopes too. */
uniform float cover : hint_range(0.0, 1.0) = 0.5;
varying vec3 wp;
varying vec3 up;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	float lie = up.y + (fbm(wp.xz * 1.6 + wp.y) - 0.5) * 0.55;
	ALBEDO = snow.rgb;
	ALPHA = smoothstep(0.95 - cover, 1.03 - cover, lie);
	ROUGHNESS = 0.5;
	SPECULAR = 0.0;
}
void light() { DIFFUSE_LIGHT += LIGHT_COLOR / PI * ATTENUATION * nt_steps(clamp(dot(NORMAL, LIGHT), 0.0, 1.0), 0.0); }
