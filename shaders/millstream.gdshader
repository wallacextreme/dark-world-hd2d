shader_type spatial;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
varying vec2 river;
void vertex(){
	river=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
}
void fragment(){
	vec2 uv=floor(river*42.)/42.;
	float eddy=texture(grain,uv*.21+vec2(TIME*.09,0.)).r;
	float wave=texture(grain,uv*vec2(.19,1.25)+vec2(TIME*.19,eddy*.45)).g;
	float foam=smoothstep(.67,.85,wave+.23*eddy);
	float bank=smoothstep(2.6,4.,abs(uv.y-12.)+eddy*.53);
	ALBEDO=mix(vec3(.012,.061,.11),vec3(.055,.32,.35),eddy);
	EMISSION=vec3(.13,.39,.45)*(foam*(.27+bank)+.18*wave);
	ROUGHNESS=.29;
}
