class_name SpellVFX
extends Node3D

static var _cached_spark_tex: Texture2D = null


static func play_weapon_slash(parent: Node3D, target: Vector3, elem: EquipmentData.Element, boost_level: int = 0) -> void:
	var col: Color = Color(0.96, 0.96, 1.0)
	match elem:
		EquipmentData.Element.FIRE:
			col = Color(1.0, 0.42, 0.14)
		EquipmentData.Element.ICE:
			col = Color(0.45, 0.88, 1.0)
		EquipmentData.Element.THUNDER:
			col = Color(1.0, 0.90, 0.25)
	await VFXController.play_effect(parent, "spell_slash", target, target, boost_level, {
		"color": col,
		"play_sfx": false,
		"duration": 0.26,
	})


static func play_fire(parent: Node3D, origin: Vector3, target: Vector3, boost_level: int = 0) -> void:
	await VFXController.play_effect(parent, "spell_fire", origin, target, boost_level)


static func play_thunder(parent: Node3D, target: Vector3, boost_level: int = 0) -> void:
	await VFXController.play_effect(parent, "spell_thunder", target, target, boost_level)


static func play_cure(parent: Node3D, targets: Array[Vector3], boost_level: int = 0) -> void:
	if targets.is_empty():
		return
	for i: int in range(1, targets.size()):
		VFXController.play_effect(parent, "spell_cure", targets[i], targets[i], boost_level, {
			"play_sfx": false,
			"force_shadow": false,
			"duration": 0.36,
		})
	await VFXController.play_effect(parent, "spell_cure", targets[0], targets[0], boost_level, {
		"duration": 0.44,
	})


static func play_weakness_sparks(parent: Node3D, target: Vector3) -> void:
	if parent == null or not is_instance_valid(parent):
		return
	var ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	var p: GPUParticles3D = _make_burst_particles(Color(1.0, 0.86, 0.32), 28 if ultra else 14, 0.38, 3.6)
	p.position = target
	p.one_shot = true
	parent.add_child(p)
	p.emitting = true
	await parent.get_tree().create_timer(0.42).timeout
	if is_instance_valid(p):
		p.queue_free()


static func play_limit_break(parent: Node3D, caster: CombatantNode, center_pos: Vector3, world: Node, cam: HD2DCamera) -> void:
	AudioManager.play_sfx("limit_break")
	caster.set_limit_aura(true)
	if world != null and world.has_method("set_moonlight_dim"):
		world.call("set_moonlight_dim", true)
	if cam != null:
		await cam.zoom_to_point(caster.global_position, 0.32)

	if cam != null:
		cam.add_trauma(0.75)

	var lid: String = "latent_%s" % (caster.hero_data.id if caster != null and caster.hero_data != null else "vael")
	await VFXController.play_effect(parent, lid, caster.global_position, center_pos, 3, {
		"play_sfx": false,
		"force_shadow": true,
		"duration": 0.54,
	})

	caster.set_limit_aura(false)
	if world != null and world.has_method("set_moonlight_dim"):
		world.call("set_moonlight_dim", false)


static func play_boss_plasma(parent: Node3D, origin: Vector3, target: Vector3) -> void:
	await VFXController.play_effect(parent, "fx_volt_chain", origin, target, 1, {
		"sfx_id": "boss_charge",
		"duration": 0.40,
	})


static func play_boss_aether_cannon(parent: Node3D, origin: Vector3, targets: Array[Vector3], cam: HD2DCamera) -> void:
	var avg_target: Vector3 = origin + Vector3(5.0, 0.0, 0.0)
	if not targets.is_empty():
		var sum: Vector3 = Vector3.ZERO
		for t: Vector3 in targets:
			sum += t
		avg_target = sum / float(targets.size())
	if cam != null:
		cam.add_trauma(0.85)
	await VFXController.play_effect(parent, "fx_aether_beam", origin, avg_target, 3, {
		"sfx_id": "boss_ultimate",
		"force_shadow": true,
		"duration": 0.56,
	})


static func play_ice(parent: Node3D, target: Vector3, boost_level: int = 0) -> void:
	await VFXController.play_effect(parent, "spell_ice", target, target, boost_level)


static func play_buff_shield(parent: Node3D, targets: Array[Vector3], boost_level: int = 0) -> void:
	if targets.is_empty():
		return
	for i: int in range(1, targets.size()):
		VFXController.play_effect(parent, "spell_buff", targets[i], targets[i], boost_level, {
			"play_sfx": false,
			"force_shadow": false,
			"duration": 0.36,
		})
	await VFXController.play_effect(parent, "spell_buff", targets[0], targets[0], boost_level, {
		"duration": 0.44,
	})


static func play_arcane_storm(parent: Node3D, targets: Array[Vector3], cam: HD2DCamera, boost_level: int = 0) -> void:
	if cam != null:
		cam.add_trauma(0.55)
	if targets.is_empty():
		return
	for i: int in range(1, targets.size()):
		VFXController.play_effect(parent, "spell_arcane_storm", targets[i], targets[i], boost_level, {
			"play_sfx": false,
			"force_shadow": false,
			"duration": 0.38,
		})
	await VFXController.play_effect(parent, "spell_arcane_storm", targets[0], targets[0], boost_level, {
		"duration": 0.48,
	})


static func play_glacial_fury(parent: Node3D, targets: Array[Vector3], cam: HD2DCamera, boost_level: int = 0) -> void:
	if cam != null:
		cam.add_trauma(0.45)
	if targets.is_empty():
		return
	for i: int in range(1, targets.size()):
		VFXController.play_effect(parent, "spell_ice", targets[i], targets[i], boost_level, {
			"play_sfx": false,
			"force_shadow": false,
			"duration": 0.36,
		})
	await VFXController.play_effect(parent, "spell_ice", targets[0], targets[0], boost_level, {
		"duration": 0.46,
	})


static func play_meteor(parent: Node3D, center_pos: Vector3, targets: Array[Vector3], cam: HD2DCamera, boost_level: int = 0) -> void:
	if cam != null:
		cam.add_trauma(0.85)
	for i: int in range(mini(targets.size(), 3)):
		VFXController.play_effect(parent, "spell_fire", center_pos + Vector3(0.0, 4.0, 0.0), targets[i], maxi(0, boost_level - 1), {
			"play_sfx": false,
			"force_shadow": false,
			"duration": 0.38,
		})
	await VFXController.play_effect(parent, "spell_meteor", center_pos + Vector3(0.0, 6.0, 0.0), center_pos, maxi(1, boost_level), {
		"force_shadow": true,
		"duration": 0.56,
	})


static func play_phoenix_flame(parent: Node3D, targets: Array[Vector3], heroes: Array[Vector3], cam: Node = null, boost_level: int = 0) -> void:
	var avg: Vector3 = Vector3.ZERO
	if not targets.is_empty():
		for t: Vector3 in targets:
			avg += t
		avg /= float(targets.size())
	if cam != null and cam.has_method("add_trauma"):
		cam.call("add_trauma", 0.85)
	for hpos: Vector3 in heroes:
		VFXController.play_effect(parent, "spell_cure", hpos, hpos, 0, {
			"play_sfx": false,
			"force_shadow": false,
			"duration": 0.36,
		})
	await VFXController.play_effect(parent, "spell_phoenix", avg, avg, maxi(1, boost_level), {
		"force_shadow": true,
		"duration": 0.56,
	})


static func play_dagger_rain(parent: Node3D, target: Vector3, boost_level: int = 0) -> void:
	for i: int in range(2):
		VFXController.play_effect(parent, "spell_slash", target, target, boost_level, {
			"slash_roll": -35.0 + float(i) * 58.0,
			"sfx_id": "hit_weakness",
			"force_shadow": false,
			"duration": 0.24,
		})
	await VFXController.play_effect(parent, "spell_dagger_rain", target, target, boost_level, {
		"duration": 0.42,
	})


static func play_revive(parent: Node3D, target: Vector3, boost_level: int = 0) -> void:
	await VFXController.play_effect(parent, "spell_revive", target, target, boost_level)


static func play_solar_judgment(parent: Node3D, targets: Array[Vector3], cam: HD2DCamera = null, boost_level: int = 0) -> void:
	if cam != null:
		cam.add_trauma(0.55)
	if targets.is_empty():
		return
	for i: int in range(1, targets.size()):
		VFXController.play_effect(parent, "spell_solar_judgment", targets[i], targets[i], boost_level, {
			"play_sfx": false,
			"force_shadow": false,
			"duration": 0.40,
		})
	await VFXController.play_effect(parent, "spell_solar_judgment", targets[0], targets[0], boost_level, {
		"duration": 0.54,
	})


static func _make_burst_particles(col: Color, amount: int, lifetime: float, speed: float) -> GPUParticles3D:
	var ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	var clamped_amt: int = clampi(amount if ultra else maxi(4, amount / 2), 4, 64)
	var gpu: GPUParticles3D = GPUParticles3D.new()
	gpu.amount = clamped_amt
	gpu.lifetime = lifetime
	gpu.explosiveness = 0.85
	gpu.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	var pm: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 0.22
	pm.spread = 180.0
	pm.initial_velocity_min = speed * 0.45
	pm.initial_velocity_max = speed
	pm.gravity = Vector3(0.0, 1.2, 0.0)
	gpu.process_material = pm

	var mesh: QuadMesh = QuadMesh.new()
	mesh.size = Vector2(0.22, 0.22)
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.albedo_color = col
	if _cached_spark_tex == null and ResourceLoader.exists("res://assets/textures/vfx/soft_spark.png"):
		_cached_spark_tex = load("res://assets/textures/vfx/soft_spark.png") as Texture2D
	if _cached_spark_tex != null:
		mat.albedo_texture = _cached_spark_tex
	mesh.material = mat
	gpu.draw_pass_1 = mesh
	return gpu
