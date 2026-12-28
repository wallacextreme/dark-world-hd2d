shader_type spatial;
render_mode unshaded;
uniform sampler2D weather : repeat_enable, filter_linear_mipmap;
uniform bool subterranean = false;
varying vec2 sea;
void vertex(){sea=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
	vec2 p=floor(sea*40.)/40.;
	vec3 a=texture(weather,p*vec2(.044,.17)+vec2(TIME*.019,.0)).rgb;
	vec3 b=texture(weather,p*vec2(.093,.28)-vec2(TIME*.012,TIME*.027)).rgb;
	float wave=a.r*.54+b.r*.46;
	float x=p.x+(a.r-.5)*1.34;
	float moon=pow(max(0.,cos(x*.4488)),14.);
	float light=exp(-abs(abs(x)-19.62)*1.51)+.51*pow(max(0.,cos((x-5.62)*.4488)),22.);
	vec3 base=mix(vec3(.005,.027,.058),vec3(.016,.105,.14),smoothstep(.26,.83,wave));
	base+=vec3(.124,.325,.46)*smoothstep(.48,.73,wave)*moon;
	base+=vec3(.96,.42,.105)*smoothstep(.41,.71,wave)*light;
	base+=vec3(.12,.26,.28)*b.b*a.b;
	if(!subterranean){
		float ripple=texture(weather,p*vec2(.32,2.12)+vec2(.0,.13*TIME)).g;
		float quay=exp(-abs(p.y-5.71)*.53);
		float torch=pow(.5+.5*cos((x-1.29)*.812),14.);
		base+=vec3(1.,.452,.137)*quay*torch*smoothstep(.31,.78,ripple+.21*wave);
		base+=vec3(.066,.104,.13)*quay*step(.76,ripple);
	}
	if(subterranean){
		// Broken bands of foam at the masonry edges and light under the bridges.
		vec2 q = abs(p);
		vec2 cell = vec2(max(q.x,q.y),min(q.x,q.y));
		float side = min(abs(cell.x-6.),abs(cell.x-12.));
		float rim = min(abs(cell.y-6.),abs(cell.y-2.));
		float d = (cell.x>6. && cell.x<12.) ? min(side,abs(cell.y-2.)) : rim;
		float foam = 1.-smoothstep(.055,.33,abs(d-.58*wave));
		base = mix(vec3(.004,.012,.038),vec3(.008,.093,.124),wave);
		base += vec3(.04,.31,.32)*foam*(.32+.7*b.b);
		base += vec3(.08,.17,.19)*a.b*b.b;
	}
	ALBEDO=base;
}
