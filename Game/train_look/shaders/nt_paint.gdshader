shader_type spatial;
// Painted surface: one hand-painted colour texture, stepped light and a thin cool rim.
// ROUGHNESS carries the number that tells the ink pass which object this is.
render_mode cull_disabled, diffuse_burley;
#include "nt_light.gdshaderinc"
#include "nt_noise.gdshaderinc"

uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D emission_tex : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
/** Higher makes amber glass look more brightly lit by the fire behind it. */
uniform float glass_glow : hint_range(0.0, 8.0) = 0.0;
/** Higher makes painted-on lamps and fires brighter and glow wider. */
uniform float emission_energy : hint_range(0.0, 16.0) = 2.5;
/** Higher pushes the painted light and dark strokes apart. 1 leaves the texture alone. */
uniform float contrast : hint_range(0.5, 2.0) = 1.0;
uniform float saturation : hint_range(0.0, 2.0) = 1.0;
/** Higher gives metal a stronger painted glint. */
uniform float glint : hint_range(0.0, 2.0) = 0.0;
/** Metal map from the model: blue is how metallic, green is how rough. */
uniform sampler2D metal_tex : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
/** Off: bronze is found by its colour instead of the map. */
uniform bool has_metal_map = false;
/** Higher makes bronze and polished steel shine more. */
uniform float shine : hint_range(0.0, 3.0) = 0.0;
/** Colour of the sky or lamplight that metal reflects. */
uniform vec4 shine_color : source_color = vec4(1.0, 0.86, 0.62, 1.0);
/** On for the engine: red in the metal map marks what the furnace lights, with 0 on its windows and its coal. */
uniform bool has_furnace = false;
/** How bright the furnace burns. 0 leaves its windows and coal dark. */
uniform float furnace_level : hint_range(0.0, 1.0) = 1.0;
/** 0 is a normal orange fire. 1 is a perfect burn, which turns the furnace blue. */
uniform float perfect_burn : hint_range(0.0, 1.0) = 0.0;
uniform bool leaves = false;
/** Number that tells the ink pass which object this is. nt_look.gd sets it. */
uniform float object_id : hint_range(0.0, 1.0) = 1.0;
/** Higher adds more dark streaks and rust to grey metal. */
uniform float weather : hint_range(0.0, 2.0) = 0.0;
varying float v_jit;
varying vec3 v_at;
varying vec3 v_face;
varying float v_metal;
varying float v_rough;

void vertex() { v_at = VERTEX; v_face = NORMAL; }

void fragment() {
	vec3 c = texture(albedo_tex, UV).rgb * tint.rgb;
	float soft = dot(textureLod(albedo_tex, UV, 5.0).rgb * tint.rgb, vec3(0.3, 0.59, 0.11));
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(vec3(l), c, saturation);
	c = max(c * pow(max(l, 0.002) / 0.12, contrast - 1.0), vec3(0.0));
	v_metal = 0.0;
	v_rough = 0.5;
	if (shine > 0.0) {
		if (has_metal_map) {
			vec3 mr = texture(metal_tex, UV).rgb;
			// Steel is marked about half metal. It keeps a faint sheen, so only bronze really shines.
			v_metal = mix(mr.b * 0.22, 1.0, smoothstep(0.65, 0.95, mr.b));
			v_rough = mr.g;
		} else {
			float gr = c.g / max(c.r, 0.01);
			v_metal = smoothstep(0.24, 0.34, gr) * smoothstep(0.62, 0.50, gr) * smoothstep(0.34, 0.24, c.b / max(c.r, 0.01)) * smoothstep(0.09, 0.16, c.r);
		}
	}
	if (weather > 0.0) {
		float hi = max(c.r, max(c.g, c.b));
		float lo = min(c.r, min(c.g, c.b));
		float steel = 1.0 - smoothstep(0.28, 0.48, (hi - lo) / max(hi, 0.01));
		float wall = 1.0 - smoothstep(0.75, 0.95, abs(v_face.y));
		vec2 q = vec2(v_at.z + v_at.x * 0.8, v_at.y);
		float run = fbm(q * vec2(2.6, 0.45) + 4.0);             // Streaks that run down sloped plates.
		float blot = fbm(q * vec2(0.9, 0.9) + v_at.x + 17.0);   // Broad uneven patches, on decks too.
		c *= 1.0 - weather * steel * mix(0.14, 0.32, wall) * smoothstep(0.50, 0.66, mix(blot, run, wall));
		c *= 1.0 + weather * steel * mix(0.08, 0.22, wall) * smoothstep(0.46, 0.34, mix(blot, run, wall * 0.6));
		float rust = smoothstep(0.60, 0.70, run * 0.6 + blot * 0.4) * steel * wall;
		c = mix(c, vec3(0.22, 0.085, 0.035), min(rust * weather * 0.55, 1.0));
	}
	v_jit = clamp(l / (soft + 0.01) - 1.0, -1.0, 1.0) * 0.10;
	EMISSION = texture(emission_tex, UV).rgb * emission_energy;
	// Amber glass that the glow map leaves dark still gets some light, so older models look lit too. It is the only rough, non-metal, strong amber on the train.
	if (glass_glow > 0.0 && has_metal_map) {
		vec3 g = texture(albedo_tex, UV).rgb;
		float amber = step(g.b, g.r * 0.085) * step(g.r * 0.24, g.g) * step(g.g, g.r * 0.46) * step(0.09, g.r) * step(texture(metal_tex, UV).b, 0.1);
		// Glass that the glow map already lights must not be lit twice.
		amber *= 1.0 - smoothstep(0.02, 0.10, dot(EMISSION, vec3(0.3, 0.59, 0.11)));
		float flicker = 0.88 + 0.12 * sin(TIME * 7.0 + v_at.x * 2.0) * sin(TIME * 4.3);
		EMISSION += amber * glass_glow * flicker * g * vec3(1.35, 0.95, 0.75);
	}
	if (has_furnace) {
		float lit = 1.0 - smoothstep(0.2, 0.8, texture(metal_tex, UV).r);
		if (lit > 0.0) {
			// Heat creeps through the coal and flickers behind the glass.
			float heat = clamp(dot(texture(emission_tex, UV).rgb, vec3(0.3, 0.59, 0.11)) * 1.5, 0.0, 1.0);
			float creep = mix(0.55, 1.35, smoothstep(0.30, 0.70, fbm(v_at.xz * 1.3 + vec2(TIME * 0.22, -TIME * 0.15) + v_at.y)));
			vec3 blue = mix(vec3(0.006, 0.030, 0.20), vec3(0.030, 0.26, 1.0), smoothstep(0.02, 0.40, heat));
			blue = mix(blue, vec3(0.55, 0.90, 1.0), smoothstep(0.45, 0.95, heat)) * smoothstep(0.0, 0.05, heat);
			c = mix(c, c * mix(0.10, 1.0, furnace_level), lit);
			c = mix(c, mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))) * vec3(0.5, 0.75, 1.1), blue, smoothstep(0.03, 0.2, heat)), lit * perfect_burn);
			vec3 glow = mix(EMISSION, blue * emission_energy * 1.1, perfect_burn);
			EMISSION = mix(EMISSION, glow * creep * furnace_level, lit);
		}
	}
	if (v_metal > 0.01) {
		// A painted reflection: dark towards the ground, a warm band at the horizon and a bright sky, with hand-made edges.
		vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
		vec2 q = vec2(v_at.z + v_at.x * 0.7, v_at.y + v_at.x * 0.3);
		// Long brush strokes break the reflection up, so a flat beam still shows light and dark patches.
		float stroke = fbm(q * vec2(0.7, 2.2)) - 0.5;
		float fleck = fbm(q * vec2(3.0, 9.0) + 7.0) - 0.5;
		float up = r.y + stroke * mix(1.3, 2.2, v_rough) + fleck * 0.5;
		float soft = mix(0.05, 0.18, v_rough);
		float sky = 0.30 * smoothstep(0.02 - soft, 0.02 + soft, up) + 0.95 * smoothstep(0.72 - soft, 0.72 + soft, up);
		float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0) * 0.35;
		vec3 rich = c * vec3(0.59, 0.61, 0.62);                 // Deeper and less orange than flat paint.
		c = mix(c, rich, v_metal);
		EMISSION += c * mix(vec3(0.8, 0.9, 1.0), shine_color.rgb, v_metal) * shine * v_metal * (sky + edge) * mix(1.25, 0.85, v_rough);
	}
	ALBEDO = c;
	ROUGHNESS = mix(0.55, 1.0, object_id);
	SPECULAR = 0.0;
	if (!FRONT_FACING && !leaves) {
		ALBEDO *= 0.6;
	}
}

void light() {
	float n = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 lc = LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += lc * nt_steps(n * ATTENUATION, v_jit);
	} else {
		// Lamps keep their falloff, so a pool of light still fades, but each surface is lit in steps.
		DIFFUSE_LIGHT += lc * ATTENUATION * nt_steps(n * 0.8 + 0.2, v_jit);
	}
	vec3 h = normalize(LIGHT + VIEW);
	float s = pow(clamp(dot(NORMAL, h), 0.0, 1.0), 24.0) + v_jit * 1.5;
	DIFFUSE_LIGHT += lc * ATTENUATION * glint * nt_band(s, 0.45, 0.6, nt_band_soft);
	if (v_metal > 0.01) {
		// Two steps of sun glint: a wide warm sheen and a small hot streak.
		float g = clamp(dot(NORMAL, h), 0.0, 1.0) + v_jit * 0.35;
		float wide = nt_band(g, 0.80, 0.90, 1.0) * 0.55;
		float hot = nt_band(g, mix(0.975, 0.93, v_rough), mix(0.995, 0.97, v_rough), 1.0) * 1.5;
		SPECULAR_LIGHT += lc * ATTENUATION * v_metal * shine * (wide * vec3(0.34, 0.20, 0.07) + hot * vec3(0.8, 0.62, 0.34));
	}
}
