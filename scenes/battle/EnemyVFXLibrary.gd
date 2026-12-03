class_name EnemyVFXLibrary
extends Node3D

const VFX_DIR: String = "res://assets/vfx"
const TELEGRAPH_RING_PATH: String = "res://assets/vfx/telegraph_ring.png"

const PRESETS: Dictionary = {
	"fx_claw_rend": {
		"title": "Garra Dilacerante",
		"color": Color("#ff5b4d"),
		"secondary": Color("#ffcf87"),
		"is_projectile": false,
		"aoe": false,
		"trauma": 0.28,
		"light_energy": 4.2,
		"default_sfx": "hit_normal",
	},
	"fx_heavy_slam": {
		"title": "Impacto Sísmico",
		"color": Color("#ff8c3a"),
		"secondary": Color("#ffd98e"),
		"is_projectile": false,
		"aoe": false,
		"trauma": 0.42,
		"light_energy": 5.2,
		"default_sfx": "hit_normal",
	},
	"fx_arrow_volley": {
		"title": "Chuva de Virotes",
		"color": Color("#e8f0a8"),
		"secondary": Color("#8fd8ff"),
		"is_projectile": true,
		"aoe": true,
		"trauma": 0.25,
		"light_energy": 3.8,
		"default_sfx": "hit_weakness",
	},
	"fx_magma_breath": {
		"title": "Sopro de Magma",
		"color": Color("#ff5a1f"),
		"secondary": Color("#ffcf56"),
		"is_projectile": true,
		"aoe": true,
		"trauma": 0.45,
		"light_energy": 7.0,
		"default_sfx": "magic_fire",
	},
	"fx_glacial_spikes": {
		"title": "Espinhos Glaciais",
		"color": Color("#5ad8ff"),
		"secondary": Color("#e0f8ff"),
		"is_projectile": false,
		"aoe": true,
		"trauma": 0.36,
		"light_energy": 5.8,
		"default_sfx": "magic_ice",
	},
	"fx_volt_chain": {
		"title": "Descarga Voltaica",
		"color": Color("#ffe24d"),
		"secondary": Color("#70e8ff"),
		"is_projectile": true,
		"aoe": false,
		"trauma": 0.38,
		"light_energy": 6.6,
		"default_sfx": "magic_thunder",
	},
	"fx_venom_spores": {
		"title": "Nuvem de Esporos",
		"color": Color("#6ee85a"),
		"secondary": Color("#c87aff"),
		"is_projectile": false,
		"aoe": true,
		"trauma": 0.24,
		"light_energy": 4.5,
		"default_sfx": "magic_ice",
	},
	"fx_abyss_tidal": {
		"title": "Maré Abissal",
		"color": Color("#2d9cff"),
		"secondary": Color("#7affef"),
		"is_projectile": false,
		"aoe": true,
		"trauma": 0.44,
		"light_energy": 6.2,
		"default_sfx": "magic_ice",
	},
	"fx_solar_nova": {
		"title": "Nova Solar",
		"color": Color("#ffcf4a"),
		"secondary": Color("#fff5c8"),
		"is_projectile": false,
		"aoe": true,
		"trauma": 0.56,
		"light_energy": 8.2,
		"default_sfx": "phoenix_cry",
	},
	"fx_aether_beam": {
		"title": "Feixe de Éter",
		"color": Color("#46d8ff"),
		"secondary": Color("#ffffff"),
		"is_projectile": true,
		"aoe": true,
		"trauma": 0.62,
		"light_energy": 8.6,
		"default_sfx": "boss_ultimate",
	},
	"fx_shadow_curse": {
		"title": "Maldição Umbral",
		"color": Color("#9f5aff"),
		"secondary": Color("#ff4a8d"),
		"is_projectile": false,
		"aoe": false,
		"trauma": 0.34,
		"light_energy": 5.4,
		"default_sfx": "boss_roar",
	},
	"fx_sand_vortex": {
		"title": "Vórtice de Areia",
		"color": Color("#e8b86b"),
		"secondary": Color("#fff0b5"),
		"is_projectile": false,
		"aoe": true,
		"trauma": 0.38,
		"light_energy": 4.8,
		"default_sfx": "magic_meteor",
	},
	"fx_celestial_judgment": {
		"title": "Julgamento Celeste",
		"color": Color("#ffe885"),
		"secondary": Color("#8cf5ff"),
		"is_projectile": false,
		"aoe": true,
		"trauma": 0.68,
		"light_energy": 9.2,
		"default_sfx": "magic_meteor",
	},
	"fx_corrupted_rift": {
		"title": "Fenda Corrompida",
		"color": Color("#ff3b78"),
		"secondary": Color("#7c4dff"),
		"is_projectile": false,
		"aoe": true,
		"trauma": 0.72,
		"light_energy": 9.0,
		"default_sfx": "boss_ultimate",
	},
	"fx_ocular_beam": {
		"title": "Raio Ocular Desintegrador",
		"color": Color("#ff9838"),
		"secondary": Color("#fff0a8"),
		"is_projectile": true,
		"aoe": true,
		"trauma": 0.58,
		"light_energy": 7.8,
		"default_sfx": "boss_ultimate",
	},
	"fx_antimagic_cone": {
		"title": "Cone de Supressão Ocular",
		"color": Color("#b45eff"),
		"secondary": Color("#ffd86b"),
		"is_projectile": false,
		"aoe": true,
		"trauma": 0.44,
		"light_energy": 5.6,
		"default_sfx": "boss_roar",
	},
}


static func get_all_preset_ids() -> Array[String]:
	var ids: Array[String] = []
	for k: Variant in PRESETS.keys():
		ids.append(String(k))
	return ids


static func get_preset_meta(preset_id: String) -> Dictionary:
	if PRESETS.has(preset_id):
		return PRESETS[preset_id]
	return PRESETS["fx_claw_rend"]


static func play_preset(
	parent: Node3D,
	preset_id: String,
	origin: Vector3,
	targets: Array[Vector3],
	camera: Node = null,
	sfx_id: String = "",
	power_mult: float = 1.0,
	boost_level: int = 0
) -> void:
	if parent == null or not is_instance_valid(parent) or parent.get_tree() == null:
		return

	var resolved_id: String = preset_id if PRESETS.has(preset_id) else "fx_claw_rend"
	var meta: Dictionary = get_preset_meta(resolved_id)
	var col: Color = meta.get("color", Color("#ff5b4d"))
	var is_aoe: bool = bool(meta.get("aoe", false))
	var trauma: float = float(meta.get("trauma", 0.28)) * clampf(power_mult, 0.75, 1.55)

	var resolved_targets: Array[Vector3] = targets.duplicate()
	if resolved_targets.is_empty():
		resolved_targets.append(origin + Vector3(1.5, 0.0, 0.0))

	var sfx_to_play: String = sfx_id if not sfx_id.is_empty() else String(meta.get("default_sfx", "hit_normal"))

	# Centroid for shared AoE effects / lighting
	var centroid: Vector3 = Vector3.ZERO
	for pos: Vector3 in resolved_targets:
		centroid += pos
	centroid /= float(resolved_targets.size())

	# Layer 1: Flat XZ ground telegraph rings at target locations
	var vfx_root: Node3D = Node3D.new()
	vfx_root.name = "EnemyTelegraph_%s" % resolved_id
	parent.add_child(vfx_root)
	var ring_tex: Texture2D = _load_texture(TELEGRAPH_RING_PATH)
	if ring_tex != null:
		var rings: Array[Sprite3D] = []
		for t_pos: Vector3 in resolved_targets:
			var ring: Sprite3D = Sprite3D.new()
			ring.texture = ring_tex
			ring.axis = Vector3.AXIS_Y
			ring.position = Vector3(t_pos.x, 0.05, t_pos.z)
			ring.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
			ring.shaded = false
			ring.double_sided = true
			ring.modulate = Color(col.r, col.g, col.b, 0.0)
			ring.pixel_size = 0.032 if is_aoe else 0.024
			ring.scale = Vector3(0.60, 0.60, 0.60)
			vfx_root.add_child(ring)
			rings.append(ring)

		var tw_ring: Tween = vfx_root.create_tween().set_parallel(true)
		for ring: Sprite3D in rings:
			tw_ring.tween_property(ring, "scale", Vector3(1.22, 1.22, 1.22), 0.11)
			tw_ring.tween_property(ring, "modulate:a", 0.88, 0.09)
			tw_ring.tween_property(ring, "modulate:a", 0.0, 0.14).set_delay(0.11)
		await parent.get_tree().create_timer(0.12).timeout
		if not is_instance_valid(parent) or not parent.is_inside_tree():
			return

	if camera != null and is_instance_valid(camera) and camera.has_method("add_trauma"):
		camera.call("add_trauma", trauma)

	if power_mult >= 1.6 and parent.get_tree() != null:
		Engine.time_scale = 0.25
		await parent.get_tree().create_timer(0.08, true, false, true).timeout
		Engine.time_scale = 1.0
		if not is_instance_valid(parent) or not parent.is_inside_tree():
			return

	var derived_boost: int = clampi(boost_level if boost_level > 0 else (2 if power_mult >= 1.55 else 0), 0, 3)
	var scale_opt: float = clampf(power_mult, 0.85, 1.35)
	var impact_pos: Vector3 = resolved_targets[0] if resolved_targets.size() == 1 else centroid

	# Spawn secondary shorter hits on extra targets so they finish cleanly inside primary await
	if resolved_targets.size() > 1:
		for i: int in range(mini(resolved_targets.size(), 3)):
			VFXController.play_effect(parent, resolved_id, origin, resolved_targets[i], maxi(0, derived_boost - 1), {
				"play_sfx": false,
				"force_shadow": false,
				"duration": 0.30,
				"scale_mult": scale_opt * 0.85,
			})

	await VFXController.play_effect(parent, resolved_id, origin, impact_pos, derived_boost, {
		"sfx_id": sfx_to_play,
		"scale_mult": scale_opt,
		"duration": 0.44,
	})

	Engine.time_scale = 1.0
	if is_instance_valid(vfx_root):
		vfx_root.queue_free()


static func _create_flipbook_sprite(tex: Texture2D, pos: Vector3, is_aoe: bool) -> Sprite3D:
	var sp: Sprite3D = Sprite3D.new()
	sp.texture = tex
	sp.hframes = 6
	sp.vframes = 1
	sp.frame = 0
	sp.position = pos
	sp.pixel_size = 0.028 if is_aoe else 0.022
	sp.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sp.shaded = false
	sp.double_sided = true
	sp.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	return sp


static func _create_burst_particles(col: Color, count: int, pos: Vector3) -> CPUParticles3D:
	var p: CPUParticles3D = CPUParticles3D.new()
	p.position = pos
	p.amount = maxi(4, count)
	p.one_shot = true
	p.explosiveness = 0.88
	p.lifetime = 0.32
	p.direction = Vector3(0.0, 1.0, 0.0)
	p.spread = 115.0
	p.initial_velocity_min = 1.6
	p.initial_velocity_max = 3.8
	p.gravity = Vector3(0.0, -4.5, 0.0)

	var quad: QuadMesh = QuadMesh.new()
	quad.size = Vector2(0.11, 0.11)
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.albedo_color = col
	mat.emission_enabled = true
	mat.emission = col
	mat.emission_energy_multiplier = 2.2
	quad.material = mat
	p.mesh = quad
	return p


static func _load_texture(path: String) -> Texture2D:
	if not ResourceLoader.exists(path):
		return null
	var res: Resource = load(path)
	return res as Texture2D
