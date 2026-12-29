shader_type spatial;
// The great wall: courses of dark stone, sheets of ice frozen over them, and snow on every ledge.
// COLOR.r is how much ice covers a spot.
render_mode diffuse_burley;
#include "res://train_look/shaders/nt_light.gdshaderinc"
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform vec4 stone_dark : source_color = vec4(0.10, 0.115, 0.15, 1.0);
uniform vec4 stone_pale : source_color = vec4(0.27, 0.30, 0.37, 1.0);
uniform vec4 joint : source_color = vec4(0.045, 0.05, 0.075, 1.0);
uniform vec4 ice_dark : source_color = vec4(0.17, 0.235, 0.32, 1.0);
uniform vec4 ice_pale : source_color = vec4(0.50, 0.60, 0.70, 1.0);
uniform vec4 snow_color : source_color = vec4(0.60, 0.67, 0.77, 1.0);
/** Height in metres where the beacons light the stone. */
uniform float beacon_height = 232.0;
/** Metres between two beacons. */
uniform float beacon_gap = 80.0;
/** Inside, the blocks follow UV in metres, and there are no beacons and less ice. */
uniform bool is_inside = false;
varying vec3 wp;
varying vec3 wn;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
// Returns the shade of a block, and in y how close the spot is to a joint.
vec2 blocks(vec2 p, vec2 size) {
	float row = floor(p.y / size.y);
	p.x += size.x * (0.5 * mod(row, 2.0) + 0.3 * nh(vec2(row, 3.0)));
	vec2 id = vec2(floor(p.x / size.x), row);
	vec2 e = (0.5 - abs(fract(p / size) - 0.5)) * size;
	return vec2(nh(id + 11.0), min(e.x, e.y));
}
void fragment() {
	// The sides of the buttresses face along the wall, so there the picture runs front to back.
	vec2 p = abs(wn.z) > 0.72 ? wp.xy : wp.zy;
	if (is_inside) { p = UV; }
	float cam = length(wp - CAMERA_POSITION_WORLD);
	vec2 wobble = vec2(fbm(p * 0.35), fbm(p * 0.35 + 9.0)) - 0.5;
	// Blocks are only a hint from afar, because large bricks would make the wall look small.
	vec2 big = blocks(p + wobble * 1.4, vec2(9.0, 4.4));
	vec2 small = blocks(p + wobble * 0.5, vec2(3.0, 1.46667));
	float near = 1.0 - smoothstep(60.0, 190.0, cam);
	float paint = fbm(p * vec2(0.10, 0.05)) * 0.6 + fbm(p * vec2(0.9, 0.35)) * 0.4;
	vec3 stone = mix(stone_dark.rgb, stone_pale.rgb, clamp(big.x * mix(0.26, 0.4, near) + small.x * 0.25 * near + smoothstep(0.38, 0.66, paint) * 0.55, 0.0, 1.0));
	stone = mix(stone, joint.rgb, smoothstep(0.45, 0.15, big.y) * mix(0.28, 0.45, near));
	stone = mix(stone, joint.rgb, smoothstep(0.17, 0.05, small.y) * 0.42 * near);
	// Ice hangs in long vertical sheets with pale edges.
	float run = fbm(p * vec2(0.12, 0.018) + 40.0);
	float cover = COLOR.r + (is_inside ? -0.12 : 0.10) + (run - 0.5) * 1.1 + (paint - 0.5) * 0.3;
	float ice = smoothstep(0.50, 0.54, cover);
	float lip = ice * (1.0 - smoothstep(0.54, 0.60, cover));
	float streak = fbm(p * vec2(0.55, 0.05) + 70.0);
	vec3 frozen = mix(ice_dark.rgb, ice_pale.rgb, smoothstep(0.40, 0.52, streak) * 0.45 + smoothstep(0.58, 0.66, streak) * 0.4);
	frozen = mix(frozen, ice_pale.rgb * 1.15, lip * 0.8);
	vec3 c = mix(stone, frozen, ice);
	c = mix(c, snow_color.rgb, smoothstep(0.42, 0.50, wn.y + (paint - 0.5) * 0.25));
	ALBEDO = c;
	// Lamps only reach a few metres, so the glow of the beacons on this much stone is painted.
	float along = (fract(wp.z / beacon_gap) - 0.5) * beacon_gap;
	float reach = length(vec2(along * 0.9, wp.y - beacon_height));
	float lit = exp(-reach / 15.0) * (0.9 + 0.1 * sin(TIME * 5.0 + floor(wp.z / beacon_gap) * 2.3));
	EMISSION = c * vec3(1.0, 0.42, 0.13) * lit * (is_inside ? 0.0 : 3.4);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += lc * nt_steps(n * ATTENUATION, 0.0); }
	else { DIFFUSE_LIGHT += lc * ATTENUATION * nt_steps(n * 0.8 + 0.2, 0.0); }
}
