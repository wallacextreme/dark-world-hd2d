shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec4 shard_color : source_color = vec4(0.32, 0.80, 1.0, 1.0);
uniform vec4 flash_color : source_color = vec4(1.0, 0.82, 0.36, 1.0);
uniform float shatter_progress : hint_range(0.0, 1.0) = 0.0;
uniform float hdr_emission : hint_range(0.0, 6.0) = 1.9;
uniform float explosion_radius : hint_range(0.2, 4.5) = 2.2;
uniform float opacity : hint_range(0.0, 1.0) = 0.88;

void vertex() {
	float len_v = max(length(VERTEX), 0.001);
	vec3 radial = VERTEX / len_v;
	float arch = shatter_progress * (1.0 - shatter_progress * 0.45);
	VERTEX += radial * (shatter_progress * explosion_radius) + vec3(0.0, arch * 0.62, 0.0);
}

void fragment() {
	vec3 n = normalize(NORMAL);
	vec3 v = normalize(VIEW);
	float fresnel = pow(1.0 - abs(dot(n, v)), 1.6);
	float facet = 0.55 + 0.45 * abs(dot(n, normalize(vec3(0.4, 0.7, 0.5))));
	float erosion = 1.0 - smoothstep(0.38, 1.0, shatter_progress);
	float crystal_edge = clamp(0.28 + fresnel * 0.72, 0.0, 1.0);
	float a = crystal_edge * erosion * opacity * facet;
	if (a < 0.01) {
		discard;
	}
	vec3 col = mix(flash_color.rgb, shard_color.rgb, smoothstep(0.0, 0.42, shatter_progress));
	// Softly cap emission so shattered glass facets stay crisp blue-gold instead of clipping flat white
	ALBEDO = min(col * hdr_emission * (0.72 + 0.45 * fresnel), vec3(2.2));
	ALPHA = a;
}
