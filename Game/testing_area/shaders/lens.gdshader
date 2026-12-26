shader_type canvas_item;
// Effects on the finished picture. Godot has no chromatic aberration, lens bend, vignette or grain of its own.
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform float aberration_px = 0.0;      // Color shift at the corners, in pixels at 1080p.
uniform float aberration_start = 0.3;   // Distance from the middle where it begins, 0 to 1.
uniform float bend = 0.0;               // Above 0 bulges like a wide lens, below 0 pinches.
uniform float vignette = 0.0;
uniform float vignette_size = 0.7;
uniform vec3 vignette_color : source_color = vec3(0.06, 0.03, 0.09);
uniform float grain = 0.0;
uniform float sharpen = 0.0;
uniform float warmth = 0.0;
uniform float edge_blur_px = 0.0;       // Blurs the top and bottom of the picture, like a photo of a miniature.
uniform float gray = 0.0;               // The value check from the art direction.

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE;
	vec2 shape = vec2(px.y / px.x, 1.0);
	float corner = length(shape * 0.5);
	vec2 from_middle = SCREEN_UV - 0.5;
	float far_out = length(from_middle * shape) / corner;
	vec2 uv = 0.5 + from_middle * (1.0 - bend * (1.0 - far_out * far_out)) / (1.0 + max(-bend, 0.0));
	vec2 direction = far_out > 0.001 ? normalize(from_middle * shape) : vec2(0.0);
	float unit = 1.0 / (px.y * 1080.0);
	vec2 shift = direction * aberration_px * unit * px * smoothstep(aberration_start, 1.0, far_out);
	float blur = edge_blur_px * unit * smoothstep(0.18, 0.5, abs(from_middle.y));
	vec3 color = vec3(0.0);
	if (blur > 0.05) {
		for (int i = 0; i < 12; i++) {
			float a = float(i) * 2.399963;
			vec2 o = vec2(cos(a), sin(a)) * sqrt((float(i) + 0.5) / 12.0) * blur * px;
			color += vec3(texture(screen, uv + shift + o).r, texture(screen, uv + o).g, texture(screen, uv - shift + o).b) / 12.0;
		}
	} else {
		color = vec3(texture(screen, uv + shift).r, texture(screen, uv).g, texture(screen, uv - shift).b);
	}
	if (sharpen > 0.0) {
		vec3 around = (texture(screen, uv + vec2(px.x, 0.0)).rgb + texture(screen, uv - vec2(px.x, 0.0)).rgb + texture(screen, uv + vec2(0.0, px.y)).rgb + texture(screen, uv - vec2(0.0, px.y)).rgb) * 0.25;
		color += (texture(screen, uv).rgb - around) * sharpen;
	}
	color *= vec3(1.0 + 0.18 * warmth, 1.0 + 0.02 * warmth, 1.0 - 0.18 * warmth);
	color = mix(color, vignette_color, vignette * smoothstep(vignette_size, 1.15, far_out));
	color += (hash(floor(SCREEN_UV / px) + fract(TIME) * 91.7) - 0.5) * grain;
	color = mix(color, vec3(dot(color, vec3(0.2126, 0.7152, 0.0722))), gray);
	COLOR = vec4(clamp(color, 0.0, 1.0), 1.0);
}
