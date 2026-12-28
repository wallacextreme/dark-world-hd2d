shader_type spatial;
render_mode unshaded, depth_draw_never;
void fragment(){
	float distance_to_center=length(2.*UV-1.);
	ALBEDO=vec3(.005,.004,.019);
	ALPHA=.68*(1.-smoothstep(.18,1.,distance_to_center));
}
