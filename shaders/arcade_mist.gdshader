shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled;
uniform sampler2D weather : repeat_enable,filter_linear_mipmap;
uniform vec3 tint : source_color;
uniform float thickness=.36;
varying vec2 air;
void vertex(){
	air=(MODEL_MATRIX*vec4(VERTEX,1.)).xy;
}
void fragment(){
	vec2 p=air*vec2(.061,.153);
	float n=texture(weather,p+vec2(.013*TIME,0.)).r;
	float wisps=texture(weather,p*vec2(1.19,2.51)-vec2(.023*TIME,n*.27)).g;
	vec2 edge=abs(UV*2.-1.);
	ALBEDO=tint;
	ALPHA=thickness*(.36+.7*n+.39*wisps)*(1.-smoothstep(.16,1.,edge.y))*(1.-smoothstep(.62,1.,edge.x));
}
