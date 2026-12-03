extends Node3D

const COMBATANT_SCENE: PackedScene = preload("res://scenes/battle/CombatantNode.tscn")
const SEQUENCER_SCENE: PackedScene = preload("res://scenes/battle/BossSkillSequencer.tscn")

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run_all")


func _fail(msg: String) -> void:
	_failures += 1
	push_error("[OBS_QA FAIL] %s" % msg)
	print("[OBS_QA FAIL] %s" % msg)


func _run_all() -> void:
	for _i: int in range(4):
		await get_tree().process_frame
	for child: Node in get_tree().root.get_children():
		if child != self and child is CanvasLayer:
			(child as CanvasLayer).visible = false

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))

	var obs_data: EnemyData = ResourceLoader.load("res://resources/enemies/observador.tres") as EnemyData
	var col_data: EnemyData = ResourceLoader.load("res://resources/enemies/colosso_magitek.tres") as EnemyData
	if obs_data == null or col_data == null:
		_fail("Failed to load observador.tres or colosso_magitek.tres")
		get_tree().quit(1)
		return

	# Check AssetManifest 3-pass loading
	var tex_alb: Texture2D = AssetManifest.load_sprite_texture("observador")
	var tex_emi: Texture2D = AssetManifest.load_emissive_texture("observador")
	var tex_nrm: Texture2D = AssetManifest.load_normal_texture("observador")
	if tex_alb == null or tex_emi == null or tex_nrm == null:
		_fail("AssetManifest missing 3-pass textures (alb=%s emi=%s nrm=%s)" % [str(tex_alb != null), str(tex_emi != null), str(tex_nrm != null)])

	# 1. Calibration: Colosso Magitek vs Observador vs Vael in real ACES arena
	await _run_calibration_stage(col_data, obs_data)

	# 2. Normal Map A/B/C/D proof via real CombatantNode + sprite_flash.gdshader
	await _run_normal_abcd(obs_data)

	# 3. Bestiary 2D + 3D GLB angles + BossSkillSequencer VFX test
	await _run_bestiary_and_vfx(obs_data)

	if _failures == 0:
		print("[OBS_QA] ALL GODOT D3D12 VALIDATIONS PASSED WITH 0 ERRORS.")
	else:
		print("[OBS_QA] FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)


func _build_world_env() -> Environment:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.04, 0.05, 0.09, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.20, 0.25, 0.40, 1.0)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.22
	env.glow_intensity = 0.8
	return env


func _add_stone_floor(parent: Node3D) -> void:
	var fl: MeshInstance3D = MeshInstance3D.new()
	var pl: PlaneMesh = PlaneMesh.new()
	pl.size = Vector2(22.0, 14.0)
	fl.mesh = pl
	var fmat: StandardMaterial3D = StandardMaterial3D.new()
	fmat.albedo_color = Color(0.14, 0.15, 0.19, 1.0)
	fmat.roughness = 0.85
	if FileAccess.file_exists("res://assets/textures/ruins_floor.png"):
		fmat.albedo_texture = ResourceLoader.load("res://assets/textures/ruins_floor.png") as Texture2D
		fmat.uv1_scale = Vector3(6.0, 4.0, 1.0)
		fmat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	fl.material_override = fmat
	parent.add_child(fl)


func _run_calibration_stage(col_data: EnemyData, obs_data: EnemyData) -> void:
	var stage: Node3D = Node3D.new()
	stage.name = "CalibrationStage"
	add_child(stage)

	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = _build_world_env()
	stage.add_child(we)
	_add_stone_floor(stage)

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_energy = 1.65
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-48.0, 32.0, 0.0)
	stage.add_child(sun)

	var dyn: OmniLight3D = OmniLight3D.new()
	dyn.light_color = Color(1.0, 0.78, 0.45, 1.0)
	dyn.light_energy = 2.6
	dyn.omni_range = 10.0
	dyn.position = Vector3(0.0, 2.4, 2.5)
	stage.add_child(dyn)

	var cam: Camera3D = Camera3D.new()
	cam.fov = 38.0
	cam.position = Vector3(0.0, 2.8, 8.6)
	stage.add_child(cam)
	cam.look_at(Vector3(0.0, 1.85, 0.0), Vector3.UP)
	cam.current = true

	var col_node: CombatantNode = COMBATANT_SCENE.instantiate() as CombatantNode
	stage.add_child(col_node)
	col_node.setup_enemy(col_data, Vector3(-2.5, 0.0, 0.0))
	col_node.play_state("idle")

	var obs_node: CombatantNode = COMBATANT_SCENE.instantiate() as CombatantNode
	stage.add_child(obs_node)
	obs_node.setup_enemy(obs_data, Vector3(0.25, 0.0, 0.25))
	obs_node.play_state("idle")

	var vael_spr: Sprite3D = Sprite3D.new()
	vael_spr.texture = AssetManifest.load_sprite_texture("vael")
	vael_spr.hframes = 4
	vael_spr.vframes = 5
	vael_spr.frame = 0
	vael_spr.flip_h = true
	vael_spr.centered = true
	vael_spr.offset = Vector2(0.0, 32.0)
	vael_spr.pixel_size = 0.031
	vael_spr.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	vael_spr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	vael_spr.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS
	vael_spr.position = Vector3(2.75, 0.0, 0.35)
	stage.add_child(vael_spr)

	for _f: int in range(6):
		await get_tree().process_frame

	var col_q: QuadMesh = col_node.sprite_mesh.mesh as QuadMesh
	var obs_q: QuadMesh = obs_node.sprite_mesh.mesh as QuadMesh
	var img: Image = get_viewport().get_texture().get_image()
	var out_p: String = "tools/qa_screenshots/observador_calibration_vs_colosso.png"
	img.save_png(ProjectSettings.globalize_path("res://" + out_p))

	var blow_pct: float = _calc_blowout_pct(img)
	print("[CALIBRATION] colosso_quad=%s obs_quad=%s obs_scale_mult=%.2f has_normal=%s blow=%.2f%% out=%s" % [
		str(col_q.size), str(obs_q.size), obs_data.boss_scale_multiplier,
		str(obs_node._shader_mat.get_shader_parameter("has_normal_map")), blow_pct, out_p
	])
	if blow_pct >= 2.5:
		_fail("Calibration arena ACES blowout %.2f%% >= 2.5%%" % blow_pct)

	stage.queue_free()
	await get_tree().process_frame


func _render_normal_panel(obs_data: EnemyData, use_normal: bool, light_pos: Vector3, light_col: Color, light_e: float, env_amb: float) -> Image:
	var sv: SubViewport = SubViewport.new()
	sv.size = Vector2i(320, 320)
	sv.own_world_3d = true
	sv.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(sv)

	var w3: World3D = World3D.new()
	sv.world_3d = w3

	var env: Environment = _build_world_env()
	env.ambient_light_energy = env_amb
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	sv.add_child(we)

	var l: OmniLight3D = OmniLight3D.new()
	l.light_color = light_col
	l.light_energy = light_e
	l.omni_range = 10.0
	l.position = light_pos
	sv.add_child(l)

	if env_amb > 0.4:
		var sun: DirectionalLight3D = DirectionalLight3D.new()
		sun.light_energy = 1.5
		sun.rotation_degrees = Vector3(-48.0, 32.0, 0.0)
		sv.add_child(sun)

	var cam: Camera3D = Camera3D.new()
	cam.fov = 34.0
	cam.position = Vector3(0.0, 2.25, 6.2)
	sv.add_child(cam)
	cam.look_at(Vector3(0.0, 2.15, 0.0), Vector3.UP)
	cam.current = true

	var node: CombatantNode = COMBATANT_SCENE.instantiate() as CombatantNode
	sv.add_child(node)
	node.setup_enemy(obs_data, Vector3.ZERO)
	node.play_state("idle")
	node.set_emissive_tint(obs_data.emissive_phase1_color, 1.35)
	if node._shader_mat != null:
		node._shader_mat.set_shader_parameter("has_normal_map", use_normal)
		node._shader_mat.set_shader_parameter("normal_depth", 0.85 if use_normal else 0.0)

	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for _f: int in range(4):
		await get_tree().process_frame
	var img: Image = sv.get_texture().get_image()
	sv.queue_free()
	await get_tree().process_frame
	return img


func _run_normal_abcd(obs_data: EnemyData) -> void:
	var img_a: Image = await _render_normal_panel(obs_data, false, Vector3(2.8, 2.6, 2.2), Color(1.0, 0.82, 0.50), 4.5, 0.25)
	var img_b: Image = await _render_normal_panel(obs_data, true, Vector3(2.8, 2.6, 2.2), Color(1.0, 0.82, 0.50), 4.5, 0.25)
	var img_c: Image = await _render_normal_panel(obs_data, true, Vector3(-2.8, 2.6, 2.2), Color(0.45, 0.78, 1.0), 4.5, 0.25)
	var img_d: Image = await _render_normal_panel(obs_data, true, Vector3(0.5, 2.4, 2.4), Color(1.0, 0.78, 0.45), 2.8, 0.55)

	# Verify pixel difference between A (no normal) and B (with normal) AND between B (Right light) and C (Left light)
	var diff_ab: float = _mean_abs_diff(img_a, img_b)
	var diff_bc: float = _mean_abs_diff(img_b, img_c)
	print("[NORMAL_ABCD] mean_diff_A_vs_B=%.2f mean_diff_B_vs_C=%.2f" % [diff_ab, diff_bc])
	if diff_ab < 0.8:
		_fail("Normal map enabled (B) had too little effect vs disabled (A): %.2f" % diff_ab)
	if diff_bc < 1.2:
		_fail("Directional light flip (B right vs C left) showed too little relief change: %.2f" % diff_bc)

	var combined: Image = Image.create(1280, 320, false, Image.FORMAT_RGBA8)
	for pair: Array in [[img_a, 0], [img_b, 320], [img_c, 640], [img_d, 960]]:
		var p_img: Image = pair[0] as Image
		if p_img.get_format() != Image.FORMAT_RGBA8:
			p_img.convert(Image.FORMAT_RGBA8)
		combined.blit_rect(p_img, Rect2i(0, 0, 320, 320), Vector2i(int(pair[1]), 0))
	combined.save_png(ProjectSettings.globalize_path("res://tools/qa_screenshots/observador_normal_abcd.png"))


func _run_bestiary_and_vfx(obs_data: EnemyData) -> void:
	var bm: BestiaryMenu = SceneTransition.get_global_menu("BestiaryMenu") as BestiaryMenu
	if bm == null:
		_fail("BestiaryMenu missing from SceneTransition")
		return

	var menu_layer: CanvasLayer = bm.get_parent() as CanvasLayer
	if menu_layer != null:
		menu_layer.visible = true

	GameManager.set_state(GameManager.GameState.EXPLORATION)
	await bm.open_menu(false)
	bm.set_studio_mode(true)
	bm.select_enemy("observador")

	for st_name: String in ["idle", "move", "windup", "attack_phys", "attack_magic", "hit", "death"]:
		bm.set_anim_state(st_name)
		await get_tree().process_frame
	bm.toggle_boss_phase()
	bm.set_anim_state("windup")
	for _i: int in range(6):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/qa_screenshots/observador_bestiary_2d.png"))

	# Test 3D GLB Viewer + Angle Controls
	bm.set_view_mode_3d(true)
	for ang: String in ["front", "back", "left", "right", "front"]:
		bm.set_view_3d_angle(ang)
		await get_tree().process_frame
		await get_tree().process_frame
	for _j: int in range(4):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/qa_screenshots/observador_bestiary_3d.png"))
	bm.set_view_mode_3d(false)
	bm.close_menu()
	if menu_layer != null:
		menu_layer.visible = false
	await get_tree().process_frame

	# Live BossSkillSequencer.play_ultimate() + VFXController test
	var vstage: Node3D = Node3D.new()
	vstage.name = "BossUltStage"
	add_child(vstage)
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = _build_world_env()
	vstage.add_child(we)
	_add_stone_floor(vstage)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_energy = 1.4
	sun.rotation_degrees = Vector3(-48.0, 32.0, 0.0)
	vstage.add_child(sun)

	var cam: Camera3D = Camera3D.new()
	cam.fov = 38.0
	cam.position = Vector3(0.0, 2.8, 7.6)
	vstage.add_child(cam)
	cam.look_at(Vector3(0.0, 1.5, 0.0), Vector3.UP)
	cam.current = true

	var boss_n: CombatantNode = COMBATANT_SCENE.instantiate() as CombatantNode
	vstage.add_child(boss_n)
	boss_n.setup_enemy(obs_data, Vector3(-2.1, 0.0, 0.0))
	boss_n.play_state("idle")

	var ult_atk: EnemyAttackData = obs_data.enemy_attacks[3]
	var tgts: Array[Vector3] = [Vector3(2.0, 0.4, -0.4), Vector3(2.2, 0.4, 0.5)]
	var seq: BossSkillSequencer = SEQUENCER_SCENE.instantiate() as BossSkillSequencer
	vstage.add_child(seq)

	var impact_called: Dictionary = {"done": false}
	seq.play_ultimate(vstage, boss_n, ult_atk, tgts, null, null, func() -> void:
		impact_called["done"] = true
	)

	# Capture mid-ultimate during active 3D ocular beam execution (~1.22s)
	await get_tree().create_timer(1.22).timeout
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/qa_screenshots/observador_bestiary_vfx.png"))

	# Wait for sequence cleanup
	for _w: int in range(60):
		await get_tree().process_frame
		if not is_instance_valid(seq) and VFXController.get_active_shadow_light_count() == 0:
			break

	if not bool(impact_called["done"]):
		_fail("BossSkillSequencer did not fire on_impact callback for observador_ult")
	if VFXController.get_active_shadow_light_count() != 0:
		_fail("Shadow light slot leaked after BossSkillSequencer: %d" % VFXController.get_active_shadow_light_count())

	# Also exercise fx_antimagic_cone cleanly
	await EnemyVFXLibrary.play_preset(vstage, "fx_antimagic_cone", boss_n.get_center_world_pos(), tgts, null, "boss_roar", 1.2, 2)
	for _k: int in range(4):
		await get_tree().process_frame
	if VFXController.get_active_shadow_light_count() != 0:
		_fail("Shadow light slot leaked after fx_antimagic_cone")

	vstage.queue_free()


func _calc_blowout_pct(img: Image) -> float:
	var w: int = img.get_width()
	var h: int = img.get_height()
	var sampled: int = 0
	var blown: int = 0
	for py: int in range(0, h, 2):
		for px: int in range(0, w, 2):
			sampled += 1
			var c: Color = img.get_pixel(px, py)
			if c.r > 0.98 and c.g > 0.98 and c.b > 0.98:
				blown += 1
	return (float(blown) / float(maxi(1, sampled))) * 100.0


func _mean_abs_diff(a: Image, b: Image) -> float:
	var w: int = mini(a.get_width(), b.get_width())
	var h: int = mini(a.get_height(), b.get_height())
	var total: float = 0.0
	var cnt: int = 0
	for y: int in range(0, h, 2):
		for x: int in range(0, w, 2):
			var ca: Color = a.get_pixel(x, y)
			var cb: Color = b.get_pixel(x, y)
			total += absf(ca.r - cb.r) + absf(ca.g - cb.g) + absf(ca.b - cb.b)
			cnt += 1
	return (total / float(maxi(1, cnt))) * 255.0
