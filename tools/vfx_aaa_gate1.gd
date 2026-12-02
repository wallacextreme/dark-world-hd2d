extends Node

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run")


func _fail(msg: String) -> void:
	_failures += 1
	push_error("[VFX GATE 1 FAIL] %s" % msg)
	print("[VFX GATE 1 FAIL] %s" % msg)


func _run() -> void:
	var expected_glbs: Array[String] = [
		"vfx_energy_pillar.glb",
		"vfx_slash_arc.glb",
		"vfx_shockwave_ring.glb",
		"vfx_nova_dome.glb",
		"vfx_ice_cluster.glb",
		"vfx_vortex_cone.glb",
		"vfx_rune_disc.glb",
		"vfx_beam_cylinder.glb",
		"vfx_break_shards.glb",
		"vfx_aura_shell.glb",
	]
	for g_name: String in expected_glbs:
		var m: Mesh = VFXController.extract_mesh(g_name)
		if m == null or m.get_surface_count() < 1:
			_fail("Failed to extract mesh from %s" % g_name)

	var shader_paths: Array[String] = [
		"res://shaders/vfx/vfx_erosion_energy.gdshader",
		"res://shaders/vfx/vfx_slash_arc.gdshader",
		"res://shaders/vfx/vfx_break_shatter.gdshader",
		"res://shaders/vfx/vfx_status_aura.gdshader",
	]
	for sp_path: String in shader_paths:
		var sh: Shader = load(sp_path) as Shader
		if sh == null:
			_fail("Failed to load shader %s" % sp_path)

	var stage: Node3D = Node3D.new()
	stage.name = "VFXGate1Stage"
	add_child(stage)

	var cam: Camera3D = Camera3D.new()
	stage.add_child(cam)
	cam.position = Vector3(0.0, 2.8, 6.5)
	cam.look_at(Vector3(0.0, 0.7, 0.0), Vector3.UP)

	var prev_ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	var recipes: Array[String] = ["spell_fire", "spell_slash", "spell_ice", "break_shatter", "fx_aether_beam"]

	for ultra_mode: bool in [true, false]:
		if GameManager != null:
			GameManager.ultra_graphics = ultra_mode
		for b_lv: int in range(4):
			var rid: String = recipes[b_lv % recipes.size()]
			await VFXController.play_effect(stage, rid, Vector3(-2.0, 0.5, 0.0), Vector3(1.5, 0.0, 0.0), b_lv, {"duration": 0.24})
			await get_tree().process_frame
			await get_tree().process_frame
			if VFXController.get_active_shadow_light_count() != 0:
				_fail("Shadow slot leaked after %s (boost=%d ultra=%s)" % [rid, b_lv, str(ultra_mode)])
			if stage.get_child_count() != 1:
				_fail("Orphan nodes left on stage (%d) after %s" % [stage.get_child_count() - 1, rid])
			if not is_equal_approx(Engine.time_scale, 1.0):
				_fail("time_scale leaked: %f" % Engine.time_scale)
				Engine.time_scale = 1.0

	# Verify simultaneous shadow light budget <= 1 in Ultra
	if GameManager != null:
		GameManager.ultra_graphics = true
	VFXController.play_effect(stage, "spell_fire", Vector3(-1.0, 0.0, 0.0), Vector3(1.0, 0.0, 0.0), 3, {"force_shadow": true, "duration": 0.25})
	VFXController.play_effect(stage, "spell_meteor", Vector3(-1.0, 0.0, 0.0), Vector3(1.5, 0.0, 0.0), 3, {"force_shadow": true, "duration": 0.25})
	await get_tree().process_frame
	if VFXController.get_active_shadow_light_count() > 1:
		_fail("Exceeded max 1 dynamic shadow light! count=%d" % VFXController.get_active_shadow_light_count())
	for _i: int in range(28):
		await get_tree().process_frame
	if VFXController.get_active_shadow_light_count() != 0:
		_fail("Shadow light slot failed to release after parallel test (%d)" % VFXController.get_active_shadow_light_count())
	if stage.get_child_count() != 1:
		_fail("Orphan VFX controllers remained after parallel test (%d)" % (stage.get_child_count() - 1))

	if GameManager != null:
		GameManager.ultra_graphics = prev_ultra

	if _failures == 0:
		print("VFX AAA GATE 1 PASSED WITH 0 ERRORS. (10 GLB meshes, 4 shaders, Boost 0..3 & <=1 shadow light budget verified)")
	else:
		print("VFX AAA GATE 1 FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)
