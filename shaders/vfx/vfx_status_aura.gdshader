shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec4 aura_color : source_color = vec4(0.35, 0.82, 1.0, 1.0);
uniform float hdr_emission : hint_range(0.2, 3.0) = 1.35;
uniform float rotation_speed : hint_range(-4.0, 4.0) = 0.85;
uniform float opacity : hint_range(0.0, 0.8) = 0.44;
uniform float ring_count : hint_range(4.0, 24.0) = 12.0;

void fragment() {
	vec2 centered = UV - vec2(0.5);
	float r = length(centered) * 2.0;
	if (r > 0.98 || r < 0.25) {
		discard;
	}
	float ang = atan(centered.y, centered.x) + TIME * rotation_speed;
	float outer_ring = smoothstep(0.06, 0.0, abs(r - 0.86));
	float inner_ring = smoothstep(0.05, 0.0, abs(r - 0.56));
	float rune_ticks = smoothstep(0.25, 0.75, sin(ang * ring_count)) * smoothstep(0.14, 0.0, abs(r - 0.71));
	float pulse = 0.78 + 0.22 * sin(TIME * 3.2);
	float alpha_val = clamp((outer_ring + inner_ring * 0.75 + rune_ticks * 0.8) * opacity * pulse, 0.0, 0.65);
	if (alpha_val < 0.01) {
		discard;
	}
	ALBEDO = aura_color.rgb * hdr_emission;
	ALPHA = alpha_val;
}
