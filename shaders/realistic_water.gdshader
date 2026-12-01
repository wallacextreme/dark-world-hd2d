shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back;

uniform sampler2D depth_texture : hint_depth_texture, filter_linear_mipmap;
uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;
uniform sampler2D normal_map_a : hint_normal, filter_linear;
uniform sampler2D normal_map_b : hint_normal, filter_linear;

uniform vec3 shallow_color : source_color = vec3(0.03, 0.09, 0.15);
uniform vec3 deep_color : source_color = vec3(0.01, 0.025, 0.06);
uniform vec3 foam_color : source_color = vec3(0.48, 0.60, 0.74);
uniform float wave_speed : hint_range(0.01, 0.5) = 0.07;
uniform float wave_height : hint_range(0.0, 0.15) = 0.025;
uniform float refraction_strength : hint_range(0.0, 0.08) = 0.018;
uniform float foam_depth_threshold : hint_range(0.05, 1.5) = 0.36;

varying vec3 world_pos;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float w1 = sin(world_pos.x * 2.2 + TIME * 1.9) * cos(world_pos.z * 1.7 + TIME * 1.5);
	float w2 = sin(world_pos.z * 3.5 - TIME * 2.4) * 0.5;
	VERTEX.y += (w1 + w2) * wave_height;
}

void fragment() {
	vec2 uv_a = world_pos.xz * 0.28 + vec2(TIME * wave_speed, TIME * wave_speed * 0.6);
	vec2 uv_b = world_pos.xz * 0.36 + vec2(-TIME * wave_speed * 0.7, TIME * wave_speed * 0.85);

	vec3 n_a = texture(normal_map_a, uv_a).rgb;
	vec3 n_b = texture(normal_map_b, uv_b).rgb;
	vec3 n_blend = normalize(mix(n_a, n_b, 0.5) * 2.0 - 1.0);

	// Strict Godot 4 linear depth reconstruction via INV_PROJECTION_MATRIX
	float depth_raw = texture(depth_texture, SCREEN_UV).r;
	vec3 ndc = vec3(SCREEN_UV * 2.0 - 1.0, depth_raw);
	vec4 view_pos = INV_PROJECTION_MATRIX * vec4(ndc, 1.0);
	view_pos.xyz /= max(view_pos.w, 0.0001);
	float scene_depth = -view_pos.z;
	float water_depth = -VERTEX.z;
	float depth_diff = max(0.0, scene_depth - water_depth);

	// Screen-space refraction
	vec2 refr_uv = clamp(SCREEN_UV + n_blend.xy * refraction_strength, vec2(0.002), vec2(0.998));
	vec3 bg_col = texture(screen_texture, refr_uv).rgb;

	float absorption = clamp(1.0 - exp(-depth_diff * 1.4), 0.0, 1.0);
	vec3 water_tint = mix(shallow_color, deep_color, absorption);
	vec3 refracted = mix(bg_col, water_tint, clamp(0.45 + absorption * 0.48, 0.0, 0.95));

	// Edge foam near canal walls and bridge piers
	float edge = 1.0 - smoothstep(0.04, foam_depth_threshold, depth_diff);
	float foam_wave = sin(depth_diff * 26.0 - TIME * 3.2) * 0.5 + 0.5;
	float foam_mask = clamp(edge * (0.65 + 0.35 * foam_wave), 0.0, 1.0);

	// Fresnel reflection boost
	float fresnel = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);

	ALBEDO = mix(refracted, foam_color, foam_mask * 0.62);
	NORMAL_MAP = mix(n_a, n_b, 0.5);
	NORMAL_MAP_DEPTH = 0.55;
	ROUGHNESS = mix(0.08, 0.38, foam_mask);
	SPECULAR = mix(0.42, 0.22, foam_mask) + fresnel * 0.08;
	METALLIC = 0.05;
	ALPHA = clamp(0.80 + absorption * 0.18 + foam_mask * 0.18, 0.0, 0.98);
}
