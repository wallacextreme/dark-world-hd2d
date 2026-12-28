shader_type spatial;
render_mode cull_disabled;
uniform sampler2D weather : filter_linear_mipmap,repeat_enable;
varying vec2 projection;

instance uniform vec4 accent : source_color = vec4(0.18,0.86,1.,1.);
instance uniform bool inlay = false;
instance uniform bool foliage = false;
varying vec3 local;

void vertex(){
	vec3 axis = abs(NORMAL);
	projection = axis.y > max(axis.x,axis.z) ? VERTEX.xz : vec2(axis.x > axis.z ? VERTEX.z : VERTEX.x, VERTEX.y);
	local = VERTEX;
	if (foliage) {
		float x = (MODEL_MATRIX * vec4(VERTEX,1.)).x;
		VERTEX.x += UV.x * (0.056 * sin(1.9 * TIME + x) + 0.025 * sin(4.1 * TIME + x * 2.7));
	}
}

void fragment(){
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
	vec3 c = COLOR.rgb;
	vec3 p = floor(local * 40.);
	float fleck = fract(52.982 * fract(dot(p, vec3(.06711,.00584,.027))));
	float brass = float(c.r > .65 && c.b < .12);
	bool crystal = c.g > .71 && c.b > .7;
	bool glass = !foliage && UV.x > .95;
	float pulse = .85 + .15 * sin(TIME * 2.3 + local.y * 3.);
	if (crystal) { c = mix(c,accent.rgb,.86); }
	if (glass) { c = mix(c,accent.rgb,.25); }
	if (inlay) {
		c = mix(vec3(0.086,0.052,0.036),mix(vec3(0.34,0.185,0.069),accent.rgb,0.12),brass);
		c *= .63 + fleck * .49;
		brass = 0.0;
	}
	// Dominant-face projection keeps relief in model space, including rotated props.
	vec3 patina = texture(weather,projection*.44).rgb;
	float timber = float(c.r>c.g*1.75 && c.b<c.g*.72 && c.r<.64);
	float mineral = float(abs(c.r-c.g)<.13 && abs(c.g-c.b)<.17);
	float pores = mix(patina.r,patina.g,timber);
	c *= .53+.91*pores;
	c += mineral*patina.b*(c*.24+vec3(.008,.009,.012));
	ALBEDO = c * (.69 + .36 * fleck);
	ROUGHNESS = .87 - .43 * brass;
	METALLIC = brass * .26;
	ROUGHNESS = clamp(ROUGHNESS+.3*(patina.r-.5),.26,1.0);
	EMISSION = c * (crystal ? 1.42 * pulse : (glass ? .88 : .105 + .08 * brass));
}
