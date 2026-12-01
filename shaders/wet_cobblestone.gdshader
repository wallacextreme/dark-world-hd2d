shader_type spatial;
render_mode cull_back, depth_draw_opaque;

uniform sampler2D albedo_tex : source_color, filter_nearest;
uniform sampler2D normal_tex : hint_normal, filter_nearest;
uniform sampler2D roughness_tex : filter_nearest;
uniform vec2 uv_scale = vec2(22.0, 16.0);
uniform float normal_strength : hint_range(0.0, 3.0) = 0.45;
uniform float base_roughness : hint_range(0.05, 1.0) = 0.82;
uniform float puddle_threshold : hint_range(0.0, 1.0) = 0.64;
uniform float puddle_softness : hint_range(0.01, 0.35) = 0.10;
uniform float rain_ripple_strength : hint_range(0.0, 0.3) = 0.03;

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
	v += 0.55 * value_noise(p * 0.36);
	v += 0.30 * value_noise(p * 0.85);
	v += 0.15 * value_noise(p * 1.85);
	return v;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 tiled_uv = UV * uv_scale;
	vec3 col = texture(albedo_tex, tiled_uv).rgb;
	vec3 n_map = texture(normal_tex, tiled_uv).rgb;
	float r_map = texture(roughness_tex, tiled_uv).r;

	float n_val = fbm_puddle(world_pos.xz);
	float puddle = smoothstep(puddle_threshold - puddle_softness, puddle_threshold + puddle_softness, n_val);

	float damp = smoothstep(puddle_threshold - puddle_softness * 1.6, puddle_threshold, n_val);
	col = mix(col * 0.92, col * 0.56, damp);

	float t = TIME * 4.2;
	vec2 ripple_uv = world_pos.xz * 2.0;
	float rip = sin(length(fract(ripple_uv) - 0.5) * 24.0 - t) * 0.5 + 0.5;
	vec3 flat_n = vec3(0.5 + (rip - 0.5) * rain_ripple_strength, 0.5 + (rip - 0.5) * rain_ripple_strength, 1.0);

	ALBEDO = col;
	NORMAL_MAP = mix(n_map, flat_n, puddle * 0.82);
	NORMAL_MAP_DEPTH = mix(normal_strength, 0.10, puddle);
	ROUGHNESS = mix(clamp(r_map * base_roughness, 0.48, 0.94), 0.12, puddle);
	SPECULAR = mix(0.24, 0.42, puddle);
	METALLIC = mix(0.0, 0.05, puddle);
}
