shader_type spatial;
render_mode cull_back, depth_draw_opaque;

uniform sampler2D albedo_tex : source_color, filter_nearest;
uniform sampler2D normal_tex : hint_normal, filter_nearest;
uniform sampler2D roughness_tex : filter_nearest;
uniform sampler2D noise_lut : filter_linear, repeat_enable;
uniform bool use_noise_lut = false;
uniform bool plaza_inlay = false;
uniform bool enable_ripples = true;
uniform vec2 uv_scale = vec2(22.0, 16.0);
uniform bool use_world_space = true;
uniform float world_tile_scale : hint_range(0.08, 1.5) = 0.44;
uniform float normal_strength : hint_range(0.0, 3.0) = 0.42;
uniform float base_roughness : hint_range(0.05, 1.0) = 0.84;
uniform float puddle_threshold : hint_range(0.0, 1.0) = 0.64;
uniform float puddle_softness : hint_range(0.01, 0.35) = 0.12;
uniform float rain_ripple_strength : hint_range(0.0, 0.3) = 0.028;
uniform vec3 macro_warm_tint : source_color = vec3(1.06, 0.99, 0.91);
uniform vec3 macro_cool_tint : source_color = vec3(0.90, 0.94, 1.02);

varying vec3 world_pos;

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float value_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash21(i);
	float b = hash21(i + vec2(1.0, 0.0));
	float c = hash21(i + vec2(0.0, 1.0));
	float d = hash21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm_puddle(vec2 p) {
	float v = 0.0;
	v += 0.55 * value_noise(p * 0.34);
	v += 0.30 * value_noise(p * 0.82);
	v += 0.15 * value_noise(p * 1.78);
	return v;
}

float fbm_macro(vec2 p) {
	float v = 0.0;
	v += 0.60 * value_noise(p * 0.18 + vec2(3.1, 7.4));
	v += 0.40 * value_noise(p * 0.45 + vec2(11.7, 2.3));
	return v;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 tiled_uv = use_world_space ? (world_pos.xz * world_tile_scale) : (UV * uv_scale);
	vec3 col = texture(albedo_tex, tiled_uv).rgb;
	vec3 n_map = texture(normal_tex, tiled_uv).rgb;
	float r_map = texture(roughness_tex, tiled_uv).r;

	// Dual-frequency macro variation breaks up large repeating stone expanses
	float macro;
	float grime_noise;
	float n_val;
	if (use_noise_lut) {
		vec3 n_lut = texture(noise_lut, world_pos.xz * 0.048).rgb;
		macro = n_lut.r;
		n_val = n_lut.g;
		grime_noise = n_lut.b;
	} else {
		macro = fbm_macro(world_pos.xz);
		grime_noise = value_noise(world_pos.xz * 0.65 + vec2(9.2, 4.1));
		n_val = fbm_puddle(world_pos.xz);
	}
	// A second scale of broken stone and mineral streaks across the paving.
	vec2 stone = floor(world_pos.xz * 54.0) / 54.0;
	vec3 wear = texture(noise_lut, stone * 0.32 + 0.26).rgb;
	float grit = hash21(floor(stone * 54.0));
	float macro_val = mix(0.68, 1.19, macro);
	col *= mix(0.57, 1.32, smoothstep(0.22, 0.78, wear.x)) * (0.86 + 0.28 * grit);
	n_val = 0.76 * n_val + 0.24 * wear.y;
	vec3 macro_tint = mix(macro_cool_tint, macro_warm_tint, smoothstep(0.28, 0.72, macro));
	col *= macro_val * macro_tint;

	// Subtle patchy moss/earth darkening in weathered hollows
	float grime = smoothstep(0.62, 0.85, grime_noise);
	float moss = smoothstep(0.47, 0.69, grime_noise * 0.63 + wear.z * 0.29 + 0.08 * grit);
	col = mix(col, col * vec3(0.42, 0.74, 0.36), moss * 0.75 + grime * 0.2);

	float puddle = smoothstep(puddle_threshold - puddle_softness, puddle_threshold + puddle_softness, n_val);
	float damp = smoothstep(puddle_threshold - puddle_softness * 1.6, puddle_threshold, n_val);
	col = mix(col * 0.96, col * 0.62, damp);

	vec3 final_n = n_map;
	if (enable_ripples && puddle > 0.02) {
		// Offset each impact in space and time to avoid a pulsing grid.
		vec2 cell = world_pos.xz * 1.72;
		float phase = hash21(floor(cell));
		float age = fract(TIME * 1.28 + phase);
		vec2 delta = fract(cell) - 0.5 - 0.29 * (vec2(phase, fract(phase * 13.5)) - 0.5);
		float radius = length(delta);
		float wave = (radius - age * 0.34) * 71.0;
		float rip = sin(wave) * (1.0 - smoothstep(0.0, 6.28, abs(wave))) * (1.0 - age);
		vec3 flat_n = vec3(vec2(0.5) + delta / max(radius, 0.001) * rip * rain_ripple_strength * 3.0, 1.0);
		col += vec3(0.12, 0.17, 0.25) * max(rip, 0.0) * puddle;
		final_n = mix(n_map, flat_n, puddle * 0.80);
	} else if (puddle > 0.02) {
		final_n = mix(n_map, vec3(0.5, 0.5, 1.0), puddle * 0.80);
	}

	// Two rings of hand-set pavers around the fountain and the terrace.
	if (plaza_inlay) {
		vec2 center = world_pos.x < 9.0 ? vec2(-0.8, -0.6) : vec2(18.5, 1.0);
		vec2 v = world_pos.xz - center;
		float radius = length(v);
		float ring = radius - (world_pos.x < 9.0 ? 4.32 : 3.63);
		if (abs(ring) < 0.39) {
			float arc = atan(v.y, v.x) * 15.27887;
			float block = floor(arc);
			float edge = abs(fract(arc) - 0.5);
			float seam = smoothstep(0.423, 0.49, edge);
			float trim = smoothstep(0.20, 0.25, abs(ring));
			float diamond = 1.0 - smoothstep(0.126, 0.155, abs(ring) + edge * 0.41);
			vec3 slate = vec3(0.107, 0.159, 0.202) * (0.64 + hash21(vec2(block, 2.1)) * 0.6);
			vec3 limestone = vec3(0.48, 0.335, 0.178);
			vec3 tile = mix(slate, limestone, max(trim, diamond * step(0.5, mod(block, 2.0))));
			tile *= (0.63 + 0.57 * wear.x + 0.22 * grit) * (1.0 - 0.64 * seam);
			col = mix(col, tile, 0.81 * (1.0 - smoothstep(0.335, 0.376, abs(ring))));
			final_n = mix(final_n, vec3(0.5, 0.5, 1.0), 0.76);
		}
	}
	// Thin lichen colonies collect in worn seams and the sheltered road margins.
	if(use_noise_lut){
		float edge = plaza_inlay ? .38 : smoothstep(1.0,2.37,abs(world_pos.z));
		float chips = smoothstep(.41,.72,wear.g+.24*(grit-.5));
		float moss = edge*chips*smoothstep(.26,.67,grime_noise+.19*wear.b);
		col = mix(col,col*vec3(.53,1.06,.57)+vec3(.024,.047,.011),moss*.88);
		col *= .88+.24*wear.b;
	}
	ALBEDO = col;
	NORMAL_MAP = final_n;
	NORMAL_MAP_DEPTH = mix(normal_strength, 0.08, puddle);
	ROUGHNESS = mix(clamp(r_map * base_roughness, 0.52, 0.94), plaza_inlay ? 0.34 : 0.14, puddle);
	SPECULAR = plaza_inlay ? mix(0.13, 0.20, puddle) : mix(0.22, 0.40, puddle);
	METALLIC = plaza_inlay ? 0.0 : 0.04 * puddle;
}
