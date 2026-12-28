shader_type spatial;
render_mode cull_disabled;

uniform bool stream = false;
varying vec2 local;

void vertex() {
	local = VERTEX.xz;
	if (stream) {
		float t = 0.5 - VERTEX.y;
		VERTEX.x += 0.63 + 0.58 * t;
		VERTEX.y = 1.47 + 0.37 * t - 1.27 * t * t;
	}
}

void fragment() {
	if (stream) {
		float sparkle = sin(35.0 * UV.y - TIME * 12.0 + 2.0 * sin(18.85 * UV.x));
		ALBEDO = vec3(0.14, 0.36, 0.52);
		EMISSION = vec3(0.14, 0.38, 0.58) * (0.33 + smoothstep(0.4, 1.0, sparkle));
	} else {
		// Fold the pool into eight sectors to find the nearest jet impact.
		float angle = mod(atan(local.y, local.x) + 0.392699, 0.785398) - 0.392699;
		vec2 delta = length(local) * vec2(cos(angle), sin(angle)) - vec2(1.21, 0.0);
		float d = length(delta);
		float wave = sin(46.0 * d - TIME * 6.0 + sin(local.y * 21.0));
		float crest = smoothstep(0.75, 1.0, wave) * (1.0 - smoothstep(0.04, 0.52, d));
		ALBEDO = vec3(0.035, 0.15, 0.23);
		EMISSION = vec3(0.05, 0.24, 0.33) * (0.24 + crest + 1.6 * (1.0 - smoothstep(0.0, 0.09, d)));
	}
	ROUGHNESS = stream ? 0.24 : 0.37;
	SPECULAR = stream ? 0.32 : 0.10;
}
