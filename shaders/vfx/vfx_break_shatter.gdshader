shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec4 shard_color : source_color = vec4(0.55, 0.92, 1.0, 1.0);
uniform vec4 flash_color : source_color = vec4(1.0, 0.88, 0.42, 1.0);
uniform float shatter_progress : hint_range(0.0, 1.0) = 0.0;
uniform float hdr_emission : hint_range(0.0, 6.0) = 2.6;
uniform float explosion_radius : hint_range(0.2, 4.5) = 2.2;
uniform float opacity : hint_range(0.0, 1.0) = 0.95;

void vertex() {
	float len_v = max(length(VERTEX), 0.001);
	vec3 radial = VERTEX / len_v;
	float arch = shatter_progress * (1.0 - shatter_progress * 0.45);
	VERTEX += radial * (shatter_progress * explosion_radius) + vec3(0.0, arch * 0.55, 0.0);
}

void fragment() {
	float fresnel = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 1.5);
	float erosion = 1.0 - smoothstep(0.45, 1.0, shatter_progress);
	float crystal_edge = clamp(0.42 + fresnel * 0.65, 0.0, 1.0);
	float a = crystal_edge * erosion * opacity;
	if (a < 0.01) {
		discard;
	}
	vec3 col = mix(flash_color.rgb, shard_color.rgb, smoothstep(0.0, 0.55, shatter_progress));
	ALBEDO = col * hdr_emission;
	ALPHA = a;
}
