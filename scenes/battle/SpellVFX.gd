class_name SpellVFX
extends Node3D


static func play_weapon_slash(parent: Node3D, target: Vector3, elem: EquipmentData.Element) -> void:
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = target
	parent.add_child(vfx_root)

	var col: Color = Color(0.96, 0.96, 1.0)
	match elem:
		EquipmentData.Element.FIRE:
			col = Color(1.0, 0.42, 0.14)
		EquipmentData.Element.ICE:
			col = Color(0.45, 0.88, 1.0)
		EquipmentData.Element.THUNDER:
			col = Color(1.0, 0.90, 0.25)

	var slash: MeshInstance3D = MeshInstance3D.new()
	var box: BoxMesh = BoxMesh.new()
	box.size = Vector3(1.55, 0.08, 0.08)
	slash.mesh = box
	slash.rotation_degrees = Vector3(0.0, 0.0, 38.0)
	var smat: StandardMaterial3D = StandardMaterial3D.new()
	smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smat.albedo_color = col
	smat.emission_enabled = true
	smat.emission = col
	smat.emission_energy_multiplier = 4.5
	slash.material_override = smat
	vfx_root.add_child(slash)

	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = col
	light.light_energy = 4.2
	light.omni_range = 4.5
	vfx_root.add_child(light)

	var parts: GPUParticles3D = _make_burst_particles(col, 32, 0.35, 3.2)
	parts.one_shot = true
	vfx_root.add_child(parts)
	parts.emitting = true

	var tw: Tween = vfx_root.create_tween().set_parallel(true)
	tw.tween_property(slash, "scale", Vector3(1.25, 0.15, 0.15), 0.20)
	tw.tween_property(light, "light_energy", 0.0, 0.24)
	await tw.finished
	vfx_root.queue_free()


static func play_fire(parent: Node3D, origin: Vector3, target: Vector3) -> void:
	AudioManager.play_sfx("magic_fire")
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = origin
	parent.add_child(vfx_root)

	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color("#ff6618")
	light.light_energy = 6.5
	light.omni_range = 7.5
	vfx_root.add_child(light)

	var orb: GPUParticles3D = _make_burst_particles(Color(1.0, 0.45, 0.12), 45, 0.45, 1.8)
	vfx_root.add_child(orb)

	var tw: Tween = vfx_root.create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(vfx_root, "position", target, 0.30)
	await tw.finished

	light.light_energy = 9.0
	var burst: GPUParticles3D = _make_burst_particles(Color(1.0, 0.62, 0.16), 70, 0.5, 3.8)
	burst.one_shot = true
	vfx_root.add_child(burst)
	burst.emitting = true

	var tw_fade: Tween = vfx_root.create_tween()
	tw_fade.tween_property(light, "light_energy", 0.0, 0.32)
	await tw_fade.finished
	vfx_root.queue_free()


static func play_thunder(parent: Node3D, target: Vector3) -> void:
	AudioManager.play_sfx("magic_thunder")
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = target
	parent.add_child(vfx_root)

	var bolt_mesh: MeshInstance3D = MeshInstance3D.new()
	var cyl: CylinderMesh = CylinderMesh.new()
	cyl.top_radius = 0.09
	cyl.bottom_radius = 0.18
	cyl.height = 7.5
	bolt_mesh.mesh = cyl
	bolt_mesh.position = Vector3(0.0, 3.4, 0.0)
	var bmat: StandardMaterial3D = StandardMaterial3D.new()
	bmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bmat.albedo_color = Color(0.75, 0.96, 1.0)
	bmat.emission_enabled = true
	bmat.emission = Color(0.55, 0.88, 1.0)
	bmat.emission_energy_multiplier = 5.5
	bolt_mesh.material_override = bmat
	vfx_root.add_child(bolt_mesh)

	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color("#88e4ff")
	light.light_energy = 9.5
	light.omni_range = 9.0
	light.position = Vector3(0.0, 1.0, 0.0)
	vfx_root.add_child(light)

	var sparks: GPUParticles3D = _make_burst_particles(Color(0.65, 0.92, 1.0), 60, 0.45, 4.2)
	sparks.one_shot = true
	vfx_root.add_child(sparks)
	sparks.emitting = true

	var tw: Tween = vfx_root.create_tween().set_parallel(true)
	tw.tween_property(bolt_mesh, "scale:x", 0.05, 0.30)
	tw.tween_property(bolt_mesh, "scale:z", 0.05, 0.30)
	tw.tween_property(light, "light_energy", 0.0, 0.32)
	await tw.finished
	vfx_root.queue_free()


static func play_cure(parent: Node3D, targets: Array[Vector3]) -> void:
	AudioManager.play_sfx("magic_heal")
	var nodes: Array[Node3D] = []
	for t: Vector3 in targets:
		var r: Node3D = Node3D.new()
		r.position = t
		parent.add_child(r)
		var light: OmniLight3D = OmniLight3D.new()
		light.light_color = Color("#58f08a")
		light.light_energy = 4.5
		light.omni_range = 4.5
		r.add_child(light)
		var p: GPUParticles3D = _make_burst_particles(Color(0.45, 1.0, 0.62), 45, 0.65, 2.2)
		p.one_shot = true
		r.add_child(p)
		p.emitting = true
		nodes.append(r)
	await parent.get_tree().create_timer(0.55).timeout
	for r: Node3D in nodes:
		if is_instance_valid(r):
			r.queue_free()


static func play_weakness_sparks(parent: Node3D, target: Vector3) -> void:
	var p: GPUParticles3D = _make_burst_particles(Color(1.0, 0.86, 0.32), 40, 0.4, 3.6)
	p.position = target
	p.one_shot = true
	parent.add_child(p)
	p.emitting = true
	await parent.get_tree().create_timer(0.55).timeout
	if is_instance_valid(p):
		p.queue_free()


static func play_limit_break(parent: Node3D, caster: CombatantNode, center_pos: Vector3, world: Node, cam: HD2DCamera) -> void:
	AudioManager.play_sfx("limit_break")
	caster.set_limit_aura(true)
	if world != null and world.has_method("set_moonlight_dim"):
		world.call("set_moonlight_dim", true)
	if cam != null:
		await cam.zoom_to_point(caster.global_position, 0.32)

	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = center_pos + Vector3(0.0, 0.8, 0.0)
	parent.add_child(vfx_root)

	var blast_light: OmniLight3D = OmniLight3D.new()
	blast_light.light_color = Color("#ffcf56")
	blast_light.light_energy = 12.0
	blast_light.omni_range = 12.5
	vfx_root.add_child(blast_light)

	var p1: GPUParticles3D = _make_burst_particles(Color(1.0, 0.86, 0.28), 110, 0.75, 5.5)
	p1.one_shot = true
	vfx_root.add_child(p1)
	p1.emitting = true

	if cam != null:
		cam.add_trauma(0.75)

	var tw: Tween = vfx_root.create_tween()
	tw.tween_property(blast_light, "light_energy", 0.0, 0.55)
	await tw.finished

	caster.set_limit_aura(false)
	if world != null and world.has_method("set_moonlight_dim"):
		world.call("set_moonlight_dim", false)
	vfx_root.queue_free()


static func play_boss_plasma(parent: Node3D, origin: Vector3, target: Vector3) -> void:
	AudioManager.play_sfx("boss_charge")
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = origin
	parent.add_child(vfx_root)

	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color("#46d8ff")
	light.light_energy = 7.0
	light.omni_range = 8.5
	vfx_root.add_child(light)

	var trail: GPUParticles3D = _make_burst_particles(Color(0.32, 0.88, 1.0), 45, 0.4, 2.0)
	vfx_root.add_child(trail)

	var tw: Tween = vfx_root.create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(vfx_root, "position", target, 0.28)
	await tw.finished

	AudioManager.play_sfx("magic_thunder")
	var burst: GPUParticles3D = _make_burst_particles(Color(0.45, 0.92, 1.0), 75, 0.48, 4.2)
	burst.one_shot = true
	vfx_root.add_child(burst)
	burst.emitting = true

	var tw2: Tween = vfx_root.create_tween()
	tw2.tween_property(light, "light_energy", 0.0, 0.28)
	await tw2.finished
	vfx_root.queue_free()


static func play_boss_aether_cannon(parent: Node3D, origin: Vector3, targets: Array[Vector3], cam: HD2DCamera) -> void:
	AudioManager.play_sfx("boss_ultimate")
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = origin
	parent.add_child(vfx_root)

	var avg_target: Vector3 = origin + Vector3(5.0, 0.0, 0.0)
	if not targets.is_empty():
		var sum: Vector3 = Vector3.ZERO
		for t: Vector3 in targets:
			sum += t
		avg_target = sum / float(targets.size())

	var beam: MeshInstance3D = MeshInstance3D.new()
	var cyl: CylinderMesh = CylinderMesh.new()
	cyl.top_radius = 0.52
	cyl.bottom_radius = 0.28
	cyl.height = 8.0
	beam.mesh = cyl
	var dir: Vector3 = (avg_target - origin).normalized()
	beam.position = dir * 3.8
	beam.rotation_degrees = Vector3(0.0, 0.0, 90.0)
	var bmat: StandardMaterial3D = StandardMaterial3D.new()
	bmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bmat.albedo_color = Color(1.0, 0.42, 0.28)
	bmat.emission_enabled = true
	bmat.emission = Color(1.0, 0.30, 0.22)
	bmat.emission_energy_multiplier = 6.0
	beam.material_override = bmat
	vfx_root.add_child(beam)

	var blast_light: OmniLight3D = OmniLight3D.new()
	blast_light.light_color = Color("#ff4634")
	blast_light.light_energy = 14.0
	blast_light.omni_range = 14.0
	blast_light.position = avg_target - origin
	vfx_root.add_child(blast_light)

	for t: Vector3 in targets:
		var burst: GPUParticles3D = _make_burst_particles(Color(1.0, 0.36, 0.24), 70, 0.65, 5.2)
		burst.position = t - origin
		burst.one_shot = true
		vfx_root.add_child(burst)
		burst.emitting = true

	if cam != null:
		cam.add_trauma(0.90)

	var tw: Tween = vfx_root.create_tween().set_parallel(true)
	tw.tween_property(beam, "scale", Vector3(0.08, 1.0, 0.08), 0.55)
	tw.tween_property(blast_light, "light_energy", 0.0, 0.60)
	await tw.finished
	vfx_root.queue_free()


static func play_ice(parent: Node3D, target: Vector3) -> void:
	AudioManager.play_sfx("magic_ice")
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = target
	parent.add_child(vfx_root)

	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color("#7ae8ff")
	light.light_energy = 7.5
	light.omni_range = 7.0
	vfx_root.add_child(light)

	var spikes: Array[MeshInstance3D] = []
	for i: int in range(3):
		var sp: MeshInstance3D = MeshInstance3D.new()
		var cone: CylinderMesh = CylinderMesh.new()
		cone.top_radius = 0.02
		cone.bottom_radius = 0.22
		cone.height = 1.6
		sp.mesh = cone
		sp.position = Vector3((float(i) - 1.0) * 0.35, -0.4, (float(i % 2) - 0.5) * 0.25)
		sp.rotation_degrees = Vector3((float(i) - 1.0) * 14.0, 0.0, (1.0 - float(i)) * 12.0)
		var smat: StandardMaterial3D = StandardMaterial3D.new()
		smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		smat.albedo_color = Color(0.62, 0.94, 1.0)
		smat.emission_enabled = true
		smat.emission = Color(0.42, 0.88, 1.0)
		smat.emission_energy_multiplier = 3.8
		sp.material_override = smat
		vfx_root.add_child(sp)
		spikes.append(sp)

	var frost: GPUParticles3D = _make_burst_particles(Color(0.55, 0.92, 1.0), 55, 0.5, 3.6)
	frost.one_shot = true
	vfx_root.add_child(frost)
	frost.emitting = true

	var tw: Tween = vfx_root.create_tween().set_parallel(true)
	for sp: MeshInstance3D in spikes:
		tw.tween_property(sp, "position:y", 0.55, 0.16)
	tw.tween_property(light, "light_energy", 0.0, 0.42)
	await tw.finished
	vfx_root.queue_free()


static func play_buff_shield(parent: Node3D, targets: Array[Vector3]) -> void:
	AudioManager.play_sfx("magic_buff")
	var roots: Array[Node3D] = []
	for t: Vector3 in targets:
		var r: Node3D = Node3D.new()
		r.position = t
		parent.add_child(r)

		var light: OmniLight3D = OmniLight3D.new()
		light.light_color = Color("#ffd868")
		light.light_energy = 5.0
		light.omni_range = 5.0
		r.add_child(light)

		var ring: MeshInstance3D = MeshInstance3D.new()
		var torus: TorusMesh = TorusMesh.new()
		torus.inner_radius = 0.65
		torus.outer_radius = 0.82
		ring.mesh = torus
		var rmat: StandardMaterial3D = StandardMaterial3D.new()
		rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		rmat.albedo_color = Color(1.0, 0.86, 0.36)
		rmat.emission_enabled = true
		rmat.emission = Color(1.0, 0.78, 0.25)
		rmat.emission_energy_multiplier = 3.6
		ring.material_override = rmat
		r.add_child(ring)

		var p: GPUParticles3D = _make_burst_particles(Color(1.0, 0.86, 0.38), 35, 0.55, 2.2)
		p.one_shot = true
		r.add_child(p)
		p.emitting = true

		var tw: Tween = r.create_tween().set_parallel(true)
		tw.tween_property(ring, "rotation_degrees:y", 360.0, 0.50)
		tw.tween_property(ring, "scale", Vector3(1.25, 1.25, 1.25), 0.50)
		tw.tween_property(light, "light_energy", 0.0, 0.52)
		roots.append(r)

	await parent.get_tree().create_timer(0.55).timeout
	for r: Node3D in roots:
		if is_instance_valid(r):
			r.queue_free()


static func play_arcane_storm(parent: Node3D, targets: Array[Vector3], cam: HD2DCamera) -> void:
	for t: Vector3 in targets:
		play_thunder(parent, t)
	if cam != null:
		cam.add_trauma(0.55)
	await parent.get_tree().create_timer(0.38).timeout


static func play_glacial_fury(parent: Node3D, targets: Array[Vector3], cam: HD2DCamera) -> void:
	for t: Vector3 in targets:
		play_ice(parent, t)
	if cam != null:
		cam.add_trauma(0.45)
	await parent.get_tree().create_timer(0.45).timeout


static func play_meteor(parent: Node3D, center_pos: Vector3, targets: Array[Vector3], cam: HD2DCamera) -> void:
	AudioManager.play_sfx("magic_meteor")
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = center_pos + Vector3(0.0, 8.0, 0.0)
	parent.add_child(vfx_root)

	var orb: MeshInstance3D = MeshInstance3D.new()
	var sph: SphereMesh = SphereMesh.new()
	sph.radius = 0.72
	orb.mesh = sph
	var omat: StandardMaterial3D = StandardMaterial3D.new()
	omat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	omat.albedo_color = Color(1.0, 0.52, 0.16)
	omat.emission_enabled = true
	omat.emission = Color(1.0, 0.36, 0.10)
	omat.emission_energy_multiplier = 5.5
	orb.material_override = omat
	vfx_root.add_child(orb)

	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color("#ff5a1f")
	light.light_energy = 11.0
	light.omni_range = 14.0
	vfx_root.add_child(light)

	var tw: Tween = vfx_root.create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(vfx_root, "position", center_pos + Vector3(0.0, 0.6, 0.0), 0.38)
	await tw.finished

	if cam != null:
		cam.add_trauma(0.85)
	for t: Vector3 in targets:
		var burst: GPUParticles3D = _make_burst_particles(Color(1.0, 0.45, 0.12), 75, 0.65, 5.5)
		burst.position = t - vfx_root.position
		burst.one_shot = true
		vfx_root.add_child(burst)
		burst.emitting = true

	var tw2: Tween = vfx_root.create_tween().set_parallel(true)
	tw2.tween_property(orb, "scale", Vector3(2.8, 2.8, 2.8), 0.32)
	tw2.tween_property(light, "light_energy", 0.0, 0.45)
	await tw2.finished
	vfx_root.queue_free()


static func play_phoenix_flame(parent: Node3D, targets: Array[Vector3], heroes: Array[Vector3], cam: Node = null) -> void:
	AudioManager.play_sfx("phoenix_cry")
	var vfx_root: Node3D = Node3D.new()
	parent.add_child(vfx_root)
	var avg: Vector3 = Vector3.ZERO
	if not targets.is_empty():
		for t: Vector3 in targets:
			avg += t
		avg /= float(targets.size())

	var sun: OmniLight3D = OmniLight3D.new()
	sun.light_color = Color("#ff8830")
	sun.light_energy = 11.0
	sun.omni_range = 16.0
	sun.position = avg + Vector3(0.0, 2.2, 0.0)
	vfx_root.add_child(sun)

	for t: Vector3 in targets:
		var fire_b: GPUParticles3D = _make_burst_particles(Color(1.0, 0.45, 0.12), 75, 0.65, 5.2)
		fire_b.position = t
		fire_b.one_shot = true
		vfx_root.add_child(fire_b)
		fire_b.emitting = true
		var gold_b: GPUParticles3D = _make_burst_particles(Color(1.0, 0.88, 0.35), 40, 0.55, 4.0)
		gold_b.position = t
		gold_b.one_shot = true
		vfx_root.add_child(gold_b)
		gold_b.emitting = true

	for hpos: Vector3 in heroes:
		var heal_b: GPUParticles3D = _make_burst_particles(Color(0.35, 1.0, 0.62), 30, 0.55, 2.4)
		heal_b.position = hpos
		heal_b.one_shot = true
		vfx_root.add_child(heal_b)
		heal_b.emitting = true

	if cam != null:
		cam.add_trauma(0.85)
	var tw: Tween = vfx_root.create_tween()
	tw.tween_property(sun, "light_energy", 0.0, 0.60)
	await tw.finished
	vfx_root.queue_free()


static func play_dagger_rain(parent: Node3D, target: Vector3) -> void:
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = target
	parent.add_child(vfx_root)
	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color("#9fb6ff")
	light.light_energy = 5.5
	light.omni_range = 6.0
	vfx_root.add_child(light)

	for i: int in range(3):
		AudioManager.play_sfx("hit_weakness", 1.1 + float(i) * 0.14)
		var blade: MeshInstance3D = MeshInstance3D.new()
		var box: BoxMesh = BoxMesh.new()
		box.size = Vector3(1.15, 0.06, 0.06)
		blade.mesh = box
		blade.position = Vector3((float(i) - 1.0) * 0.28, (1.0 - float(i)) * 0.22, 0.08)
		blade.rotation_degrees = Vector3(0.0, 0.0, -35.0 + float(i) * 28.0)
		var bmat: StandardMaterial3D = StandardMaterial3D.new()
		bmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		bmat.albedo_color = Color(0.82, 0.90, 1.0)
		bmat.emission_enabled = true
		bmat.emission = Color(0.55, 0.72, 1.0)
		bmat.emission_energy_multiplier = 4.2
		blade.material_override = bmat
		vfx_root.add_child(blade)
		var burst: GPUParticles3D = _make_burst_particles(Color(0.70, 0.85, 1.0), 28, 0.35, 3.4)
		burst.one_shot = true
		vfx_root.add_child(burst)
		burst.emitting = true
		await parent.get_tree().create_timer(0.09).timeout
		if is_instance_valid(blade):
			blade.visible = false

	var tw: Tween = vfx_root.create_tween()
	tw.tween_property(light, "light_energy", 0.0, 0.22)
	await tw.finished
	vfx_root.queue_free()


static func play_revive(parent: Node3D, target: Vector3) -> void:
	AudioManager.play_sfx("crystal_heal")
	var vfx_root: Node3D = Node3D.new()
	vfx_root.position = target
	parent.add_child(vfx_root)

	var col_mesh: MeshInstance3D = MeshInstance3D.new()
	var cyl: CylinderMesh = CylinderMesh.new()
	cyl.top_radius = 0.42
	cyl.bottom_radius = 0.55
	cyl.height = 5.2
	col_mesh.mesh = cyl
	col_mesh.position = Vector3(0.0, 2.2, 0.0)
	var cmat: StandardMaterial3D = StandardMaterial3D.new()
	cmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	cmat.albedo_color = Color(1.0, 0.92, 0.55, 0.75)
	cmat.emission_enabled = true
	cmat.emission = Color(1.0, 0.86, 0.38)
	cmat.emission_energy_multiplier = 4.5
	col_mesh.material_override = cmat
	vfx_root.add_child(col_mesh)

	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color("#ffdf72")
	light.light_energy = 7.5
	light.omni_range = 7.5
	vfx_root.add_child(light)

	var sparks: GPUParticles3D = _make_burst_particles(Color(1.0, 0.92, 0.45), 65, 0.75, 3.0)
	sparks.one_shot = true
	vfx_root.add_child(sparks)
	sparks.emitting = true

	var tw: Tween = vfx_root.create_tween().set_parallel(true)
	tw.tween_property(col_mesh, "scale", Vector3(0.15, 1.35, 0.15), 0.55)
	tw.tween_property(light, "light_energy", 0.0, 0.58)
	await tw.finished
	vfx_root.queue_free()


static func play_solar_judgment(parent: Node3D, targets: Array[Vector3], cam: HD2DCamera = null) -> void:
	AudioManager.play_sfx("magic_thunder")
	var vfx_root: Node3D = Node3D.new()
	parent.add_child(vfx_root)
	for t: Vector3 in targets:
		var pillar: MeshInstance3D = MeshInstance3D.new()
		var cyl: CylinderMesh = CylinderMesh.new()
		cyl.top_radius = 0.25
		cyl.bottom_radius = 0.48
		cyl.height = 7.5
		pillar.mesh = cyl
		pillar.position = t + Vector3(0.0, 3.4, 0.0)
		var pmat: StandardMaterial3D = StandardMaterial3D.new()
		pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		pmat.albedo_color = Color(1.0, 0.88, 0.42)
		pmat.emission_enabled = true
		pmat.emission = Color(1.0, 0.78, 0.22)
		pmat.emission_energy_multiplier = 5.5
		pillar.material_override = pmat
		vfx_root.add_child(pillar)
		var burst: GPUParticles3D = _make_burst_particles(Color(1.0, 0.86, 0.35), 55, 0.55, 4.4)
		burst.position = t
		burst.one_shot = true
		vfx_root.add_child(burst)
		burst.emitting = true
		var l: OmniLight3D = OmniLight3D.new()
		l.light_color = Color("#ffd458")
		l.light_energy = 7.5
		l.omni_range = 8.0
		l.position = t + Vector3(0.0, 1.0, 0.0)
		vfx_root.add_child(l)
	if cam != null:
		cam.add_trauma(0.55)
	await parent.get_tree().create_timer(0.45).timeout
	vfx_root.queue_free()


static func _make_burst_particles(col: Color, amount: int, lifetime: float, speed: float) -> GPUParticles3D:
	var gpu: GPUParticles3D = GPUParticles3D.new()
	gpu.amount = amount
	gpu.lifetime = lifetime
	gpu.explosiveness = 0.85

	var pm: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 0.22
	pm.spread = 180.0
	pm.initial_velocity_min = speed * 0.45
	pm.initial_velocity_max = speed
	pm.gravity = Vector3(0.0, 1.2, 0.0)
	gpu.process_material = pm

	var mesh: QuadMesh = QuadMesh.new()
	mesh.size = Vector2(0.14, 0.14)
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = col
	mat.emission_enabled = true
	mat.emission = col
	mat.emission_energy_multiplier = 3.2
	mesh.material = mat
	gpu.draw_pass_1 = mesh
	return gpu
