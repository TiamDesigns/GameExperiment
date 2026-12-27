shader_type spatial;
// Painted ice: a deep teal heart, pale worn edges, frost on top and cracks that run on from piece to piece.
// It is solid, not see-through, so the ink pass can draw its outline and it stays readable from the game camera.
render_mode diffuse_burley;
#include "res://train_look/shaders/nt_light.gdshaderinc"
#include "res://train_look/shaders/nt_noise.gdshaderinc"
uniform vec4 deep : source_color = vec4(0.09, 0.36, 0.52, 1.0);
uniform vec4 body : source_color = vec4(0.28, 0.64, 0.78, 1.0);
uniform vec4 pale : source_color = vec4(0.74, 0.92, 0.97, 1.0);
uniform vec4 frost : source_color = vec4(0.90, 0.95, 1.0, 1.0);
uniform vec4 spirit : source_color = vec4(0.16, 0.62, 1.0, 1.0);
/** Higher makes the edges of every face paler. */
uniform float worn_edges : hint_range(0.0, 1.0) = 0.8;
/** Higher lights up the breaks from inside. */
uniform float crack_glow = 0.0;
/** How far the glowing cracks have spread from where the train will hit, in metres. */
uniform float crack_reach = 100.0;
varying vec3 at;
varying vec3 face;
varying float jit;

void vertex() {
	at = vec3(UV, UV2.x);
	face = NORMAL;
}

/** One layer of flat cracks inside the ice: thin bright sheets, seen at the depth the eye would meet them. */
float sheets(vec3 p, vec3 n, float gap) {
	float d = dot(p, n) / gap + vn(p.xy * 0.9 + p.z) * 0.55;
	float line = abs(fract(d) - 0.5);
	return smoothstep(0.47, 0.5, line) * step(0.45, nh(vec2(floor(d + 0.5), 3.0)));
}

void fragment() {
	vec3 look = normalize((inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz);
	vec3 inside = at + look * 0.55;
	float cloud = fbm(inside.xy * 0.8 + inside.z * 0.7);
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 c = mix(deep.rgb, body.rgb, smoothstep(0.25, 0.75, cloud * 0.8 + (1.0 - facing) * 0.5 + (COLOR.b - 0.5) * 0.35));
	float crack = max(sheets(inside, normalize(vec3(0.8, 0.5, 0.3)), 1.3), sheets(at + look * 0.25, normalize(vec3(-0.5, 0.75, 0.45)), 1.7) * 0.8);
	c = mix(c, pale.rgb, crack * 0.55);
	// Freshly broken faces are whiter, the way crushed ice is.
	float grain = fbm(at.xy * 3.0 + at.z * 2.3);
	c = mix(c, pale.rgb, COLOR.g * smoothstep(0.42, 0.62, grain) * 0.45);
	c = mix(c, pale.rgb, smoothstep(0.15, 0.6, COLOR.r + (grain - 0.5) * 0.5) * worn_edges);
	// Snow lies on the parts of the unbroken block that faced up.
	float snow = smoothstep(0.48, 0.60, face.y + (fbm(at.xz * 1.4 + at.y) - 0.5) * 0.7) * (1.0 - COLOR.g);
	// Blue hollows in the snow, so a big snowy face doesn't turn flat white in the sun.
	float hollow = smoothstep(0.40, 0.62, fbm(at.xz * vec2(1.1, 2.3) + at.y * 0.8 + 20.0));
	c = mix(c, frost.rgb * mix(vec3(0.90, 0.94, 0.98), vec3(0.62, 0.76, 0.92), hollow), snow);
	jit = (grain - 0.5) * 0.12;
	ALBEDO = c;
	float rim = pow(1.0 - facing, 3.0) * (1.0 - snow);
	EMISSION = pale.rgb * rim * 0.22 + body.rgb * 0.06;
	float near = 1.0 - smoothstep(crack_reach - 0.8, crack_reach, length(at - vec3(0.0, 1.0, 1.4)));
	EMISSION += spirit.rgb * crack_glow * near * (smoothstep(0.3, 1.0, COLOR.r) * 1.2 + COLOR.g * 0.30 + crack * 0.35);
	ROUGHNESS = 0.5;
	SPECULAR = 0.0;
}

void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	// Light leaks through ice, so the dark side never gets as dark as stone.
	DIFFUSE_LIGHT += lc * ATTENUATION * (0.22 + 0.78 * nt_steps(n, jit));
	float g = clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0);
	SPECULAR_LIGHT += lc * ATTENUATION * nt_band(g, 0.955, 0.985, 1.0) * 0.55;
}
