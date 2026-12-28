shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, fog_disabled;

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = dot(p,p);
	ALBEDO = vec3(1.0, 0.39, 0.095);
	ALPHA = (0.32 * exp(-6.0*r) + 0.66 * exp(-42.0*r)) * (1.0 - smoothstep(0.55, 1.0, r));
}
