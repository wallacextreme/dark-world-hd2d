shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, shadows_disabled;

uniform sampler2D albedo_tex : source_color, filter_nearest;
uniform sampler2D emissive_tex : source_color, filter_nearest;
uniform sampler2D normal_tex : hint_normal, filter_nearest;
uniform bool has_emissive = false;
uniform bool has_normal_map = false;
uniform float normal_depth : hint_range(0.0, 2.0) = 0.85;
uniform vec4 emissive_tint : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float emissive_strength : hint_range(0.0, 6.0) = 2.6;

uniform int hframes = 4;
uniform int vframes = 5;
uniform int current_frame = 0;
uniform bool flip_h = false;
uniform bool full_billboard = false;
uniform float cell_pixels = 64.0;

uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 hit_flash_color : source_color = vec4(1.0, 0.92, 0.85, 1.0);
uniform float hit_flash_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 aura_color : source_color = vec4(1.0, 0.82, 0.25, 1.0);
uniform float aura_intensity : hint_range(0.0, 3.0) = 0.0;
uniform vec4 rim_aura_color : source_color = vec4(0.35, 0.78, 1.0, 1.0);
uniform float rim_aura_strength : hint_range(0.0, 4.0) = 0.0;
uniform float broken_tint : hint_range(0.0, 1.0) = 0.0;
uniform float alpha_scissor : hint_range(0.0, 1.0) = 0.5;

void vertex() {
	if (full_billboard) {
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
			INV_VIEW_MATRIX[0],
			INV_VIEW_MATRIX[1],
			INV_VIEW_MATRIX[2],
			MODEL_MATRIX[3]
		);
	} else {
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
			vec4(normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[2].xyz)), 0.0),
			vec4(0.0, 1.0, 0.0, 0.0),
			vec4(normalize(cross(INV_VIEW_MATRIX[0].xyz, vec3(0.0, 1.0, 0.0))), 0.0),
			MODEL_MATRIX[3]
		);
	}
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(
		vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
		vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
		vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0),
		vec4(0.0, 0.0, 0.0, 1.0)
	);
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

float sample_cell_alpha(vec2 uv, vec2 cell_min, vec2 cell_max) {
	if (uv.x < cell_min.x || uv.x > cell_max.x || uv.y < cell_min.y || uv.y > cell_max.y) {
		return 0.0;
	}
	return texture(albedo_tex, uv).a;
}

void fragment() {
	int hf = max(hframes, 1);
	int vf = max(vframes, 1);
	int col = current_frame % hf;
	int row = current_frame / hf;
	float u_local = flip_h ? (1.0 - UV.x) : UV.x;

	vec2 cell_size = vec2(1.0 / float(hf), 1.0 / float(vf));
	vec2 cell_min = vec2(float(col), float(row)) * cell_size;
	vec2 cell_max = cell_min + cell_size;
	vec2 frame_uv = cell_min + vec2(u_local, UV.y) * cell_size;

	vec4 tex = texture(albedo_tex, frame_uv);

	// Pixel step inside each sprite cell
	vec2 px = cell_size / max(cell_pixels, 16.0);
	float pulse = 0.72 + 0.28 * sin(TIME * 7.5);

	float effective_rim = max(aura_intensity, rim_aura_strength);
	vec3 rim_col = (rim_aura_strength > aura_intensity) ? rim_aura_color.rgb : aura_color.rgb;

	if (tex.a < alpha_scissor) {
		// Outside sprite: render ONLY golden/status outer outline when aura or rim glow is active!
		if (effective_rim > 0.0) {
			float max_n = 0.0;
			max_n = max(max_n, sample_cell_alpha(frame_uv + vec2(px.x, 0.0), cell_min, cell_max));
			max_n = max(max_n, sample_cell_alpha(frame_uv - vec2(px.x, 0.0), cell_min, cell_max));
			max_n = max(max_n, sample_cell_alpha(frame_uv + vec2(0.0, px.y), cell_min, cell_max));
			max_n = max(max_n, sample_cell_alpha(frame_uv - vec2(0.0, px.y), cell_min, cell_max));
			max_n = max(max_n, sample_cell_alpha(frame_uv + vec2(px.x, px.y), cell_min, cell_max));
			max_n = max(max_n, sample_cell_alpha(frame_uv + vec2(-px.x, px.y), cell_min, cell_max));
			max_n = max(max_n, sample_cell_alpha(frame_uv + vec2(px.x, -px.y), cell_min, cell_max));
			max_n = max(max_n, sample_cell_alpha(frame_uv + vec2(-px.x, -px.y), cell_min, cell_max));
			if (max_n >= alpha_scissor) {
				ALBEDO = rim_col;
				EMISSION = rim_col * (1.35 + 0.45 * pulse) * clamp(effective_rim, 0.45, 2.2);
				ROUGHNESS = 0.4;
				SPECULAR = 0.2;
			} else {
				discard;
			}
		} else {
			discard;
		}
	} else {
		// Inside sprite: preserve 100% of character pixel-art colors; only subtle rim glow on perimeter
		vec3 base_col = mix(tex.rgb, tex.rgb * vec3(0.55, 0.62, 0.85), broken_tint * 0.7);
		float total_flash = clamp(flash_amount + hit_flash_amount, 0.0, 1.0);
		vec3 active_flash_col = (hit_flash_amount > flash_amount) ? hit_flash_color.rgb : flash_color.rgb;
		vec3 final_col = mix(base_col, active_flash_col, total_flash);

		vec3 em = vec3(0.0);
		if (has_emissive) {
			vec4 em_sample = texture(emissive_tex, frame_uv);
			em += em_sample.rgb * emissive_tint.rgb * em_sample.a * emissive_strength;
		}
		em += active_flash_col * total_flash * 1.4;

		if (effective_rim > 0.0) {
			float min_n = min(
				min(sample_cell_alpha(frame_uv + vec2(px.x, 0.0), cell_min, cell_max),
					sample_cell_alpha(frame_uv - vec2(px.x, 0.0), cell_min, cell_max)),
				min(sample_cell_alpha(frame_uv + vec2(0.0, px.y), cell_min, cell_max),
					sample_cell_alpha(frame_uv - vec2(0.0, px.y), cell_min, cell_max))
			);
			float inner_rim = 1.0 - smoothstep(0.15, alpha_scissor, min_n);
			em += rim_col * inner_rim * 0.75 * pulse * clamp(effective_rim, 0.45, 2.2);
		}

		ALBEDO = final_col;
		EMISSION = em;
		ROUGHNESS = 0.85;
		SPECULAR = 0.15;
		if (has_normal_map) {
			NORMAL_MAP = texture(normal_tex, frame_uv).rgb;
			NORMAL_MAP_DEPTH = normal_depth;
		}
	}
}
