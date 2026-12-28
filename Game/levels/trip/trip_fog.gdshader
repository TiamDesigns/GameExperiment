shader_type spatial;
// One puff of the black fog. It is thick in the middle and fades out at its rim, so many puffs melt into one bank.
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
/** Higher makes thicker, darker fog. */
uniform float thickness : hint_range(0.0, 1.0) = 0.75;
/** Higher gives the puffs a softer rim. */
uniform float softness : hint_range(0.5, 6.0) = 2.2;
/** Higher makes the bank taller. */
uniform float height : hint_range(0.5, 4.0) = 1.8;

void vertex() {
	VERTEX.y *= height;
}

void fragment() {
	// The puffs' colors are written as they look on screen.
	ALBEDO = pow(COLOR.rgb, vec3(2.2));
	ALPHA = thickness * pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), softness);
}
