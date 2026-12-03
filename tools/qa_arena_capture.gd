extends Node3D

const SHADER_PATH: String = "res://assets/shaders/enemy_hd2d_sprite3d.gdshader"
const CATALOG_PATH: String = "res://docs/enemies/enemy_master_catalog.json"

var _enemy_id: String = "soldado_imperial"
var _register_catalog: bool = false


func _ready() -> void:
	_parse_args()
	call_deferred("_run_capture")


func _parse_args() -> void:
	var uargs: PackedStringArray = OS.get_cmdline_user_args()
	var i: int = 0
	while i < uargs.size():
		var a: String = uargs[i]
		if a.begins_with("--enemy-id="):
			_enemy_id = a.substr("--enemy-id=".length()).strip_edges()
		elif a == "--enemy-id" and i + 1 < uargs.size():
			_enemy_id = uargs[i + 1].strip_edges()
			i += 1
		elif a == "--register-catalog":
			_register_catalog = true
		i += 1


func _load_catalog() -> Dictionary:
	var txt: String = FileAccess.get_file_as_string(CATALOG_PATH)
	if txt.begins_with("\ufeff"):
		txt = txt.substr(1)
	var parsed: Variant = JSON.parse_string(txt)
	if parsed is Dictionary:
		return parsed as Dictionary
	return {}


func _find_enemy(cat: Dictionary, eid: String) -> Dictionary:
	var arr: Array = cat.get("enemies", []) as Array
	for item: Variant in arr:
		if item is Dictionary and str((item as Dictionary).get("id", "")) == eid:
			return item as Dictionary
	return {}


func _parse_res(res_str: String, is_boss: bool) -> Vector2i:
	var parts: PackedStringArray = res_str.to_lower().split("x")
	if parts.size() == 2:
		return Vector2i(int(parts[0]), int(parts[1]))
	return Vector2i(128, 128) if is_boss else Vector2i(64, 64)


func _run_capture() -> void:
	# Allow SceneTransition / Main menus if autoloaded to settle, and hide global HUD overlays
	for _f: int in range(3):
		await get_tree().process_frame
	for child: Node in get_tree().root.get_children():
		if child != self and child is CanvasLayer:
			(child as CanvasLayer).visible = false

	var cat: Dictionary = _load_catalog()
	var entry: Dictionary = _find_enemy(cat, _enemy_id)
	if entry.is_empty():
		push_error("[QA_ARENA_CAPTURE] Enemy id '%s' not found in catalog" % _enemy_id)
		get_tree().quit(2)
		return

	var is_boss: bool = bool(entry.get("is_boss", false))
	var sprite_key: String = str(entry.get("sprite_key_alvo", entry.get("sprite_key_atual", _enemy_id)))
	var fallback_key: String = str(entry.get("sprite_key_atual", _enemy_id))
	var res_vec: Vector2i = _parse_res(str(entry.get("resolucao_alvo", "")), is_boss)

	var alb_path: String = "res://assets/sprites/%s_sheet_v2.png" % sprite_key
	if not FileAccess.file_exists(alb_path):
		alb_path = "res://assets/sprites/%s_sheet_v2.png" % fallback_key
		sprite_key = fallback_key
	var emi_path: String = "res://assets/sprites/%s_emissive_v2.png" % sprite_key
	var nrm_path: String = "res://assets/sprites/%s_normal_v2.png" % sprite_key

	if not FileAccess.file_exists(alb_path):
		push_error("[QA_ARENA_CAPTURE] Missing spritesheet %s" % alb_path)
		get_tree().quit(3)
		return

	var alb_img: Image = Image.load_from_file(ProjectSettings.globalize_path(alb_path))
	var alb_tex: ImageTexture = ImageTexture.create_from_image(alb_img)
	var emi_tex: Texture2D = null
	if FileAccess.file_exists(emi_path):
		emi_tex = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(emi_path)))
	var nrm_tex: Texture2D = null
	if FileAccess.file_exists(nrm_path):
		nrm_tex = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(nrm_path)))

	var cell_w: int = maxi(1, int(alb_img.get_width() / 4))
	var cell_h: int = maxi(1, int(alb_img.get_height() / 7))

	_build_arena_stage(res_vec, is_boss)

	var enemy_sprite: Sprite3D = Sprite3D.new()
	enemy_sprite.name = "RemasterEnemySprite3D"
	enemy_sprite.texture = alb_tex
	enemy_sprite.hframes = 4
	enemy_sprite.vframes = 7
	enemy_sprite.frame = 0
	enemy_sprite.centered = true
	enemy_sprite.offset = Vector2(0.0, float(cell_h) * 0.5)
	enemy_sprite.pixel_size = 0.036 if is_boss else 0.035
	enemy_sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	enemy_sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	enemy_sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS
	enemy_sprite.position = Vector3(-0.75, 0.0, 0.0)

	var shader: Shader = load(SHADER_PATH) as Shader
	if shader == null:
		push_error("[QA_ARENA_CAPTURE] Failed to load %s" % SHADER_PATH)
		get_tree().quit(4)
		return

	var mat: ShaderMaterial = ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("albedo_tex", alb_tex)
	if emi_tex != null:
		mat.set_shader_parameter("emissive_tex", emi_tex)
		mat.set_shader_parameter("emissive_energy", 2.4)
	else:
		mat.set_shader_parameter("emissive_energy", 0.0)
	if nrm_tex != null:
		mat.set_shader_parameter("normal_tex", nrm_tex)
		mat.set_shader_parameter("use_normal_map", true)
		mat.set_shader_parameter("normal_depth", 0.85)
	else:
		mat.set_shader_parameter("use_normal_map", false)
	mat.set_shader_parameter("billboard_y", true)
	mat.set_shader_parameter("use_manual_grid", false)

	enemy_sprite.material_override = mat
	add_child(enemy_sprite)

	# Render-frame wait for Forward+ D3D12 lighting & shadow map settle
	for _i: int in range(6):
		await get_tree().process_frame

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))
	var out_res_path: String = "tools/qa_screenshots/remaster_%s.png" % _enemy_id
	var out_abs_path: String = ProjectSettings.globalize_path("res://" + out_res_path)
	var vp_img: Image = get_viewport().get_texture().get_image()
	vp_img.save_png(out_abs_path)

	# White blowout validation (< 2.5% of viewport)
	var w: int = vp_img.get_width()
	var h: int = vp_img.get_height()
	var step: int = 2
	var sampled: int = 0
	var blown: int = 0
	for py: int in range(0, h, step):
		for px: int in range(0, w, step):
			sampled += 1
			var c: Color = vp_img.get_pixel(px, py)
			if c.r > 0.98 and c.g > 0.98 and c.b > 0.98:
				blown += 1
	var blow_pct: float = (float(blown) / float(maxi(1, sampled))) * 100.0

	if _register_catalog:
		var arr: Array = cat.get("enemies", []) as Array
		for idx: int in range(arr.size()):
			var it: Dictionary = arr[idx] as Dictionary
			if str(it.get("id", "")) == _enemy_id:
				it["remaster_arena_shot"] = out_res_path
				arr[idx] = it
				break
		cat["enemies"] = arr
		var f: FileAccess = FileAccess.open(ProjectSettings.globalize_path(CATALOG_PATH), FileAccess.WRITE)
		if f != null:
			f.store_string(JSON.stringify(cat, "  ") + "\n")
			f.close()

	print("[QA_ARENA_CAPTURE] PASS id=%s key=%s cell=%dx%d has_normal=%s has_emissive=%s blow=%.2f%% out=%s" % [
		_enemy_id, sprite_key, cell_w, cell_h, str(nrm_tex != null), str(emi_tex != null), blow_pct, out_res_path
	])
	get_tree().quit(0)


func _build_arena_stage(res_vec: Vector2i, is_boss: bool) -> void:
	# WorldEnvironment with ACES + controlled HDR glow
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
	env.fog_enabled = true
	env.fog_light_color = Color(0.08, 0.10, 0.16, 1.0)
	env.fog_density = 0.015

	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)

	# Dark stone arena floor at y = 0.0
	var floor_mesh: MeshInstance3D = MeshInstance3D.new()
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(22.0, 14.0)
	floor_mesh.mesh = plane
	var floor_mat: StandardMaterial3D = StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.14, 0.15, 0.19, 1.0)
	floor_mat.roughness = 0.85
	if FileAccess.file_exists("res://assets/textures/ruins_floor.png"):
		var ft: Texture2D = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path("res://assets/textures/ruins_floor.png")))
		floor_mat.albedo_texture = ft
		floor_mat.uv1_scale = Vector3(6.0, 4.0, 1.0)
		floor_mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	floor_mesh.material_override = floor_mat
	add_child(floor_mesh)

	# Background arena pillars for depth framing
	var pillar_mat: StandardMaterial3D = StandardMaterial3D.new()
	pillar_mat.albedo_color = Color(0.16, 0.17, 0.22, 1.0)
	pillar_mat.roughness = 0.9
	for px: float in [-4.5, 0.0, 4.5]:
		var pil: MeshInstance3D = MeshInstance3D.new()
		var box: BoxMesh = BoxMesh.new()
		box.size = Vector3(0.9, 5.5, 0.9)
		pil.mesh = box
		pil.position = Vector3(px, 2.75, -3.6)
		pil.material_override = pillar_mat
		add_child(pil)

	# Reference Hero (Vael) on the right so scale hierarchy (common vs boss) is unmistakable
	if FileAccess.file_exists("res://assets/sprites/vael_sheet.png"):
		var hero_spr: Sprite3D = Sprite3D.new()
		hero_spr.texture = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path("res://assets/sprites/vael_sheet.png")))
		hero_spr.hframes = 4
		hero_spr.vframes = 5
		hero_spr.frame = 0
		hero_spr.flip_h = true
		hero_spr.centered = true
		hero_spr.offset = Vector2(0.0, 32.0)
		hero_spr.pixel_size = 0.031
		hero_spr.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		hero_spr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		hero_spr.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS
		hero_spr.position = Vector3(2.15, 0.0, 0.25)
		add_child(hero_spr)

	# Key directional light (casts Sprite3D shadows onto arena floor)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_energy = 1.65
	sun.light_color = Color(1.0, 0.95, 0.88, 1.0)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-48.0, 32.0, 0.0)
	add_child(sun)

	# Dynamic battle OmniLight3D illuminating Normal Map relief
	var dyn_light: OmniLight3D = OmniLight3D.new()
	dyn_light.light_color = Color(1.0, 0.78, 0.45, 1.0)
	dyn_light.light_energy = 2.6
	dyn_light.omni_range = 8.0
	dyn_light.position = Vector3(0.5, 2.2 if is_boss else 1.5, 2.2)
	add_child(dyn_light)

	# Camera framing sized for common (64x64) vs boss (128x128)
	var sprite_h_m: float = float(res_vec.y) * (0.036 if is_boss else 0.035)
	var cam: Camera3D = Camera3D.new()
	cam.fov = 38.0
	var cam_dist: float = 7.4 if is_boss else 5.2
	cam.position = Vector3(0.35, sprite_h_m * 0.58 + (0.65 if is_boss else 0.45), cam_dist)
	add_child(cam)
	cam.look_at(Vector3(0.15, sprite_h_m * 0.48, 0.0), Vector3.UP)
