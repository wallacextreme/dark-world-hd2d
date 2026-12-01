shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;

uniform sampler2D albedo_tex : source_color, filter_nearest;
uniform sampler2D normal_tex : hint_normal, filter_nearest;
uniform vec3 tint_color : source_color = vec3(0.88, 0.96, 0.88);
uniform float sway_speed : hint_range(0.2, 5.0) = 1.65;
uniform float sway_amount : hint_range(0.0, 0.35) = 0.075;
uniform vec2 uv_scale = vec2(1.0, 1.0);

void vertex() {
	vec3 wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float height_weight = clamp((VERTEX.y - 1.2) * 0.45, 0.0, 1.0);
	float gust = sin(TIME * sway_speed + wpos.x * 0.9 + wpos.z * 0.7);
	float micro = cos(TIME * (sway_speed * 1.9) + wpos.y * 2.1) * 0.35;
	VERTEX.x += (gust + micro) * sway_amount * height_weight;
	VERTEX.z += (gust * 0.6 - micro) * sway_amount * 0.7 * height_weight;
}

void fragment() {
	vec4 tex = texture(albedo_tex, UV * uv_scale);
	ALBEDO = tex.rgb * tint_color;
	ALPHA = tex.a;
	ALPHA_SCISSOR_THRESHOLD = 0.45;
	NORMAL_MAP = texture(normal_tex, UV * uv_scale).rgb;
	ROUGHNESS = 0.84;
	SPECULAR = 0.18;
	BACKLIGHT = vec3(0.20, 0.32, 0.16);
}
