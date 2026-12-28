shader_type spatial;
render_mode blend_add,unshaded,cull_disabled,depth_draw_never,fog_disabled;
uniform vec4 tint : source_color;
void fragment(){
	float u = (UV.x-.5)/(0.4+.66*UV.y);
	float edge = (1.-smoothstep(.04,.47,abs(u)))*smoothstep(.0,.23,UV.y)*(1.-smoothstep(.69,1.,UV.y));
	vec2 cell = UV*vec2(14.,24.)+vec2(.24*sin(TIME*.51+UV.y*7.),TIME*.35);
	float seed = fract(sin(dot(floor(cell),vec2(12.73,41.21)))*4375.);
	float dust = smoothstep(.78,1.,seed)*(1.-smoothstep(.01,.051,length(fract(cell)-.5)));
	ALBEDO = tint.rgb;
	ALPHA = edge*(.083+.029*sin(u*41.)+.012*sin(u*112.)+dust*.74);
}
