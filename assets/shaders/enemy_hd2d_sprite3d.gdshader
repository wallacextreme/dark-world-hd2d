shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_toon, specular_disabled;

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D emissive_tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal, filter_nearest, repeat_disable;

uniform bool billboard_y = true;
uniform bool use_normal_map = true;
uniform float normal_depth : hint_range(0.0, 2.0) = 0.85;
uniform float emissive_energy : hint_range(0.0, 8.0) = 2.6;
uniform float hit_flash : hint_range(0.0, 1.0) = 0.0;
uniform vec4 tint_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);

// Mantenha false ao usar Sprite3D com hframes=4, vframes=7 nativos.
// Ative true apenas se aplicar este shader em um QuadMesh manual.
uniform bool use_manual_grid = false;
uniform vec2 grid_size = vec2(4.0, 7.0);
uniform vec2 frame_coords = vec2(0.0, 0.0);

void vertex() {
	if (billboard_y) {
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
			vec4(normalize(cross(vec3(0.0, 1.0, 0.0), MAIN_CAM_INV_VIEW_MATRIX[2].xyz)), 0.0),
			vec4(0.0, 1.0, 0.0, 0.0),
			vec4(normalize(cross(MAIN_CAM_INV_VIEW_MATRIX[0].xyz, vec3(0.0, 1.0, 0.0))), 0.0),
			MODEL_MATRIX[3]
		);
		MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
	}
}

void fragment() {
	vec2 uv = use_manual_grid ? (UV + frame_coords) / grid_size : UV;

	vec4 base = texture(albedo_tex, uv) * tint_color;
	ALPHA = base.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;

	ALBEDO = mix(base.rgb, vec3(1.0), hit_flash);

	vec3 emi = texture(emissive_tex, uv).rgb;
	EMISSION = (emi * emissive_energy) + vec3(hit_flash * 1.4);

	if (use_normal_map) {
		NORMAL_MAP = texture(normal_tex, uv).rgb;
		NORMAL_MAP_DEPTH = normal_depth;
	}
}
