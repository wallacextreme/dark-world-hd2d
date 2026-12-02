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
	power_mult: float = 1.0
) -> void:
	if parent == null or not is_instance_valid(parent) or parent.get_tree() == null:
		return

	var resolved_id: String = preset_id if PRESETS.has(preset_id) else "fx_claw_rend"
	var meta: Dictionary = get_preset_meta(resolved_id)
	var col: Color = meta.get("color", Color("#ff5b4d"))
	var sec: Color = meta.get("secondary", Color("#ffcf87"))
	var is_projectile: bool = bool(meta.get("is_projectile", false))
	var is_aoe: bool = bool(meta.get("aoe", false))
	var trauma: float = float(meta.get("trauma", 0.28)) * clampf(power_mult, 0.75, 1.55)
	var light_energy: float = float(meta.get("light_energy", 5.0))

	var resolved_targets: Array[Vector3] = targets.duplicate()
	if resolved_targets.is_empty():
		resolved_targets.append(origin + Vector3(1.5, 0.0, 0.0))

	var sfx_to_play: String = sfx_id if not sfx_id.is_empty() else String(meta.get("default_sfx", "hit_normal"))
	if AudioManager != null and not sfx_to_play.is_empty():
		AudioManager.play_sfx(sfx_to_play)

	var vfx_root: Node3D = Node3D.new()
	vfx_root.name = "EnemyVFX_%s" % resolved_id
	parent.add_child(vfx_root)

	# Centroid for shared AoE effects / lighting
	var centroid: Vector3 = Vector3.ZERO
	for pos: Vector3 in resolved_targets:
		centroid += pos
	centroid /= float(resolved_targets.size())

	# Layer 1: Flat XZ ground telegraph rings at target locations
	var ring_tex: Texture2D = _load_texture(TELEGRAPH_RING_PATH)
	var rings: Array[Sprite3D] = []
	if ring_tex != null:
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
			tw_ring.tween_property(ring, "scale", Vector3(1.18, 1.18, 1.18), 0.12)
			tw_ring.tween_property(ring, "modulate:a", 0.86, 0.12)
		await tw_ring.finished

	if not is_instance_valid(vfx_root):
		return

	# Layer 2: 6-frame pixel-art flipbook sprites
	var flip_path: String = "%s/%s.png" % [VFX_DIR, resolved_id]
	var flip_tex: Texture2D = _load_texture(flip_path)
	var flip_sprites: Array[Sprite3D] = []
	var single_projectile: bool = is_projectile and resolved_targets.size() == 1

	if flip_tex != null:
		if single_projectile:
			var proj: Sprite3D = _create_flipbook_sprite(flip_tex, origin + Vector3(0.0, 0.25, 0.0), is_aoe)
			vfx_root.add_child(proj)
			flip_sprites.append(proj)
		else:
			var spawn_positions: Array[Vector3] = []
			if is_aoe and resolved_targets.size() > 1 and (resolved_id == "fx_abyss_tidal" or resolved_id == "fx_sand_vortex" or resolved_id == "fx_venom_spores"):
				spawn_positions.append(centroid)
				for idx: int in range(mini(resolved_targets.size(), 3)):
					spawn_positions.append(resolved_targets[idx])
			else:
				spawn_positions = resolved_targets
			for s_pos: Vector3 in spawn_positions:
				var sp: Sprite3D = _create_flipbook_sprite(flip_tex, s_pos + Vector3(0.0, 0.25, 0.0), is_aoe)
				vfx_root.add_child(sp)
				flip_sprites.append(sp)

	# Projectile flight phase (frames 0..2 from origin to target)
	if single_projectile and not flip_sprites.is_empty():
		var proj_sp: Sprite3D = flip_sprites[0]
		var tw_flight: Tween = vfx_root.create_tween().set_parallel(true)
		tw_flight.tween_property(proj_sp, "position", resolved_targets[0] + Vector3(0.0, 0.25, 0.0), 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw_flight.tween_method(
			func(val: float) -> void:
				if is_instance_valid(proj_sp):
					proj_sp.frame = clampi(int(round(val)), 0, 2),
			0.0,
			2.0,
			0.18
		)
		await tw_flight.finished

	if not is_instance_valid(vfx_root):
		return

	# Layer 3: Dynamic OmniLight3D + CPUParticles3D bursts at impact
	var impact_pos: Vector3 = resolved_targets[0] if resolved_targets.size() == 1 else centroid
	var light: OmniLight3D = OmniLight3D.new()
	light.position = impact_pos + Vector3(0.0, 0.75, 0.0)
	light.light_color = col
	light.light_energy = light_energy
	light.omni_range = 6.5 if is_aoe else 4.5
	light.shadow_enabled = false
	vfx_root.add_child(light)

	var ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	var p_count: int = 24 if ultra else 8
	var particle_targets: Array[Vector3] = []
	if resolved_targets.size() > 2:
		particle_targets.append(centroid)
	else:
		particle_targets.assign(resolved_targets)
	for p_pos: Vector3 in particle_targets:
		var burst: CPUParticles3D = _create_burst_particles(sec, p_count, p_pos + Vector3(0.0, 0.25, 0.0))
		vfx_root.add_child(burst)
		burst.emitting = true

	# Layer 4: Camera trauma + optional impact hit-stop on heavy attacks
	if camera != null and is_instance_valid(camera) and camera.has_method("add_trauma"):
		camera.call("add_trauma", trauma)

	var tw_impact: Tween = vfx_root.create_tween().set_parallel(true)
	tw_impact.tween_property(light, "light_energy", 0.0, 0.36)
	for ring: Sprite3D in rings:
		tw_impact.tween_property(ring, "modulate:a", 0.0, 0.28)

	var start_frame: float = 3.0 if single_projectile else 0.0
	var anim_dur: float = 0.22 if single_projectile else 0.36
	for sp: Sprite3D in flip_sprites:
		var target_sp: Sprite3D = sp
		tw_impact.tween_method(
			func(val: float) -> void:
				if is_instance_valid(target_sp):
					target_sp.frame = clampi(int(round(val)), 0, 5),
			start_frame,
			5.0,
			anim_dur
		)
		tw_impact.tween_property(target_sp, "modulate:a", 0.0, 0.10).set_delay(maxf(0.05, anim_dur - 0.10))

	if power_mult >= 1.6 and vfx_root.get_tree() != null:
		Engine.time_scale = 0.25
		await vfx_root.get_tree().create_timer(0.09, true, false, true).timeout
		Engine.time_scale = 1.0

	if is_instance_valid(tw_impact) and tw_impact.is_running():
		await tw_impact.finished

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
