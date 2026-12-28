shader_type spatial;
render_mode cull_disabled;

uniform bool cloth = false;
uniform vec3 dye = vec3(1.0);
varying vec3 local_pos;

void vertex() {
	local_pos = VERTEX;
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float breeze = sin(TIME * 1.84 + p.x * 1.7 + p.z);
	float gust = sin(TIME * 3.1 + p.y * 3.0 - p.x * 2.0);
	// The Blender UV weight pins the stems and the top seam in place.
	if (cloth) {
		VERTEX.z += UV.x * (0.11 + 0.074 * gust + 0.045 * breeze);
		VERTEX.x += UV.x * UV.x * 0.085 * breeze;
	} else {
		VERTEX.xz += UV.x * vec2(0.061 * breeze + 0.019 * gust, 0.037 * gust);
	}
}

void fragment() {
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
	vec3 p = floor(local_pos * 36.0);
	float grit = fract(52.982 * fract(dot(p, vec3(0.06711, 0.00584, 0.027))));
	// Keep reflective trim subordinate to the combatants under torch light.
	float terrace = smoothstep(11.5, 14.0, NODE_POSITION_WORLD.x);
	vec3 c = COLOR.rgb;
	if (cloth && c.g < 0.12) { c *= dye; }
	float brass = float(c.r > 0.65 && c.g > 0.26 && c.b < 0.13 && UV.x < 0.01);
	ALBEDO = c * (0.65 + 0.34 * grit);
	ALBEDO *= mix(1.0, 0.45, terrace);
	ROUGHNESS = mix(0.84, 0.56, brass);
	SPECULAR = 0.18;
	METALLIC = brass * 0.19;
	EMISSION = c * (0.067 + 0.096 * UV.x + 0.072 * brass);
}
