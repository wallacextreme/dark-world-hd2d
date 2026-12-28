shader_type spatial;
render_mode cull_disabled;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
instance uniform vec4 dye : source_color;
instance uniform float repeats = 12.0;
instance uniform float aged = 0.0;
void fragment(){
	vec2 uv = vec2(UV.x*repeats,UV.y);
	vec3 stains = texture(weather,uv*vec2(.23,.16)).rgb;
	vec2 tiles = uv*vec2(10.,8.);
	vec2 gap = abs(fract(tiles)-.5);
	float grout = smoothstep(.37,.49,max(gap.x,gap.y));
	vec2 p = abs(fract(uv)-.5);
	float d = p.x*.76+p.y;
	float gold = max(1.-smoothstep(.024,.057,abs(d-.26)),1.-smoothstep(.012,.032,abs(p.y-.386)));
	float chip = fract(52.982*fract(dot(floor(tiles),vec2(.06711,.00584))));
	vec3 c = mix(dye.rgb,vec3(.58,.325,.115),gold);
	c = mix(c,dye.rgb*2.7,1.-smoothstep(.064,.11,d));
	c *= (.47+.64*chip+.44*stains.r)*(1.-.42*grout);
	ALBEDO = mix(c,vec3(.067,.106,.071),aged*smoothstep(.39,.69,stains.r));
	ROUGHNESS = .88-.23*gold+.09*stains.g;
	EMISSION = ALBEDO*.16;
}
