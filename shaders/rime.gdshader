shader_type spatial;
uniform sampler2D weather : repeat_enable,filter_linear_mipmap;
uniform bool underground = false;
varying vec3 pos;
void vertex(){pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
	vec2 p = floor((pos.xz+pos.y*vec2(.56,.88))*50.)/50.;
	vec3 n = texture(weather,p*.15).rgb;
	vec3 dust = texture(weather,p*.63).rgb;
	float wear = n.r*.69+dust.r*.31;
	float lane = min(abs(p.y),min(abs(p.x),abs(abs(p.x)-12.)));
	if (p.y>8.) lane=min(abs(p.x),abs(p.y-25.));
	vec2 bricks = p*vec2(1.51,2.65);
	bricks.x += .5*mod(floor(bricks.y),2.);
	float variation = fract(dot(floor(bricks),vec2(.739,.391)));
	vec2 d=abs(fract(bricks)-.5);
	float grout=smoothstep(.416,.49,max(d.x,d.y));
	vec3 stone=vec3(.183,.208,.26)*(.49+.52*variation+.41*dust.r)*(1.-.57*grout);
	float frost=smoothstep(.52,.86,wear+.21*lane);
	vec3 snow=vec3(.66,.80,.96)*(.65+.46*wear+.09*dust.b);
	ALBEDO=mix(stone,snow,frost);
	// Snow rests between the stones. The sheltered river bank thaws into moss.
	float garden=smoothstep(14.,22.,p.y);
	vec3 moss=mix(vec3(.046,.082,.049),vec3(.33,.37,.105),wear)*(.54+dust.g);
	ALBEDO=mix(ALBEDO,mix(stone*vec3(1.42,1.19,.81),moss,frost),garden);
	ROUGHNESS=.81+.1*frost;
	if(p.y>8. && p.y<16. && !underground && pos.y>-.1){
		float plank=floor(p.y*3.);
		float grain=texture(weather,p*vec2(.17,3.4)).g;
		ALBEDO=vec3(.36,.185,.097)*(.47+grain+.29*fract(plank*.47))*(.39+.61*step(.068,fract(p.y*3.)));
	}

	if(underground){
		ALBEDO=mix(vec3(.026,.065,.14),vec3(.107,.285,.38),wear)+vec3(.14,.24,.29)*n.b*dust.r;
		EMISSION=vec3(.015,.136,.16)*n.b*dust.g;
		ALBEDO*=.36+.64*smoothstep(-2.5,0.,pos.y);
		ROUGHNESS=.29+dust.r*.33;
		float roots=smoothstep(16.,25.,-p.x);
		float path=smoothstep(1.45,2.72,abs(abs(p.y)-6.)+.82*wear);
		ALBEDO=mix(ALBEDO,mix(stone*vec3(.52,1.,.86),moss,path),roots);
		EMISSION+=vec3(.025,.11,.059)*roots*n.b;
		ROUGHNESS+=roots*.21;
	}
	// Higher streets use worn pavers with staggered joints and hammered brass borders.
	if(pos.y>1.42){
		vec2 st=pos.xz*vec2(1.2,1.82);
		st.x+=.5*mod(floor(st.y),2.);
		vec2 q=fract(st)-.5;
		float cell=fract(dot(floor(st),vec2(.431,.827)));
		float lip=max(abs(q.x),abs(q.y))+.047*(dust.r-.5);
		float cut=smoothstep(.425,.493,lip);
		vec3 base=underground ? vec3(.047,.096,.149) : vec3(.249,.173,.125);
		vec3 tile=base*(.63+.37*cell+.52*wear+.25*dust.g);
		float verge=abs(abs(pos.z-(underground?0.:25.))-1.65);
		float trim=1.-smoothstep(.035,.057,abs(verge-.094));
		tile=mix(tile,moss*.49,smoothstep(.65,.91,n.r+.18*dust.g)*(.3+cut*.6));
		ALBEDO=mix(tile*(1.-.65*cut),vec3(.46,.254,.084),trim*.79);
		ROUGHNESS=.63+.24*dust.g-.24*trim;
		METALLIC=.34*trim;
		vec2 slope=normalize(q+vec2(.0001))*.32*smoothstep(.36,.46,lip)*(1.-cut);
		NORMAL_MAP=vec3(.5+slope+.092*(dust.rg-.5),1.);
		EMISSION*=.21;
	}
}
