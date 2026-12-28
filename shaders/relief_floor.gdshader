shader_type spatial;
render_mode unshaded, blend_mul, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D visibility_map : filter_linear_mipmap, repeat_disable;
uniform sampler2D finish : filter_linear_mipmap, repeat_enable;
uniform vec4 bounds;
uniform vec3 tint;
uniform float indoor;
uniform vec2 source;
uniform vec4 wash : source_color;
uniform bool wood;
uniform bool damp;
uniform float sand;
uniform bool procedural;
uniform vec4 openings;
uniform float accents;
varying vec2 pos;
void vertex(){
	pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
}
void fragment(){
	vec2 uv=(pos-bounds.xy)/bounds.zw;
	vec4 grain=texture(finish,pos*.44);
	vec4 strata=texture(finish,pos*.13);
	vec3 vis;
	if(procedural){
		vec2 p=(uv-.5)*bounds.zw;
		vec2 door=1.-smoothstep(vec2(1.24),vec2(1.88),abs(p));
		vec4 wall=exp(-1.85*(5.12+vec4(p.y,-p.x,-p.y,p.x)))*(1.-openings*door.xyxy);
		float edge=clamp(dot(wall,vec4(1.)),0.,1.);
		vec2 delta=vec2(abs(p.x)-3.3,p.y+3.3);
		float contact=accents*exp(-dot(delta,delta)*1.2);
		vis=vec3(1.-.74*edge,1.-contact,1.-.56*edge-.34*contact);
	}else{
		vis=texture(visibility_map,uv).rgb;
	}
	float occlusion=(1.-vis.r)*.67+(1.-vis.g)*mix(.24,.06,indoor)+(1.-vis.b)*.28;
	float mottling=(strata.r-.5)*.37+(grain.a-.5)*.33+(grain.r-.5)*.48;
	float flecks=smoothstep(.61,.83,grain.b)*smoothstep(.43,.72,strata.a);
	vec3 stone=vec3(1.05+mottling)+tint*(.08+.37*flecks);
	vec3 dust=vec3(1.03+mottling*.66+.23*(grain.a-.5))+vec3(.24,.13,.05)*flecks;
	vec2 texel=floor(pos*60.)/60.;
	vec4 grit=texture(finish,texel*1.37);
	float chips=smoothstep(.65,.85,grit.a);
	float vein=1.-smoothstep(.001,.034,abs(.56-strata.r-.15*(grain.r-.5)));
	stone*=.91+.17*grit.r-.21*chips;
	stone+=tint*vein*.19;
	if(wood){
		float fibre=texture(finish,texel*vec2(.18,1.27)+strata.g*.065).g;
		stone*=vec3(1.09,1.,.93)*(.65+.72*fibre);
	}
	if(damp){
		float pool=smoothstep(.48,.74,strata.b*.68+grain.r*.32);
		stone*=mix(vec3(1.),vec3(.67,.84,1.06),pool);
		stone+=pool*vec3(.34,.65,.78)*smoothstep(.54,.77,grit.g);
	}
	float furrow=sin(pos.y*31.+strata.g*19.+grain.r*2.);
	dust*=.92+.13*grit.r+.09*furrow-.29*chips;
	if(indoor>.5){
		vec2 delta=(pos-source)*vec2(.71,.38);
		stone+=wash.rgb*exp(-dot(delta,delta))*(.48+grit.a*.42);
	}
	// Raking window light and cooler edges give the centre aisle a clear silhouette.
	vec2 centered=abs(uv*2.-1.);
	float edge_falloff=smoothstep(.48,1.,max(centered.x,centered.y));
	if(indoor>.5){
		vec2 pane=vec2(pos.y-.36*pos.x,(abs(pos.x)-3.)*.54);
		float field=exp(-.48*dot(pane,pane));
		float bars=smoothstep(.035,.17,abs(fract(pane.x*1.12)-.5));
		stone+=field*bars*(.36+.39*grain.g)*mix(wash.rgb,vec3(.33,.54,.95),step(0.,pos.x));
	}else{
		stone+=.16*vec3(.39,.76,1.)*smoothstep(.52,.74,strata.r);
	}
	stone*=mix(vec3(1.),vec3(.64,.73,.87),edge_falloff);
	dust*=1.-.31*edge_falloff;
	ALBEDO=mix(stone,dust,sand)*mix(vec3(1.),vec3(.29,.36,.46),min(occlusion,1.));
	ALPHA=1.;
}
