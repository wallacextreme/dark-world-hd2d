shader_type spatial;
uniform sampler2D relief: filter_linear_mipmap,repeat_enable;
#include "res://shaders/vesper.gdshaderinc"
uniform sampler2D weather : filter_linear_mipmap,repeat_enable;
uniform sampler2D shade_atlas: filter_linear,repeat_disable;
uniform int district=0;
varying vec2 pos;
void vertex(){
	pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
}
float salt(vec2 p) {
	return fract(52.982*fract(dot(p,vec2(.06711,.00584))));
}
void fragment(){
	vec2 p=floor(pos*72.)/72.;
	vec3 broad=texture(weather,p*.31).rgb;
	vec3 chips=texture(weather,p*1.67).rgb;
	vec2 stone=(p+.034*(chips.rg-.5))*vec2(1.47,2.57);
	stone.x+=mod(floor(stone.y),2.)*.5;
	vec2 id=floor(stone);
	float v=salt(id);
	vec2 d=fract(stone)-.5;
	vec2 edge=abs(d);
	float rim=max(edge.x,edge.y)+.17*max(0.,edge.x+edge.y-.79)+.043*(chips.b-.4);
	float gap=smoothstep(.448,.512,rim);
	float pits=salt(floor(p*72.));
	float wet=smoothstep(.31,.72,broad.g*.71+chips.r*.29);
	vec3 base=mix(vec3(.067,.068,.096),vec3(.24,.186,.166),v*.76);
	if(district==2){base*=vec3(.74,.87,.97);}
	base*=.51+.55*chips.g+.45*broad.r+.24*pits;
	base*=1.-.8*gap;
	float bevel=smoothstep(.38,.463,rim)*(1.-gap);
	base+=vec3(.061,.052,.04)*bevel*step(d.y,-.34);
	vec4 fill=town_light(vec3(pos.x, district==0 ? 1.5 : 0.,pos.y),district);
	// Each row contains ambient, sky and lamp visibility baked in Blender.
	vec2 center=district==0 ? vec2(-60.,25.) : (district==1 ? vec2(-.8,-.6) : vec2(0.));
	vec2 local=(pos-center)/vec2(25.6,14.4)+.5;
	vec2 fade=smoothstep(vec2(0.),vec2(.055),min(local,1.-local));
	vec3 vis=mix(vec3(1.),texture(shade_atlas,vec2(local.x,(local.y+float(district))/3.)).rgb,fade.x*fade.y);
	float contact=.26+.74*vis.r;
	float shadow=contact*(.56+.44*vis.g)*(.48+.52*vis.b);
	vec4 relief_map=texture(relief,p*.52);
	base*=.53+.8*relief_map.r+.16*relief_map.a;
	base+=vec3(.066,.048,.032)*smoothstep(.65,.83,relief_map.r)*(1.-gap);
	if(district==1){
		float radius=length(pos-center);
		float border=1.-smoothstep(.178,.206,abs(radius-3.94));
		vec3 glaze=mix(vec3(.009,.029,.081),vec3(.042,.116,.234),relief_map.r);
		base=mix(base,glaze*(1.-.6*gap),border);
		wet=mix(wet,.79,border);
	}
	ALBEDO=base*(1.-.31*wet)*fill.a*shadow;
	vec2 detail=normalize(d+.0001)*.26*bevel+.13*(chips.rg-.5);
	detail+=.37*(texture(relief,p*.52+vec2(.008,0.)).ra-relief_map.ra);
	NORMAL_MAP=vec3(.5+detail,1.);
	ROUGHNESS=clamp(.74-.49*wet+.18*gap+.41*(relief_map.a-.5),.16,1.);
	SPECULAR=.51*shadow;
	EMISSION=base*(vec3(.016,.028,.058)+fill.rgb*.65*(.46+.54*vis.b))*fill.a*contact;
}
