class_name BattleArenaProfile
extends Resource

@export var profile_id: String = "default"
@export var display_name: String = "Arena Padrão"

@export var hero_key_color: Color = Color("#ffd4a0")
@export var hero_key_energy: float = 1.45
@export var enemy_key_color: Color = Color("#ffdfb5")
@export var enemy_key_energy: float = 1.85
@export var rim_light_color: Color = Color("#7db4ff")
@export var rim_light_energy: float = 1.05

@export var ambient_color: Color = Color(0.16, 0.16, 0.22)
@export var ambient_energy: float = 0.36
@export var exposure: float = 0.98
@export var glow_intensity: float = 0.30
@export var glow_bloom: float = 0.07
@export var fog_density_mult: float = 1.0

@export var god_ray_color: Color = Color(1.0, 0.84, 0.56)
@export var god_ray_alpha: float = 0.075

@export var post_grade_preset: Dictionary = {}


static func get_profile_for_region(region_id: String, is_boss: bool = false) -> BattleArenaProfile:
	var p: BattleArenaProfile = BattleArenaProfile.new()
	match region_id:
		"magitek_ruins":
			p.profile_id = "magitek_ruins_boss" if is_boss else "magitek_ruins"
			p.display_name = "Ruínas Magitek — Reator" if is_boss else "Ruínas Magitek"
			p.hero_key_color = Color("#ffcf94")
			p.hero_key_energy = 1.75 if is_boss else 1.55
			p.enemy_key_color = Color("#ffd8a6")
			p.enemy_key_energy = 2.05 if is_boss else 1.90
			p.rim_light_color = Color("#58cfff")
			p.rim_light_energy = 1.15 if is_boss else 0.95
			p.ambient_color = Color(0.16, 0.15, 0.20)
			p.ambient_energy = 0.38
			p.exposure = 0.94
			p.glow_intensity = 0.28
			p.glow_bloom = 0.06
			p.fog_density_mult = 1.0
			p.god_ray_color = Color(0.62, 0.86, 1.0)
			p.god_ray_alpha = 0.085
			p.post_grade_preset = {
				"contrast": 1.09,
				"saturation": 1.04,
				"shadow_tint": Color(0.035, 0.035, 0.08),
				"highlight_tint": Color(1.04, 0.97, 0.88),
				"tint_strength": 0.22,
				"vignette_inner": 0.48,
				"vignette_outer": 1.18,
				"vignette_strength": 0.42,
				"vignette_color": Color(0.02, 0.02, 0.045),
			}
		"colosseum_arena":
			p.profile_id = "colosseum_sunset"
			p.display_name = "Coliseu dos Campeões"
			p.hero_key_color = Color("#ffdba4")
			p.hero_key_energy = 1.45
			p.enemy_key_color = Color("#ffe2b4")
			p.enemy_key_energy = 1.65
			p.rim_light_color = Color("#ff9c5a")
			p.rim_light_energy = 0.90
			p.ambient_color = Color(0.24, 0.19, 0.16)
			p.ambient_energy = 0.42
			p.exposure = 0.95
			p.glow_intensity = 0.28
			p.glow_bloom = 0.06
			p.god_ray_color = Color(1.0, 0.84, 0.52)
			p.god_ray_alpha = 0.08
			p.post_grade_preset = {
				"contrast": 1.08,
				"saturation": 1.06,
				"shadow_tint": Color(0.07, 0.035, 0.06),
				"highlight_tint": Color(1.05, 0.96, 0.84),
				"tint_strength": 0.24,
				"vignette_inner": 0.50,
				"vignette_outer": 1.20,
				"vignette_strength": 0.38,
				"vignette_color": Color(0.04, 0.02, 0.035),
			}
		"outskirts_road":
			p.profile_id = "outskirts_twilight"
			p.display_name = "Estrada do Crepúsculo"
			p.hero_key_color = Color("#ffd098")
			p.hero_key_energy = 1.50
			p.enemy_key_color = Color("#ffdcb0")
			p.enemy_key_energy = 1.80
			p.rim_light_color = Color("#7cb2ff")
			p.rim_light_energy = 0.95
			p.ambient_color = Color(0.14, 0.14, 0.20)
			p.ambient_energy = 0.34
			p.exposure = 0.96
			p.glow_intensity = 0.30
			p.glow_bloom = 0.07
			p.god_ray_color = Color(1.0, 0.80, 0.52)
			p.god_ray_alpha = 0.07
			p.post_grade_preset = {
				"contrast": 1.07,
				"saturation": 1.04,
				"shadow_tint": Color(0.045, 0.035, 0.085),
				"highlight_tint": Color(1.05, 0.96, 0.85),
				"tint_strength": 0.22,
				"vignette_inner": 0.48,
				"vignette_outer": 1.18,
				"vignette_strength": 0.42,
				"vignette_color": Color(0.025, 0.02, 0.045),
			}
		"terro_fosso":
			p.profile_id = "terro_abyss"
			p.display_name = "O Fosso de Terro"
			p.hero_key_color = Color("#ffd2a0")
			p.hero_key_energy = 1.55
			p.enemy_key_color = Color("#ffd9ad")
			p.enemy_key_energy = 1.85
			p.rim_light_color = Color("#6be0ff")
			p.rim_light_energy = 1.05
			p.ambient_color = Color(0.16, 0.14, 0.22)
			p.ambient_energy = 0.42
			p.exposure = 0.98
			p.glow_intensity = 0.28
			p.glow_bloom = 0.05
			p.post_grade_preset = {
				"contrast": 1.10,
				"saturation": 1.04,
				"shadow_tint": Color(0.045, 0.025, 0.085),
				"highlight_tint": Color(1.02, 0.96, 0.90),
				"tint_strength": 0.24,
				"vignette_inner": 0.46,
				"vignette_outer": 1.16,
				"vignette_strength": 0.44,
				"vignette_color": Color(0.02, 0.012, 0.035),
			}
		"terro_torre":
			p.profile_id = "terro_celestial"
			p.display_name = "A Torre de Terro"
			p.hero_key_color = Color("#ffe0ad")
			p.hero_key_energy = 1.50
			p.enemy_key_color = Color("#ffe8c2")
			p.enemy_key_energy = 1.75
			p.rim_light_color = Color("#a8c8ff")
			p.rim_light_energy = 0.95
			p.ambient_color = Color(0.24, 0.22, 0.26)
			p.ambient_energy = 0.50
			p.exposure = 0.96
			p.glow_intensity = 0.28
			p.glow_bloom = 0.05
			p.post_grade_preset = {
				"contrast": 1.07,
				"saturation": 1.06,
				"shadow_tint": Color(0.055, 0.045, 0.09),
				"highlight_tint": Color(1.06, 0.99, 0.86),
				"tint_strength": 0.22,
				"vignette_inner": 0.50,
				"vignette_outer": 1.22,
				"vignette_strength": 0.36,
				"vignette_color": Color(0.03, 0.025, 0.045),
			}
		_:
			# valenfort_terrace (default signature Dark World battle look)
			p.profile_id = "valenfort_terrace"
			p.display_name = "Terraço de Valenfort"
			p.hero_key_color = Color("#ffd096")
			p.hero_key_energy = 1.24
			p.enemy_key_color = Color("#deebff")
			p.enemy_key_energy = 1.95
			p.rim_light_color = Color("#629aff")
			p.rim_light_energy = 1.05
			p.ambient_color = Color(0.15, 0.14, 0.20)
			p.ambient_energy = 0.32
			p.exposure = 0.98
			p.glow_intensity = 0.30
			p.glow_bloom = 0.07
			p.fog_density_mult = 0.58
			p.god_ray_color = Color(1.0, 0.82, 0.50)
			p.god_ray_alpha = 0.045
			p.post_grade_preset = {
				"contrast": 1.08,
				"saturation": 1.06,
				"shadow_tint": Color(0.05, 0.032, 0.085),
				"highlight_tint": Color(1.07, 0.96, 0.82),
				"tint_strength": 0.24,
				"vignette_inner": 0.48,
				"vignette_outer": 1.18,
				"vignette_strength": 0.40,
				"vignette_color": Color(0.025, 0.018, 0.042),
			}
	return p
