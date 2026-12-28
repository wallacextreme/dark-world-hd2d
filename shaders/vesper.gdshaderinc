uniform sampler2D bounced : filter_linear,repeat_disable;
vec4 town_light(vec3 world, int index){
	vec3 center=index==0 ? vec3(-60.,1.5,25.) : (index==1 ? vec3(-.8,0.,-.6) : vec3(0.));
	vec3 p=world-center;
	vec2 uv=p.xz/vec2(32.,19.2)+.5;
	float edge=max(abs(uv.x-.5),abs(uv.y-.5));
	float weight=1.-smoothstep(.43,.49,edge);
	uv=clamp(uv,vec2(.008),vec2(.992));
	uv.y=(uv.y+float(index*2))/6.;
	vec4 a=texture(bounced,uv);
	vec4 b=texture(bounced,uv+vec2(0.,1./6.));
	float height=smoothstep(0.,2.5,p.y);
	vec3 indirect=mix(a.rgb,b.rgb,height)*(1.-smoothstep(2.5,5.5,p.y));
	return vec4(indirect*weight,mix(1.,a.a,weight*(1.-height)));
}
