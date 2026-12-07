extends Node3D

const COMBATANT_SCENE: PackedScene = preload("res://scenes/battle/CombatantNode.tscn")
const BATCH2_IDS: Array[String] = [
	"mago_sombrio",
	"espectro_eter",
	"colosso_magitek",
	"arena_spore",
	"arena_b1_behemoth",
]

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run_all")


func _fail(msg: String) -> void:
	_failures += 1
	push_error("[BATCH2_QA FAIL] %s" % msg)
	print("[BATCH2_QA FAIL] %s" % msg)


func _run_all() -> void:
	for _i: int in range(4):
		await get_tree().process_frame
	for child: Node in get_tree().root.get_children():
		if child != self and child is CanvasLayer:
			(child as CanvasLayer).visible = false

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))

	var enemy_map: Dictionary = {}
	for eid: String in BATCH2_IDS:
		var ed: EnemyData = ResourceLoader.load("res://resources/enemies/%s.tres" % eid) as EnemyData
		if ed == null:
			_fail("Missing EnemyData .tres for %s" % eid)
			continue
		enemy_map[eid] = ed
		var alb: Texture2D = AssetManifest.load_sprite_texture(eid)
		var emi: Texture2D = AssetManifest.load_emissive_texture(eid)
		var nrm: Texture2D = AssetManifest.load_normal_texture(eid)
		var glb_path: String = "res://assets/models/enemies/%s/%s.glb" % [eid, eid]
		if alb == null or emi == null or nrm == null or not ResourceLoader.exists(glb_path):
			_fail("Missing assets for %s (alb=%s emi=%s nrm=%s glb=%s)" % [
				eid, str(alb != null), str(emi != null), str(nrm != null), str(ResourceLoader.exists(glb_path))
			])

	if _failures > 0:
		get_tree().quit(_failures)
		return

	await _run_batch2_calibration(enemy_map)
	await _run_normal_abcd(enemy_map["colosso_magitek"] as EnemyData)
	await _run_individual_arena_shots(enemy_map)
	await _run_bestiary_2d_3d_all()

	if _failures == 0:
		print("[BATCH2_QA] ALL 5 BATCH 2 ENEMIES PASSED GODOT D3D12 VALIDATION WITH 0 ERRORS.")
	else:
		print("[BATCH2_QA] FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)


func _build_world_env() -> Environment:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.04, 0.05, 0.09, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.22, 0.27, 0.42, 1.0)
	env.ambient_light_energy = 0.58
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.22
	env.glow_intensity = 0.78
	return env


func _add_stone_floor(parent: Node3D) -> void:
	var fl: MeshInstance3D = MeshInstance3D.new()
	var pl: PlaneMesh = PlaneMesh.new()
	pl.size = Vector2(30.0, 16.0)
	fl.mesh = pl
	var fmat: StandardMaterial3D = StandardMaterial3D.new()
	fmat.albedo_color = Color(0.14, 0.15, 0.19, 1.0)
	fmat.roughness = 0.85
	if FileAccess.file_exists("res://assets/textures/ruins_floor.png"):
		fmat.albedo_texture = ResourceLoader.load("res://assets/textures/ruins_floor.png") as Texture2D
		fmat.uv1_scale = Vector3(8.0, 4.0, 1.0)
		fmat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	fl.material_override = fmat
	parent.add_child(fl)


func _make_vael_sprite(pos: Vector3) -> Sprite3D:
	var spr: Sprite3D = Sprite3D.new()
	spr.texture = AssetManifest.load_sprite_texture("vael")
	spr.hframes = 4
	spr.vframes = 5
	spr.frame = 0
	spr.flip_h = true
	spr.centered = true
	spr.offset = Vector2(0.0, 32.0)
	spr.pixel_size = 0.031
	spr.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	spr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	spr.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS
	spr.position = pos
	return spr


func _run_batch2_calibration(enemy_map: Dictionary) -> void:
	var stage: Node3D = Node3D.new()
	stage.name = "Batch2CalibrationStage"
	add_child(stage)

	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = _build_world_env()
	stage.add_child(we)
	_add_stone_floor(stage)

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_energy = 1.55
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-46.0, 30.0, 0.0)
	stage.add_child(sun)

	var dyn: OmniLight3D = OmniLight3D.new()
	dyn.light_color = Color(1.0, 0.82, 0.56, 1.0)
	dyn.light_energy = 2.4
	dyn.omni_range = 18.0
	dyn.position = Vector3(0.0, 3.2, 3.8)
	stage.add_child(dyn)

	var cam: Camera3D = Camera3D.new()
	cam.fov = 38.0
	cam.position = Vector3(0.0, 2.85, 12.6)
	stage.add_child(cam)
	cam.look_at(Vector3(0.0, 1.45, 0.0), Vector3.UP)
	cam.current = true

	var xs: Array[float] = [-5.4, -3.5, -1.1, 1.15, 3.2]
	var zs: Array[float] = [0.15, -0.15, 0.1, -0.15, 0.15]
	for idx: int in range(BATCH2_IDS.size()):
		var eid: String = BATCH2_IDS[idx]
		var cn: CombatantNode = COMBATANT_SCENE.instantiate() as CombatantNode
		stage.add_child(cn)
		cn.setup_enemy(enemy_map[eid] as EnemyData, Vector3(xs[idx], 0.0, zs[idx]))
		cn.play_state("idle")
		var qm: QuadMesh = cn.sprite_mesh.mesh as QuadMesh
		var has_nrm: bool = bool(cn._shader_mat.get_shader_parameter("has_normal_map"))
		if not has_nrm:
			_fail("%s CombatantNode missing active normal map" % eid)
		print("[CALIBRATION] %s quad=%s has_normal=%s" % [eid, str(qm.size), str(has_nrm)])

	stage.add_child(_make_vael_sprite(Vector3(5.6, 0.0, 0.2)))

	for _f: int in range(6):
		await get_tree().process_frame

	var img: Image = get_viewport().get_texture().get_image()
	var out_p: String = "tools/qa_screenshots/remaster_v3_batch2_calibration.png"
	img.save_png(ProjectSettings.globalize_path("res://" + out_p))
	var blow_pct: float = _calc_blowout_pct(img)
	print("[CALIBRATION] white_blowout=%.2f%% saved=%s" % [blow_pct, out_p])
	if blow_pct >= 2.0:
		_fail("Batch 2 ACES arena white blowout %.2f%% >= 2.0%%" % blow_pct)

	stage.queue_free()
	await get_tree().process_frame


func _render_normal_panel(ed: EnemyData, use_normal: bool, light_pos: Vector3, light_col: Color, light_e: float, env_amb: float) -> Image:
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
	l.omni_range = 12.0
	l.position = light_pos
	sv.add_child(l)

	if env_amb > 0.4:
		var sun: DirectionalLight3D = DirectionalLight3D.new()
		sun.light_energy = 1.4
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
	node.setup_enemy(ed, Vector3.ZERO)
	node.play_state("idle")
	node.set_emissive_tint(ed.emissive_phase1_color, 1.35)
	if node._shader_mat != null:
		node._shader_mat.set_shader_parameter("has_normal_map", use_normal)
		node._shader_mat.set_shader_parameter("normal_depth", 0.90 if use_normal else 0.0)

	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for _f: int in range(4):
		await get_tree().process_frame
	var img: Image = sv.get_texture().get_image()
	sv.queue_free()
	await get_tree().process_frame
	return img


func _run_normal_abcd(ed: EnemyData) -> void:
	var img_a: Image = await _render_normal_panel(ed, false, Vector3(2.8, 2.6, 2.2), Color(1.0, 0.82, 0.50), 4.5, 0.25)
	var img_b: Image = await _render_normal_panel(ed, true, Vector3(2.8, 2.6, 2.2), Color(1.0, 0.82, 0.50), 4.5, 0.25)
	var img_c: Image = await _render_normal_panel(ed, true, Vector3(-2.8, 2.6, 2.2), Color(0.45, 0.78, 1.0), 4.5, 0.25)
	var img_d: Image = await _render_normal_panel(ed, true, Vector3(0.5, 2.4, 2.4), Color(1.0, 0.78, 0.45), 2.8, 0.55)

	var diff_ab: float = _mean_abs_diff(img_a, img_b)
	var diff_bc: float = _mean_abs_diff(img_b, img_c)
	print("[NORMAL_ABCD] colosso_magitek mean_diff_A_vs_B=%.2f mean_diff_B_vs_C=%.2f" % [diff_ab, diff_bc])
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
	combined.save_png(ProjectSettings.globalize_path("res://tools/qa_screenshots/remaster_v3_batch2_normal_abcd.png"))


func _run_individual_arena_shots(enemy_map: Dictionary) -> void:
	for eid: String in BATCH2_IDS:
		var ed: EnemyData = enemy_map[eid] as EnemyData
		var stage: Node3D = Node3D.new()
		add_child(stage)
		var we: WorldEnvironment = WorldEnvironment.new()
		we.environment = _build_world_env()
		stage.add_child(we)
		_add_stone_floor(stage)

		var sun: DirectionalLight3D = DirectionalLight3D.new()
		sun.light_energy = 1.5
		sun.shadow_enabled = true
		sun.rotation_degrees = Vector3(-46.0, 32.0, 0.0)
		stage.add_child(sun)

		var dyn: OmniLight3D = OmniLight3D.new()
		dyn.light_color = Color(1.0, 0.82, 0.56, 1.0)
		dyn.light_energy = 2.4
		dyn.omni_range = 12.0
		dyn.position = Vector3(0.0, 2.6, 2.8)
		stage.add_child(dyn)

		var cam: Camera3D = Camera3D.new()
		cam.fov = 36.0
		cam.position = Vector3(0.0, 2.3 if ed.is_boss else 1.7, 7.6 if ed.is_boss else 5.2)
		stage.add_child(cam)
		cam.look_at(Vector3(0.0, 1.65 if ed.is_boss else 0.95, 0.0), Vector3.UP)
		cam.current = true

		var cn: CombatantNode = COMBATANT_SCENE.instantiate() as CombatantNode
		stage.add_child(cn)
		cn.setup_enemy(ed, Vector3(-1.45 if ed.is_boss else -1.15, 0.0, 0.0))
		cn.play_state("idle")
		stage.add_child(_make_vael_sprite(Vector3(1.85 if ed.is_boss else 1.25, 0.0, 0.1)))

		for _f: int in range(5):
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/qa_screenshots/remaster_arena_%s.png" % eid))
		stage.queue_free()
		await get_tree().process_frame


func _run_bestiary_2d_3d_all() -> void:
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

	for eid: String in BATCH2_IDS:
		bm.set_view_mode_3d(false)
		bm.select_enemy(eid)
		bm.set_anim_state("idle")
		for _i: int in range(4):
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/qa_screenshots/remaster_v3_%s_bestiary_2d.png" % eid))

		bm.set_view_mode_3d(true)
		bm.set_view_3d_angle("front")
		for _j: int in range(4):
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/qa_screenshots/remaster_v3_%s_bestiary_3d.png" % eid))

	bm.set_view_mode_3d(false)
	bm.close_menu()
	if menu_layer != null:
		menu_layer.visible = false
	await get_tree().process_frame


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
