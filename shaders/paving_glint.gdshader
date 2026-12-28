shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never;
uniform sampler2D weather : repeat_enable,filter_linear_mipmap;
varying vec2 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
	vec2 q=floor(p*48.)/48.;
	vec3 ripple=texture(weather,q*vec2(.99,4.14)).rgb;
	vec3 cloud=texture(weather,q*.46).rgb;
	vec2 offset=UV*2.-1.;
	offset.x+=.21*(ripple.g-.5)+.32*(cloud.r-.5);
	float beam=exp(-abs(offset.x)*6.)*(1.-smoothstep(.02,1.,abs(offset.y)));
	float band=fract(q.y*2.57);
	float n=fract(52.982*fract(dot(floor(q*48.),vec2(.06711,.00584))));
	float value=.53*ripple.r+.23*cloud.r+.09*n+.15*ripple.b;
	float glint=.066+.24*smoothstep(.39,.69,value)+1.65*smoothstep(.5,.69,value);
	ALBEDO=vec3(1.,.363,.059)*(1.+.068*sin(TIME*3.17+q.x));
	ALPHA=beam*glint*smoothstep(0.,.11,band)*2.18*(.47+1.1*n);
}
