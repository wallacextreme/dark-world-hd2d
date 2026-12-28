shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0);
uniform float tier = 1.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float aa = max(fwidth(r), 0.006);
	float ring = 1.0 - smoothstep(0.009, 0.009 + aa, abs(r - 0.82));
	float inner = 1.0 - smoothstep(0.006, 0.006 + aa, abs(r - 0.65));
	float angle = atan(p.y, p.x + 0.00001);
	float arc = smoothstep(-0.4, 0.25, cos(angle * 3.0 - TIME * 1.6));
	float marks = smoothstep(0.72, 0.94, cos(angle * 12.0 + TIME * 1.2));
	marks *= 1.0 - smoothstep(0.035, 0.035 + aa, abs(r - 0.735));
	float halo = max(0.0, 1.0 - r) * (0.24 + 0.055 * sin(TIME * 3.0));
	ALBEDO = tint.rgb * (1.1 + tier * 0.22);
	ALPHA = clamp(halo + ring * (0.35 + 0.55 * arc) + inner * (1.0 - arc) + marks, 0.0, 1.0);
}
