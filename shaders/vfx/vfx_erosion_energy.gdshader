shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec4 core_color : source_color = vec4(1.0, 0.85, 0.45, 1.0);
uniform vec4 edge_color : source_color = vec4(1.0, 0.32, 0.12, 1.0);
uniform float hdr_emission : hint_range(0.0, 6.0) = 1.8;
uniform float erosion_progress : hint_range(0.0, 1.0) = 0.0;
uniform float edge_width : hint_range(0.02, 0.45) = 0.16;
uniform float fresnel_power : hint_range(0.2, 5.0) = 1.6;
uniform vec2 scroll_speed = vec2(0.45, -1.10);
uniform float noise_scale : hint_range(1.0, 16.0) = 5.5;
uniform float opacity : hint_range(0.0, 1.0) = 0.92;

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

float fbm(vec2 p) {
	float v = 0.0;
	v += 0.58 * value_noise(p);
	v += 0.30 * value_noise(p * 2.07 + vec2(5.2, 1.3));
	v += 0.12 * value_noise(p * 4.13 + vec2(1.7, 9.2));
	return v;
}

void fragment() {
	vec2 scrolled_uv = UV * vec2(noise_scale, noise_scale * 0.85) + scroll_speed * TIME;
	float n = fbm(scrolled_uv);

	// Soft vertical taper so ends dissolve cleanly without hard caps
	float v_fade = smoothstep(0.0, 0.16, UV.y) * smoothstep(1.0, 0.78, UV.y);
	float fresnel = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), fresnel_power);
	float mask = clamp(n * 0.82 + fresnel * 0.28, 0.0, 1.0) * v_fade;

	float cutoff = erosion_progress * 1.05;
	float body = smoothstep(cutoff, cutoff + 0.08, mask);
	float ember = smoothstep(cutoff - edge_width, cutoff + 0.02, mask) - body;

	vec3 col = mix(edge_color.rgb, core_color.rgb, smoothstep(0.35, 0.90, mask));
	vec3 final_col = col * body + edge_color.rgb * ember * 1.6;
	float a = clamp((body + ember) * opacity, 0.0, 1.0);
	if (a < 0.01) {
		discard;
	}
	ALBEDO = final_col * hdr_emission;
	ALPHA = a;
}
