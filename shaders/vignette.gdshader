shader_type canvas_item;

uniform float inner_radius : hint_range(0.1, 1.0) = 0.42;
uniform float outer_radius : hint_range(0.4, 1.5) = 1.05;
uniform float darkness : hint_range(0.0, 1.0) = 0.72;
uniform vec4 tint_color : source_color = vec4(0.02, 0.025, 0.05, 1.0);

void fragment() {
	vec2 centered = UV - vec2(0.5);
	centered.x *= 1.15;
	float dist = length(centered) * 1.4142;
	float vig = smoothstep(inner_radius, outer_radius, dist);
	COLOR = vec4(tint_color.rgb, vig * darkness);
}
