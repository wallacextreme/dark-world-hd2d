shader_type spatial;
uniform sampler2D relief: filter_linear_mipmap,repeat_enable;
render_mode cull_disabled;
#include "res://shaders/vesper.gdshaderinc"
uniform bool weathered=false;
uniform int bounce_area=-1;
varying vec3 bounce_point;
uniform sampler2D weather : filter_linear_mipmap,repeat_enable;
varying vec2 projection;

instance uniform float shelter = 1.0;
instance uniform vec3 hue = vec3(1.0);
instance uniform float wheel = 0.;
instance uniform float spin = 0.;
instance uniform bool afloat = false;
instance uniform bool paving = false;
varying vec3 point;
varying float phase;

void vertex(){
	vec3 axis = abs(NORMAL);
	projection = axis.y > max(axis.x,axis.z) ? VERTEX.xz : vec2(axis.x > axis.z ? VERTEX.z : VERTEX.x, VERTEX.y);
	point = VERTEX;
	if(wheel!=0.){
		float a=TIME*wheel;
		mat2 rotation=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
		VERTEX.xy=rotation*VERTEX.xy;
		NORMAL.xy=rotation*NORMAL.xy;
	}
	if(spin!=0.){
		float a = TIME*spin;
		VERTEX.xz = mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a))) * VERTEX.xz;
		NORMAL.xz = mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a))) * NORMAL.xz;
	}
	vec3 p = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	bounce_point=p;
	phase = dot(MODEL_MATRIX[3].xz, vec2(.61,.21));
	if(afloat){
		VERTEX.y += .073*sin(TIME*1.57+phase)+.024*point.x*sin(TIME*.91+phase);
	}
	float gust = sin(TIME * 1.51 + p.x*.78 + p.z*.26);
	float rustle = sin(TIME*3.55 + dot(p,vec3(2.1,1.42,-1.3)));
	float bend = UV.x*shelter;
	VERTEX.xz += bend*vec2(.085*gust+.022*rustle,.026*rustle);
	VERTEX.y -= bend*.014*gust*gust;
}

void fragment(){
	// Cut away the rigging as the camera crosses the water, keeping the hull.
	if(afloat && point.y>1.23){
		float coverage=smoothstep(9.8,14.0,CAMERA_POSITION_WORLD.z-MODEL_MATRIX[3].z);
		float threshold=fract(dot(floor(FRAGCOORD.xy),vec2(.75487766,.56984029)));
		if(coverage<=threshold){ discard; }
	}
	if(!FRONT_FACING){ NORMAL = -NORMAL; }
	vec3 c = COLOR.rgb;
	vec3 p = floor(point*46.0);
	float grain = fract(52.982*fract(dot(p,vec3(.06711,.00584,.027))));
	float green = step(c.r*1.08,c.g)*step(c.b*.97,c.g);
	float brass = float(c.r>.32 && c.g>.13 && c.b<.25);
	float glass = float(c.r>.95 && c.g>.35 && c.g<.5 && c.b<.14);
	vec3 paint = mix(c,c*hue,green);
	float dusk = mix(.54,1.,smoothstep(0.,.41,point.y));
	// Dominant-face projection keeps relief in model space, including rotated props.
	vec3 patina = texture(weather,projection*.44).rgb;
	float timber = float(c.r>c.g*1.75 && c.b<c.g*.72 && c.r<.64);
	float mineral = float(abs(c.r-c.g)<.13 && abs(c.g-c.b)<.17);
	float pores = mix(patina.r,patina.g,timber);
	paint *= .53+.91*pores;
	// Grain follows the long axis of the timber. Stone gets a finer stipple.
	vec2 grain_uv=projection*vec2(2.13,.19)+patina.r*.056;
	float rings=texture(weather,grain_uv).g;
	paint *= 1.+(rings-.5)*.47*timber+(grain-.5)*.18*mineral;
	paint += mineral*patina.b*(paint*.24+vec3(.008,.009,.012));
	ALBEDO = paint * (.75+.37*grain) * mix(1.,dusk,green);
	ROUGHNESS = .91 - .39*brass;
	SPECULAR = .19;
	METALLIC = .34*brass;
	float fire = 1.36 + .096*sin(4.*TIME+phase) + .044*sin(11.*TIME+phase);
	ROUGHNESS = clamp(ROUGHNESS+.3*(patina.r-.5),.26,1.0);
	EMISSION = paint * mix(.067 + .074 * green + .034*brass,fire,glass);
	if(c.g>.9 && c.b>.9 && c.r<.22){
		EMISSION = c*(1.2+.3*sin(TIME*1.8+phase+point.y));
	}
	if(paving){
		ALBEDO *= .54;
		METALLIC = .0;
		ROUGHNESS = .94;
		EMISSION *= .22;
	}
	if(bounce_area>=0 || weathered){
		vec4 fill=vec4(.04,.027,.015,mix(.46,1.,smoothstep(.0,.65,point.y)));
		if(bounce_area>=0){fill=town_light(bounce_point,bounce_area);}
		vec4 finish=texture(relief,projection*.63);
		if(weathered){
			vec3 facets=texture(relief,projection*1.84).rgb;
			float ridge=smoothstep(.59,.82,facets.r);
			ALBEDO*=1.+(facets.g-.5)*.54*timber+mineral*(ridge-.19)*.44;
			ALBEDO+=green*vec3(.055,.094,.021)*ridge;
			ROUGHNESS=clamp(ROUGHNESS-.23*green*facets.b,.3,1.);
			EMISSION+=paint*green*.11*finish.g;
		}
		float oxide=brass*(1.-glass)*smoothstep(.52,.76,finish.b);
		ALBEDO*=mix(.44,1.,fill.a)*(1.+.89*timber*(finish.g-.5)+.65*mineral*(finish.r-.5));
		ALBEDO=mix(ALBEDO,vec3(.026,.129,.116)*fill.a,oxide*.69);
		METALLIC*=1.-oxide;
		ROUGHNESS=clamp(ROUGHNESS+.34*(finish.a-.5)-.2*brass+.32*oxide,.2,1.);
		SPECULAR+=.23*brass*(1.-oxide);
		EMISSION+=paint*fill.rgb*.62;
		if(glass>0.0){
			float shade=.61+.33*patina.r+.14*sin(8.*point.x+phase);
			EMISSION*=shade*vec3(.94,.72,.51);
		}
	}
	if(green>0.0){
		BACKLIGHT = paint*.38;
	}
}
