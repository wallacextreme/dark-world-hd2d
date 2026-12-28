shader_type canvas_item;

uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform float contrast : hint_range(0.85, 1.35) = 1.07;
uniform float saturation : hint_range(0.7, 1.35) = 1.05;
uniform vec3 shadow_tint : source_color = vec3(0.06, 0.03, 0.10);
uniform vec3 highlight_tint : source_color = vec3(1.04, 0.98, 0.88);
uniform float tint_strength : hint_range(0.0, 0.5) = 0.22;
uniform float vignette_inner : hint_range(0.2, 0.9) = 0.46;
uniform float vignette_outer : hint_range(0.6, 1.6) = 1.18;
uniform float vignette_strength : hint_range(0.0, 0.85) = 0.48;
uniform vec3 vignette_color : source_color = vec3(0.035, 0.018, 0.05);
uniform float grain_strength : hint_range(0.0, 0.04) = 0.009;
uniform bool enable_grain = true;

void fragment() {
	vec3 col = texture(screen_tex, SCREEN_UV).rgb;
	float lum = dot(col, vec3(0.299, 0.587, 0.114));

	// Gentle saturation & S-curve contrast around 0.5
	col = mix(vec3(lum), col, saturation);
	col = clamp((col - vec3(0.5)) * contrast + vec3(0.5), 0.0, 1.0);
	vec3 scurve = col * col * (3.0 - 2.0 * col);
	col = mix(col, scurve, 0.11);
	// Preserve blue-black detail at night while keeping the brightest lamps amber.
	col += vec3(0.024, 0.037, 0.072) * (1.0 - smoothstep(0.0, 0.39, lum));

	// Split-tone grading: cool indigo-wine shadows, warm amber highlights
	float sh_w = clamp(1.0 - smoothstep(0.04, 0.55, lum), 0.0, 1.0);
	float hi_w = smoothstep(0.45, 0.95, lum);
	col = mix(col, max(col, shadow_tint), sh_w * tint_strength * 0.65);
	col = mix(col, col * highlight_tint, hi_w * tint_strength);

	// Soft radial corner vignette (no hard black bars)
	vec2 centered = SCREEN_UV - vec2(0.5);
	centered.x *= 1.12;
	float dist = length(centered) * 1.4142;
	float vig = smoothstep(vignette_inner, vignette_outer, dist);
	col = mix(col, vignette_color, vig * vignette_strength);

	// High-frequency ultrafine film grain to kill gradient banding (optional in Leve preset)
	if (enable_grain) {
		float noise = fract(sin(dot(FRAGCOORD.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
		col += noise * grain_strength;
	}

	COLOR = vec4(clamp(col, 0.0, 1.0), 1.0);
}
