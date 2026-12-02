shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec4 core_color : source_color = vec4(1.0, 0.94, 0.78, 1.0);
uniform vec4 edge_color : source_color = vec4(1.0, 0.42, 0.18, 1.0);
uniform float hdr_emission : hint_range(0.0, 6.0) = 2.2;
uniform float swipe_progress : hint_range(0.0, 1.4) = 0.75;
uniform float trail_length : hint_range(0.15, 0.9) = 0.48;
uniform float erosion_progress : hint_range(0.0, 1.0) = 0.0;
uniform float opacity : hint_range(0.0, 1.0) = 0.95;

float hash21(vec2 p) {
	p = fract(p * vec2(234.34, 435.345));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}

void fragment() {
	float lead = swipe_progress;
	float tail = lead - trail_length;
	float in_arc = smoothstep(tail, lead - 0.06, UV.x) * (1.0 - smoothstep(lead, lead + 0.04, UV.x));

	// Sharp outer blade crest + sparking eroded inner trail
	float blade_profile = smoothstep(0.12, 0.92, UV.y);
	float spark = hash21(floor(UV * vec2(32.0, 12.0)) + floor(TIME * 18.0));
	float dissolve = smoothstep(erosion_progress * 1.05, erosion_progress * 1.05 + 0.15, blade_profile * 0.75 + spark * 0.35);

	float alpha_val = in_arc * blade_profile * dissolve * opacity;
	if (alpha_val < 0.01) {
		discard;
	}
	vec3 col = mix(edge_color.rgb, core_color.rgb, smoothstep(0.45, 0.98, UV.y) * smoothstep(tail, lead, UV.x));
	ALBEDO = col * hdr_emission;
	ALPHA = alpha_val;
}
