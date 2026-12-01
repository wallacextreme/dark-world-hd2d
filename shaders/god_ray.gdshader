shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec3 ray_color : source_color = vec3(1.0, 0.82, 0.46);
uniform float ray_alpha : hint_range(0.0, 0.5) = 0.13;
uniform float edge_power : hint_range(1.0, 5.0) = 2.4;
uniform float dust_speed : hint_range(0.0, 1.5) = 0.18;

void fragment() {
	float fresnel = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), edge_power);
	float v_fade = smoothstep(0.0, 0.22, UV.y) * smoothstep(1.0, 0.10, UV.y);
	float streak = 0.78 + 0.22 * sin(UV.x * 18.84 + TIME * dust_speed * 2.0) * cos(UV.y * 12.0 - TIME * dust_speed * 3.0);
	ALBEDO = ray_color;
	ALPHA = clamp(fresnel * v_fade * streak * ray_alpha, 0.0, 0.35);
}
