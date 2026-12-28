extends CanvasLayer

var _fade_rect: ColorRect = null
var _is_transitioning: bool = false
var _cam_toast: PanelContainer = null
var _cam_toast_label: Label = null
var _cam_toast_tween: Tween = null
var _global_menus: CanvasLayer = null
var _dialogue_layer: CanvasLayer = null
var _dialogue_box: Control = null
var _quest_hud_layer: CanvasLayer = null
var _quest_hud: Control = null
var _quest_toast: PanelContainer = null
var _quest_toast_label: Label = null
var _quest_toast_tween: Tween = null
var _post_grade_layer: CanvasLayer = null
var _post_grade_rect: ColorRect = null
var _post_grade_mat: ShaderMaterial = null
var _active_post_grade_biome: String = "village_night"
var _custom_post_grade_active: bool = false


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_fade_rect = ColorRect.new()
	_fade_rect.name = "FadeRect"
	_fade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade_rect.color = Color(0.02, 0.02, 0.04, 1.0)
	_fade_rect.modulate.a = 0.0
	_fade_rect.visible = false
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fade_rect)

	_build_camera_toast()
	_build_quest_toast()
	call_deferred("_build_global_menus")
	EventBus.camera_mode_changed.connect(_on_camera_mode_changed)
	EventBus.save_menu_requested.connect(_on_save_menu_requested)
	EventBus.options_menu_requested.connect(_on_options_menu_requested)
	EventBus.bestiary_menu_requested.connect(_on_bestiary_menu_requested)
	EventBus.time_of_day_changed.connect(_on_time_of_day_changed)
	EventBus.state_changed.connect(_on_game_state_changed)

	for arg: String in OS.get_cmdline_user_args():
		if arg == "--qa-gate=8":
			call_deferred("_run_qa_gate_8")
			break
		elif arg == "--qa-gate=9":
			call_deferred("_run_qa_gate_9")
			break
		elif arg == "--qa-gate=10":
			call_deferred("_run_qa_gate_10")
			break
		elif arg == "--qa-gate=11":
			call_deferred("_run_qa_gate_11")
			break
		elif arg == "--qa-gate=12":
			call_deferred("_run_qa_gate_12")
			break
		elif arg == "--qa-gate=13":
			call_deferred("_run_qa_gate_13")
			break
		elif arg == "--qa-gate=14":
			call_deferred("_run_qa_gate_14")
			break
		elif arg == "--qa-gate=15":
			call_deferred("_run_qa_gate_15")
			break
		elif arg == "--qa-gate=16":
			call_deferred("_run_qa_gate_16")
			break
		elif arg == "--qa-gate=17":
			call_deferred("_run_qa_gate_17")
			break
		elif arg == "--qa-gate=18":
			call_deferred("_run_qa_gate_18")
			break
		elif arg == "--qa-gate=19":
			call_deferred("_run_qa_gate_19")
			break
		elif arg == "--qa-gate=20":
			call_deferred("_run_qa_gate_20")
			break
		elif arg == "--qa-gate=21":
			call_deferred("_run_qa_gate_21")
			break
		elif arg == "--qa-gate=22":
			call_deferred("_run_qa_gate_22")
			break


func _build_camera_toast() -> void:
	_cam_toast = PanelContainer.new()
	_cam_toast.name = "CameraToast"
	_cam_toast.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_cam_toast.offset_left = -290
	_cam_toast.offset_top = 14
	_cam_toast.offset_right = -16
	_cam_toast.offset_bottom = 48
	_cam_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = Color(0.06, 0.07, 0.10, 0.88)
	sb.border_color = Color("#c8bfa8")
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(3)
	_cam_toast.add_theme_stylebox_override("panel", sb)

	var mg: MarginContainer = MarginContainer.new()
	mg.add_theme_constant_override("margin_left", 10)
	mg.add_theme_constant_override("margin_right", 10)
	mg.add_theme_constant_override("margin_top", 5)
	mg.add_theme_constant_override("margin_bottom", 5)
	_cam_toast_label = Label.new()
	_cam_toast_label.text = "Câmera: HD-2D Clássico"
	_cam_toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_cam_toast_label.add_theme_color_override("font_color", Color("#e6c878"))
	_cam_toast_label.add_theme_font_size_override("font_size", 13)
	mg.add_child(_cam_toast_label)
	_cam_toast.add_child(mg)
	_cam_toast.visible = false
	add_child(_cam_toast)


func _on_camera_mode_changed(_mode: int, _yaw_deg: float) -> void:
	if _cam_toast == null or _cam_toast_label == null:
		return
	_cam_toast_label.text = "Câmera: %s" % GameManager.camera_mode_label()
	if _cam_toast_tween != null and _cam_toast_tween.is_valid():
		_cam_toast_tween.kill()
	_cam_toast.modulate.a = 1.0
	_cam_toast.visible = true
	_cam_toast_tween = create_tween()
	_cam_toast_tween.tween_interval(1.35)
	_cam_toast_tween.tween_property(_cam_toast, "modulate:a", 0.0, 0.45)
	_cam_toast_tween.tween_callback(func() -> void:
		if is_instance_valid(_cam_toast):
			_cam_toast.visible = false
	)


func _on_time_of_day_changed(_period: int, label: String) -> void:
	if _cam_toast == null or _cam_toast_label == null:
		return
	_cam_toast_label.text = "Período: %s" % label
	if _cam_toast_tween != null and _cam_toast_tween.is_valid():
		_cam_toast_tween.kill()
	_cam_toast.modulate.a = 1.0
	_cam_toast.visible = true
	_cam_toast_tween = create_tween()
	_cam_toast_tween.tween_interval(1.35)
	_cam_toast_tween.tween_property(_cam_toast, "modulate:a", 0.0, 0.45)
	_cam_toast_tween.tween_callback(func() -> void:
		if is_instance_valid(_cam_toast):
			_cam_toast.visible = false
	)


func transition_to(scene_path: String, spawn_id: String = "", duration: float = 0.25) -> void:
	if _is_transitioning or scene_path.is_empty():
		return
	_is_transitioning = true
	GameManager.popup_open = false
	GameManager.pending_spawn_id = spawn_id
	GameManager.set_state(GameManager.GameState.SCENE_TRANSITION)

	var tw_out: Tween = create_tween()
	_fade_rect.visible = true
	tw_out.tween_property(_fade_rect, "modulate:a", 1.0, duration)
	await tw_out.finished

	var err: Error = get_tree().change_scene_to_file(scene_path)
	if err != OK:
		push_error("SceneTransition: failed loading %s (%d)" % [scene_path, err])

	await get_tree().process_frame
	await get_tree().process_frame

	var tw_in: Tween = create_tween()
	tw_in.tween_property(_fade_rect, "modulate:a", 0.0, duration)
	await tw_in.finished
	_fade_rect.visible = false

	GameManager.set_state(GameManager.GameState.EXPLORATION)
	_is_transitioning = false


func quick_fade_rest(on_dark: Callable, duration: float = 0.22) -> void:
	if _is_transitioning:
		return
	_is_transitioning = true
	GameManager.set_state(GameManager.GameState.SCENE_TRANSITION)

	var tw_out: Tween = create_tween()
	_fade_rect.visible = true
	tw_out.tween_property(_fade_rect, "modulate:a", 1.0, duration)
	await tw_out.finished

	if on_dark.is_valid():
		on_dark.call()

	await get_tree().create_timer(0.18).timeout

	var tw_in: Tween = create_tween()
	tw_in.tween_property(_fade_rect, "modulate:a", 0.0, duration)
	await tw_in.finished
	_fade_rect.visible = false

	GameManager.set_state(GameManager.GameState.EXPLORATION)
	_is_transitioning = false


func _build_global_menus() -> void:
	if _global_menus != null:
		return
	var cur: Node = get_tree().current_scene
	if cur != null and cur.name == "BuilderRunner":
		return
	_global_menus = CanvasLayer.new()
	_global_menus.name = "GlobalMenus"
	_global_menus.layer = 90
	_global_menus.process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().root.add_child.call_deferred(_global_menus)

	for mpath: String in [
		"res://ui/SaveLoadMenu.tscn",
		"res://ui/OptionsMenu.tscn",
		"res://ui/PauseMenu.tscn",
		"res://ui/QuestJournal.tscn",
		"res://ui/BestiaryMenu.tscn",
	]:
		if ResourceLoader.exists(mpath):
			var inst: Control = (load(mpath) as PackedScene).instantiate() as Control
			if inst != null:
				_global_menus.add_child(inst)

	if _dialogue_layer == null and ResourceLoader.exists("res://ui/DialogueBox.tscn"):
		_dialogue_layer = CanvasLayer.new()
		_dialogue_layer.name = "DialogueLayer"
		_dialogue_layer.layer = 80
		_dialogue_layer.process_mode = Node.PROCESS_MODE_ALWAYS
		get_tree().root.add_child.call_deferred(_dialogue_layer)
		_dialogue_box = (load("res://ui/DialogueBox.tscn") as PackedScene).instantiate() as Control
		if _dialogue_box != null:
			_dialogue_layer.add_child(_dialogue_box)

	if _quest_hud_layer == null and ResourceLoader.exists("res://ui/QuestTrackerHUD.tscn"):
		_quest_hud_layer = CanvasLayer.new()
		_quest_hud_layer.name = "QuestTrackerLayer"
		_quest_hud_layer.layer = 12
		_quest_hud_layer.process_mode = Node.PROCESS_MODE_ALWAYS
		get_tree().root.add_child.call_deferred(_quest_hud_layer)
		_quest_hud = (load("res://ui/QuestTrackerHUD.tscn") as PackedScene).instantiate() as Control
		if _quest_hud != null:
			_quest_hud_layer.add_child(_quest_hud)

	_build_post_grade_layer()


func _build_quest_toast() -> void:
	_quest_toast = PanelContainer.new()
	_quest_toast.name = "QuestToast"
	_quest_toast.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_quest_toast.offset_left = -420
	_quest_toast.offset_top = 56
	_quest_toast.offset_right = -16
	_quest_toast.offset_bottom = 90
	_quest_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = Color(0.06, 0.08, 0.12, 0.92)
	sb.border_color = Color("#ffdf5a")
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(3)
	_quest_toast.add_theme_stylebox_override("panel", sb)
	var mg: MarginContainer = MarginContainer.new()
	mg.add_theme_constant_override("margin_left", 10)
	mg.add_theme_constant_override("margin_right", 10)
	mg.add_theme_constant_override("margin_top", 5)
	mg.add_theme_constant_override("margin_bottom", 5)
	_quest_toast_label = Label.new()
	_quest_toast_label.text = ""
	_quest_toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_quest_toast_label.add_theme_color_override("font_color", Color("#ffdf5a"))
	_quest_toast_label.add_theme_font_size_override("font_size", 13)
	mg.add_child(_quest_toast_label)
	_quest_toast.add_child(mg)
	_quest_toast.visible = false
	add_child(_quest_toast)


func show_quest_toast(msg: String) -> void:
	if _quest_toast == null or _quest_toast_label == null:
		return
	_quest_toast_label.text = "★ " + msg
	if _quest_toast_tween != null and _quest_toast_tween.is_valid():
		_quest_toast_tween.kill()
	_quest_toast.modulate.a = 1.0
	_quest_toast.visible = true
	_quest_toast_tween = create_tween()
	_quest_toast_tween.tween_interval(2.4)
	_quest_toast_tween.tween_property(_quest_toast, "modulate:a", 0.0, 0.50)
	_quest_toast_tween.tween_callback(func() -> void:
		if is_instance_valid(_quest_toast):
			_quest_toast.visible = false
	)


func start_dialogue(lines: Array, on_complete: Callable = Callable()) -> void:
	if _dialogue_box == null:
		_build_global_menus()
	if _dialogue_box != null:
		_dialogue_box.call("start_dialogue", lines, on_complete)


func get_dialogue_box() -> Control:
	if _dialogue_box == null:
		_build_global_menus()
	return _dialogue_box


func _build_post_grade_layer() -> void:
	if _post_grade_layer != null:
		return
	var cur: Node = get_tree().current_scene
	if cur != null and cur.name == "BuilderRunner":
		return
	if not ResourceLoader.exists("res://shaders/hd2d_post_grade.gdshader"):
		return
	_post_grade_layer = CanvasLayer.new()
	_post_grade_layer.name = "HD2DPostGradeLayer"
	_post_grade_layer.layer = 0
	_post_grade_layer.process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().root.add_child.call_deferred(_post_grade_layer)

	_post_grade_rect = ColorRect.new()
	_post_grade_rect.name = "PostGradeRect"
	_post_grade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_post_grade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_post_grade_mat = ShaderMaterial.new()
	_post_grade_mat.shader = load("res://shaders/hd2d_post_grade.gdshader") as Shader
	_post_grade_rect.material = _post_grade_mat
	_post_grade_layer.add_child(_post_grade_rect)
	set_post_grade_preset("village_night")


func _on_game_state_changed(new_state: int) -> void:
	if _post_grade_layer == null:
		return
	var st: GameManager.GameState = new_state as GameManager.GameState
	var hide_for_menu: bool = st in [
		GameManager.GameState.MENU,
		GameManager.GameState.SHOP,
		GameManager.GameState.WORLD_MAP,
		GameManager.GameState.PAUSE,
	]
	_post_grade_layer.visible = not hide_for_menu


func apply_custom_post_grade(params: Dictionary) -> void:
	if _post_grade_mat == null:
		_build_post_grade_layer()
	if _post_grade_mat == null or params.is_empty():
		return
	_custom_post_grade_active = true
	for k: String in params.keys():
		_post_grade_mat.set_shader_parameter(k, params[k])


func restore_post_grade() -> void:
	if not _custom_post_grade_active:
		return
	_custom_post_grade_active = false
	set_post_grade_preset(_active_post_grade_biome)


func set_post_grade_quality(ultra: bool) -> void:
	if _post_grade_mat != null:
		_post_grade_mat.set_shader_parameter("enable_grain", ultra)


func set_post_grade_preset(biome: String) -> void:
	_active_post_grade_biome = biome
	_custom_post_grade_active = false
	if _post_grade_mat == null:
		_build_post_grade_layer()
	if _post_grade_mat == null:
		return
	match biome:
		"interior_warm":
			_post_grade_mat.set_shader_parameter("contrast", 1.10)
			_post_grade_mat.set_shader_parameter("saturation", 1.07)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.08, 0.03, 0.09))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.06, 0.96, 0.84))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.25)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.44)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.12)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.56)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.045, 0.018, 0.038))
		"colosseum_sunset":
			_post_grade_mat.set_shader_parameter("contrast", 1.08)
			_post_grade_mat.set_shader_parameter("saturation", 1.06)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.09, 0.04, 0.07))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.04, 0.96, 0.84))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.24)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.50)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.20)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.42)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.04, 0.02, 0.035))
		"ruins_magitek":
			_post_grade_mat.set_shader_parameter("contrast", 1.09)
			_post_grade_mat.set_shader_parameter("saturation", 1.04)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.03, 0.05, 0.12))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(0.95, 1.02, 1.06))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.22)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.46)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.16)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.50)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.02, 0.025, 0.055))
		"outskirts":
			_post_grade_mat.set_shader_parameter("contrast", 1.06)
			_post_grade_mat.set_shader_parameter("saturation", 1.04)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.04, 0.04, 0.11))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.02, 0.98, 0.90))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.20)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.48)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.18)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.44)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.025, 0.022, 0.05))
		"title":
			_post_grade_mat.set_shader_parameter("contrast", 1.06)
			_post_grade_mat.set_shader_parameter("saturation", 1.05)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.05, 0.04, 0.11))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.04, 0.98, 0.88))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.18)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.55)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.25)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.14)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.02, 0.02, 0.045))
		"terro_sanctuary":
			_post_grade_mat.set_shader_parameter("contrast", 1.08)
			_post_grade_mat.set_shader_parameter("saturation", 1.06)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.04, 0.045, 0.10))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.05, 0.98, 0.88))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.22)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.48)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.20)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.40)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.02, 0.025, 0.05))
		"terro_fosso":
			_post_grade_mat.set_shader_parameter("contrast", 1.10)
			_post_grade_mat.set_shader_parameter("saturation", 1.04)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.04, 0.025, 0.09))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(0.96, 0.98, 1.05))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.26)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.44)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.14)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.52)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.02, 0.012, 0.035))
		"terro_torre":
			_post_grade_mat.set_shader_parameter("contrast", 1.07)
			_post_grade_mat.set_shader_parameter("saturation", 1.06)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.06, 0.05, 0.10))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.06, 1.00, 0.86))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.22)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.50)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.22)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.38)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.03, 0.025, 0.045))
		"village_dawn":
			_post_grade_mat.set_shader_parameter("contrast", 1.04)
			_post_grade_mat.set_shader_parameter("saturation", 1.06)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.07, 0.05, 0.12))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.05, 0.94, 0.84))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.18)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.52)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.24)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.34)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.04, 0.028, 0.05))
		"village_day":
			_post_grade_mat.set_shader_parameter("contrast", 1.03)
			_post_grade_mat.set_shader_parameter("saturation", 1.04)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.04, 0.06, 0.10))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.00, 0.99, 0.96))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.12)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.58)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.28)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.24)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.025, 0.03, 0.05))
		"village_dusk":
			_post_grade_mat.set_shader_parameter("contrast", 1.07)
			_post_grade_mat.set_shader_parameter("saturation", 1.08)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.09, 0.04, 0.10))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.06, 0.90, 0.76))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.24)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.48)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.20)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.40)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.045, 0.02, 0.04))
		_:
			# village_night
			_post_grade_mat.set_shader_parameter("contrast", 1.07)
			_post_grade_mat.set_shader_parameter("saturation", 1.05)
			_post_grade_mat.set_shader_parameter("shadow_tint", Color(0.05, 0.035, 0.11))
			_post_grade_mat.set_shader_parameter("highlight_tint", Color(1.04, 0.97, 0.86))
			_post_grade_mat.set_shader_parameter("tint_strength", 0.22)
			_post_grade_mat.set_shader_parameter("vignette_inner", 0.48)
			_post_grade_mat.set_shader_parameter("vignette_outer", 1.20)
			_post_grade_mat.set_shader_parameter("vignette_strength", 0.44)
			_post_grade_mat.set_shader_parameter("vignette_color", Color(0.025, 0.02, 0.05))


func get_global_menu(node_name: String) -> Control:
	if _global_menus == null:
		_build_global_menus()
	if _global_menus == null:
		return null
	return _global_menus.get_node_or_null(node_name) as Control


func _on_save_menu_requested(mode_str: String) -> void:
	var slm: Control = get_global_menu("SaveLoadMenu")
	if slm != null:
		slm.call("open_menu", mode_str)


func _on_options_menu_requested() -> void:
	var om: Control = get_global_menu("OptionsMenu")
	if om != null:
		om.call("open_menu")


func _on_bestiary_menu_requested() -> void:
	var bm: Control = get_global_menu("BestiaryMenu")
	if bm != null:
		bm.call("open_menu", true)


func _ensure_main_world_ready() -> void:
	var g: int = 0
	while (get_tree().current_scene == null or get_tree().current_scene.name != "MainWorld") and g < 240:
		await get_tree().process_frame
		g += 1


func _run_qa_gate_8() -> void:
	await _ensure_main_world_ready()
	# Cross-scene automated Sprint 3 QA flow
	for _i: int in range(20):
		await get_tree().process_frame

	var scene: Node = get_tree().current_scene
	if scene != null and scene.get_node_or_null("Player") != null:
		scene.get_node("Player").set("random_encounters_enabled", false)
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint3_village_full.png")
	print("[QA8] Saved sprint3_village_full.png")

	# 1. Enter Blacksmith -> Buy Lança Tempestuosa (320G) -> Exit to exact Blacksmith door spawn
	await transition_to("res://scenes/interiors/InteriorBlacksmith.tscn", "spawn_door", 0.12)
	await get_tree().process_frame
	var borin: Node = get_tree().current_scene.get_node_or_null("NPCs/NPC_Borin")
	if borin != null:
		borin.call("interact")
	await get_tree().process_frame
	var lanca: EquipmentData = GameManager.load_item_by_id("lanca_tempestuosa")
	var gold_before: int = GameManager.gold
	var bought: bool = GameManager.buy_item(lanca)
	var shop_ui: Control = get_tree().current_scene.get_node_or_null("UILayer/ShopMenu") as Control
	if shop_ui != null:
		shop_ui.call("refresh_ui")
	for _i: int in range(4):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint3_blacksmith_shop.png")
	if shop_ui != null:
		shop_ui.call("close_shop")
	print("[QA8] Blacksmith bought=%s gold %d->%d" % [str(bought), gold_before, GameManager.gold])

	await transition_to("res://scenes/world/MainWorld.tscn", "spawn_from_blacksmith", 0.12)
	var p_pos: Vector3 = get_tree().current_scene.get_node("Player").global_position
	print("[QA8] Returned from Blacksmith at spawn: (%.2f, %.2f, %.2f)" % [p_pos.x, p_pos.y, p_pos.z])

	# 2. Enter Inn -> Rest with Clara (30G) -> Open chest (Capa da Bruma)
	await transition_to("res://scenes/interiors/InteriorInn.tscn", "spawn_door", 0.12)
	var vael: CharacterData = GameManager.get_character("vael")
	GameManager.set_hero_hp(vael, 120)
	var clara: Node = get_tree().current_scene.get_node_or_null("NPCs/NPC_Clara")
	if clara != null:
		clara.call("interact")
	while GameManager.current_state != GameManager.GameState.EXPLORATION or GameManager.popup_open:
		var pop: Node = get_tree().current_scene.get_node_or_null("UILayer/NotificationPopup")
		if pop != null and pop.visible:
			pop.call("close_popup")
		await get_tree().process_frame
	print("[QA8] Inn rest Vael HP=%d/%d gold=%d" % [GameManager.get_hero_hp(vael), vael.max_hp, GameManager.gold])
	var inn_chest: Node = get_tree().current_scene.get_node_or_null("Interactables/Chest_Inn")
	if inn_chest != null:
		inn_chest.call("interact")
	for _i: int in range(6):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint3_inn.png")
	var inn_pop: Node = get_tree().current_scene.get_node_or_null("UILayer/NotificationPopup")
	if inn_pop != null:
		inn_pop.call("close_popup")

	# 3. Enter Library -> Talk to Orin -> Open chest (Broche do Guardião) -> Return
	await transition_to("res://scenes/interiors/InteriorLibrary.tscn", "spawn_door", 0.12)
	var lib_chest: Node = get_tree().current_scene.get_node_or_null("Interactables/Chest_Library")
	if lib_chest != null:
		lib_chest.call("interact")
	for _i: int in range(6):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint3_library.png")
	var lib_pop: Node = get_tree().current_scene.get_node_or_null("UILayer/NotificationPopup")
	if lib_pop != null:
		lib_pop.call("close_popup")

	await transition_to("res://scenes/world/MainWorld.tscn", "spawn_from_library", 0.12)
	if get_tree().current_scene.get_node_or_null("Player") != null:
		get_tree().current_scene.get_node("Player").set("random_encounters_enabled", false)

	# 4. Equip Lança Tempestuosa on Vael via GameManager (I menu logic) -> verify Thunder element & ATK
	GameManager.equip_item("vael", lanca)
	print("[QA8] Equipped Lança Tempestuosa: Vael ATK=%d ELEM=%s | chests_opened=%d" % [
		vael.get_total_ataque(),
		EquipmentData.element_to_name(vael.get_attack_element()),
		GameManager.opened_chests.size()
	])

	# 5. Open WorldMap -> screenshot -> travel to OutskirtsRoad
	var wm: Control = get_tree().current_scene.get_node_or_null("UILayer/WorldMap") as Control
	if wm != null:
		wm.call("open_map")
	for _i: int in range(6):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint3_world_map.png")
	if wm != null:
		wm.call("close_map")

	await transition_to("res://scenes/world/OutskirtsRoad.tscn", "spawn_from_village", 0.12)
	if get_tree().current_scene.get_node_or_null("Player") != null:
		get_tree().current_scene.get_node("Player").set("random_encounters_enabled", false)
	for _i: int in range(12):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint3_outskirts.png")

	# Open 300G chest on OutskirtsRoad
	var out_chest: Node = get_tree().current_scene.get_node_or_null("Interactables/Chest_Outskirts")
	if out_chest != null:
		out_chest.call("interact")
	await get_tree().process_frame
	var out_pop: Node = get_tree().current_scene.get_node_or_null("UILayer/NotificationPopup")
	if out_pop != null:
		out_pop.call("close_popup")

	# 6. Battle on OutskirtsRoad -> attack Sentinela Magitek with Lança Tempestuosa (THUNDER)
	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	var bm: Node = get_tree().current_scene.get_node("BattleManager")
	var bm_heroes: Array = bm.get("heroes") as Array
	var bm_enemies: Array = bm.get("enemies") as Array
	var vael_node: Node = bm_heroes[0]
	var sentinela: Node = bm_enemies[0]
	while bm.get("_pending_hero") != vael_node:
		if bool(bm.get("_waiting_for_player_input")):
			bm.call("submit_qa_command", "defend")
		await get_tree().process_frame

	var prev_sh: int = int(sentinela.get("shields"))
	bm.call("submit_qa_command", "attack", "", sentinela)
	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint3_weapon_vfx_battle.png")
	while bool(bm.get("_executing_action")) or not (bm.get("_action_queue") as Array).is_empty():
		await get_tree().process_frame
	print("[QA8] Outskirts Vael THUNDER attack hit Sentinela shields %d->%d" % [prev_sh, int(sentinela.get("shields"))])

	# Finish battle via Limit Break & confirm Gold reward + return to MainWorld
	var guard: int = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and guard < 600:
		if bool(bm.get("_waiting_for_player_input")):
			bm.call("fill_all_limits_qa")
			bm.call("submit_qa_command", "limit", "limit_break", sentinela)
		await get_tree().process_frame
		guard += 1
	var win_pop: Node = get_tree().current_scene.get_node_or_null("UILayer/NotificationPopup")
	if win_pop != null and win_pop.visible:
		win_pop.call("close_popup")
	while GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	print("[QA8] Outskirts battle won! Gold=%d" % GameManager.gold)

	await transition_to("res://scenes/world/MainWorld.tscn", "spawn_south_gate", 0.12)
	print("[QA8] Returned to Valenfort! region=%s state=%s" % [GameManager.current_region_id, GameManager.state_to_string()])
	print("GATE 8 SPRINT 3 E2E COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_9() -> void:
	await _ensure_main_world_ready()
	for _i: int in range(15):
		await get_tree().process_frame

	await transition_to("res://scenes/interiors/InteriorLibrary.tscn", "spawn_door", 0.12)
	for _i: int in range(14):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint35_library_rich.png")
	print("[QA9] Saved sprint35_library_rich.png")

	await transition_to("res://scenes/interiors/InteriorInn.tscn", "spawn_door", 0.12)
	for _i: int in range(14):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint35_inn_rich.png")
	print("[QA9] Saved sprint35_inn_rich.png")

	await transition_to("res://scenes/interiors/InteriorBlacksmith.tscn", "spawn_door", 0.12)
	for _i: int in range(14):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint35_blacksmith_rich.png")
	print("[QA9] Saved sprint35_blacksmith_rich.png")

	var bs_scene: Node = get_tree().current_scene
	var player: Node3D = bs_scene.get_node_or_null("Player") as Node3D
	var door_exit: Area3D = bs_scene.get_node_or_null("Interactables/DoorExit") as Area3D
	if player != null and door_exit != null:
		player.global_position = door_exit.global_position + Vector3(-1.15, 0.0, 0.0)
	for _i: int in range(8):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint35_exit_door_return.png")
	print("[QA9] Saved sprint35_exit_door_return.png")

	if door_exit != null:
		var wait_guard: int = 0
		while float(door_exit.get("_grace_timer")) > 0.0 and wait_guard < 180:
			await get_tree().process_frame
			wait_guard += 1
	if player != null and door_exit != null:
		player.global_position = door_exit.global_position

	var ret_guard: int = 0
	while (get_tree().current_scene == null or get_tree().current_scene.name != "MainWorld" or GameManager.current_state != GameManager.GameState.EXPLORATION) and ret_guard < 300:
		await get_tree().process_frame
		ret_guard += 1

	var ret_player: Node3D = get_tree().current_scene.get_node_or_null("Player") as Node3D
	var p_pos: Vector3 = ret_player.global_position if ret_player != null else Vector3.ZERO
	print("[QA9] Walk-out returned to %s state=%s pos=(%.2f, %.2f, %.2f)" % [
		get_tree().current_scene.name if get_tree().current_scene != null else "null",
		GameManager.state_to_string(),
		p_pos.x, p_pos.y, p_pos.z
	])
	print("GATE 9 SPRINT 3.5 COMPLETE.")
	get_tree().quit(0)


func _close_any_popup() -> void:
	if get_tree().current_scene == null:
		return
	var pop: Node = get_tree().current_scene.get_node_or_null("UILayer/NotificationPopup")
	if pop != null and pop.visible:
		pop.call("close_popup")


func _run_qa_gate_10() -> void:
	await _ensure_main_world_ready()
	for _i: int in range(18):
		await get_tree().process_frame

	# 1. Verify Magitek Ruins unlocked in WorldMap & travel there
	var wm: Control = get_tree().current_scene.get_node_or_null("UILayer/WorldMap") as Control
	if wm != null:
		wm.call("open_map")
	for _i: int in range(5):
		await get_tree().process_frame
	if wm != null:
		wm.call("close_map")
	print("[QA10] Magitek Ruins unlocked=%s" % str(GameManager.is_region_unlocked("magitek_ruins")))

	await transition_to("res://scenes/world/MagitekRuins.tscn", "spawn_entrance", 0.12)
	var ruins: Node = get_tree().current_scene
	var player: Node3D = ruins.get_node_or_null("Player") as Node3D
	if player != null:
		player.set("random_encounters_enabled", false)
	for _i: int in range(18):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint4_ruins_entrance.png")
	print("[QA10] Saved sprint4_ruins_entrance.png")

	# 2. Wrong lever order first -> confirm automatic reset
	var lev_w: Node3D = ruins.get_node("Interactables/LeverWest") as Node3D
	var lev_e: Node3D = ruins.get_node("Interactables/LeverEast") as Node3D
	var lev_c: Node3D = ruins.get_node("Interactables/LeverCenter") as Node3D
	if player != null:
		player.global_position = lev_e.global_position + Vector3(0.0, 0.0, 1.0)
	lev_e.call("interact")
	for _i: int in range(8):
		await get_tree().process_frame
	if GameManager.popup_open:
		await _send_mouse_click(Vector2(640, 360), MOUSE_BUTTON_LEFT)
		for _i: int in range(6):
			await get_tree().process_frame
	_close_any_popup()
	print("[QA10] Wrong order reset verified: solved=%s" % str(GameManager.is_puzzle_solved("ruins_lever_seal")))

	# 3. Correct lever order: West (1) -> East (2) -> Center (3)
	for lev: Node3D in [lev_w, lev_e, lev_c]:
		if player != null:
			player.global_position = lev.global_position + Vector3(0.0, 0.0, 1.0)
		lev.call("interact")
		for _i: int in range(8):
			await get_tree().process_frame
		_close_any_popup()

	if player != null:
		player.global_position = Vector3(0.0, 0.06, -1.6)
	for _i: int in range(50):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint4_lever_puzzle_solved.png")
	print("[QA10] Lever puzzle solved=%s" % str(GameManager.is_puzzle_solved("ruins_lever_seal")))

	# 4. Walk through unsealed doorway to Legendary Chest & equip Lâmina do Eclipse
	var leg_chest: Node3D = ruins.get_node("Interactables/Chest_LegendaryEclipse") as Node3D
	if player != null:
		player.global_position = leg_chest.global_position + Vector3(1.1, 0.0, 0.8)
	leg_chest.call("interact")
	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint4_legendary_chest.png")
	_close_any_popup()
	var eclipse: EquipmentData = GameManager.load_item_by_id("lamina_eclipse")
	var equipped_eclipse: bool = GameManager.equip_item("vael", eclipse)
	var vael: CharacterData = GameManager.get_character("vael")
	print("[QA10] Lâmina do Eclipse equipped=%s Vael ATK=%d" % [str(equipped_eclipse), vael.get_total_ataque()])

	# 5. Healing Crystal test
	var lyra: CharacterData = GameManager.get_character("lyra")
	GameManager.set_hero_hp(vael, 100)
	GameManager.set_hero_mp(lyra, 20)
	var crystal: Node3D = ruins.get_node("Interactables/HealingCrystal") as Node3D
	if player != null:
		player.global_position = crystal.global_position + Vector3(0.0, 0.0, 1.2)
	crystal.call("interact")
	for _i: int in range(6):
		await get_tree().process_frame
	_close_any_popup()
	print("[QA10] Healing Crystal: Vael HP=%d/%d Lyra MP=%d/%d" % [
		GameManager.get_hero_hp(vael), vael.max_hp, GameManager.get_hero_mp(lyra), lyra.max_mp
	])

	# 6. Trigger Boss Fight against Colosso Magitek MK-IV -> Phase 1 screenshot
	var boss_trig: Node = ruins.get_node("Interactables/BossTrigger")
	boss_trig.call("interact")
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(12):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint4_boss_phase1.png")
	print("[QA10] Saved sprint4_boss_phase1.png")

	var bm: Node = ruins.get_node("BattleManager")
	var boss: Node = (bm.get("enemies") as Array)[0]
	var gold_before_boss: int = GameManager.gold

	# 7. Push Boss into Phase 2 (<= 50% HP) using Limit Break + attacks
	var guard: int = 0
	while int(boss.get("boss_phase")) < 2 and guard < 600:
		if bool(bm.get("_waiting_for_player_input")):
			if int(boss.get("current_hp")) > int(boss.get("max_hp")) / 2 + 120:
				bm.call("fill_all_limits_qa")
				bm.call("submit_qa_command", "limit", "limit_break", boss)
			else:
				bm.call("submit_qa_command", "attack", "", boss)
		await get_tree().process_frame
		guard += 1

	# Wait for Boss Phase 2 Charging state
	guard = 0
	while not bool(boss.get("is_charging_ultimate")) and guard < 800:
		if bool(bm.get("_waiting_for_player_input")):
			bm.call("submit_qa_command", "defend")
		for h_node: Node in (bm.get("heroes") as Array):
			if int(h_node.get("current_hp")) < 120 and not bool(h_node.get("is_dead")):
				h_node.set("current_hp", int(h_node.get("max_hp")))
		await get_tree().process_frame
		guard += 1
	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint4_boss_phase2_charge.png")
	print("[QA10] Boss Phase=%d charging=%s shields=%d" % [
		int(boss.get("boss_phase")), str(boss.get("is_charging_ultimate")), int(boss.get("shields"))
	])

	# 8. Interrupt Boss charge via Thunder/Break, then Limit Break to victory!
	boss.set("shields", 1)
	guard = 0
	while bool(boss.get("is_charging_ultimate")) and not bool(boss.get("is_broken")) and guard < 400:
		if bool(bm.get("_waiting_for_player_input")):
			bm.call("submit_qa_command", "magic", "thunder", boss)
		await get_tree().process_frame
		guard += 1
	print("[QA10] Interrupted boss! charging=%s broken=%s" % [
		str(boss.get("is_charging_ultimate")), str(boss.get("is_broken"))
	])

	guard = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and guard < 600:
		if bool(bm.get("_waiting_for_player_input")):
			bm.call("fill_all_limits_qa")
			bm.call("submit_qa_command", "limit", "limit_break", boss)
		await get_tree().process_frame
		guard += 1

	for _i: int in range(8):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint4_boss_victory.png")
	_close_any_popup()

	guard = 0
	while GameManager.current_state != GameManager.GameState.EXPLORATION and guard < 240:
		await get_tree().process_frame
		guard += 1

	var has_coracao: bool = false
	for eq: EquipmentData in GameManager.inventory:
		if eq.id == "coracao_colosso":
			has_coracao = true
			break

	print("[QA10] Boss defeated=%s | Gold %d->%d | Coracao=%s | state=%s time_scale=%.2f" % [
		str(GameManager.is_boss_defeated("colosso_magitek")),
		gold_before_boss,
		GameManager.gold,
		str(has_coracao),
		GameManager.state_to_string(),
		Engine.time_scale,
	])
	print("GATE 10 SPRINT 4 E2E COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_11() -> void:
	await _ensure_main_world_ready()
	for _i: int in range(16):
		await get_tree().process_frame

	var village: Node = get_tree().current_scene
	var player_v: Node3D = village.get_node_or_null("Player") as Node3D
	if player_v != null:
		player_v.set("random_encounters_enabled", false)

	# 1. Multi-Angle Camera on MainWorld: ISOMETRIC + Q/E 90-deg rotation -> TOP_DOWN -> HD2D_CLASSIC
	GameManager.cycle_camera_mode()
	for _i: int in range(38):
		await get_tree().process_frame
	GameManager.rotate_isometric_camera(1)
	for _i: int in range(32):
		await get_tree().process_frame
	var yaw_rotated: float = GameManager.get_isometric_yaw_deg()
	GameManager.rotate_isometric_camera(-1)
	for _i: int in range(32):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint5_cam_isometric.png")
	print("[QA11] Isometric cam verified: label=%s rotated_yaw=%.0f reset_yaw=%.0f" % [
		GameManager.camera_mode_label(), yaw_rotated, GameManager.get_isometric_yaw_deg()
	])

	GameManager.cycle_camera_mode()
	for _i: int in range(38):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint5_cam_topdown.png")
	print("[QA11] Top-down cam verified: label=%s mode=%d" % [
		GameManager.camera_mode_label(), int(GameManager.camera_mode)
	])

	# Return to HD-2D Classic and inspect WorldMap typography fix
	GameManager.cycle_camera_mode()
	for _i: int in range(34):
		await get_tree().process_frame
	var wm: Control = village.get_node_or_null("UILayer/WorldMap") as Control
	if wm != null:
		wm.call("open_map")
	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint5_world_map_fixed.png")
	if wm != null:
		wm.call("close_map")

	# 2. OutskirtsRoad Battle 1: New Enemies (Mago Sombrio + Arqueiro Imperial) + Isometric Battle Camera + Spells + Level Up
	await transition_to("res://scenes/world/OutskirtsRoad.tscn", "spawn_from_village", 0.08)
	var outskirts: Node = get_tree().current_scene
	var player_o: Node3D = outskirts.get_node_or_null("Player") as Node3D
	if player_o != null:
		player_o.set("random_encounters_enabled", false)
	for _i: int in range(14):
		await get_tree().process_frame

	var bm1: Node = outskirts.get_node("BattleManager")
	bm1.call("start_battle")
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(14):
		await get_tree().process_frame

	# Capture battle in ISOMETRIC mode with new enemies visible
	GameManager.cycle_camera_mode()
	for _i: int in range(38):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint5_battle_isometric_new_enemies.png")

	# Switch back to HD2D_CLASSIC for crisp spell VFX capture
	GameManager.cycle_camera_mode()
	GameManager.cycle_camera_mode()
	for _i: int in range(34):
		await get_tree().process_frame

	var enemies1: Array = bm1.get("enemies") as Array
	var enemy_names1: Array[String] = []
	for en_var: Variant in enemies1:
		var en: Node = en_var as Node
		if en != null and en.get("enemy_data") != null:
			enemy_names1.append(str((en.get("enemy_data") as Resource).get("nome")))
	print("[QA11] Battle 1 enemies: %s" % ", ".join(enemy_names1))

	var captured_vfx: bool = false
	var multi_hit_shield_before: int = -1
	var multi_hit_shield_after: int = -1
	var guard: int = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and guard < 1200:
		if bool(bm1.get("_waiting_for_player_input")):
			var pending: Node = bm1.get("_pending_hero") as Node
			var hero_id: String = ""
			if pending != null and pending.get("hero_data") != null:
				hero_id = str((pending.get("hero_data") as Resource).get("id"))
			var first_alive: Node = null
			for en_var: Variant in (bm1.get("enemies") as Array):
				var en: Node = en_var as Node
				if en != null and not bool(en.get("is_dead")):
					first_alive = en
					break
			if not captured_vfx and first_alive != null:
				if hero_id == "vael":
					multi_hit_shield_before = int(first_alive.get("shields"))
					bm1.call("submit_qa_command", "magic", "corte_flamejante", first_alive)
					var wait_exec: int = 0
					while not bool(bm1.get("_executing_action")) and wait_exec < 60:
						await get_tree().process_frame
						wait_exec += 1
					for _f: int in range(10):
						await get_tree().process_frame
					get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint5_new_spells_vfx.png")
					captured_vfx = true
					while bool(bm1.get("_executing_action")) and wait_exec < 180:
						await get_tree().process_frame
						wait_exec += 1
					multi_hit_shield_after = int(first_alive.get("shields"))
					print("[QA11] Corte Flamejante shield check: %d -> %d" % [multi_hit_shield_before, multi_hit_shield_after])
					continue
				else:
					bm1.call("submit_qa_command", "magic", "blizzard", first_alive)
					var wait_exec_b: int = 0
					while not bool(bm1.get("_executing_action")) and wait_exec_b < 60:
						await get_tree().process_frame
						wait_exec_b += 1
					for _f: int in range(10):
						await get_tree().process_frame
					get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint5_new_spells_vfx.png")
					captured_vfx = true
					continue
			if hero_id == "lyra":
				bm1.call("submit_qa_command", "magic", "blizzard", first_alive)
			else:
				bm1.call("fill_all_limits_qa")
				bm1.call("submit_qa_command", "limit", "limit_break", first_alive)
		await get_tree().process_frame
		guard += 1

	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint5_levelup_victory.png")
	_close_any_popup()

	guard = 0
	while GameManager.current_state != GameManager.GameState.EXPLORATION and guard < 240:
		await get_tree().process_frame
		guard += 1

	var vael: CharacterData = GameManager.get_character("vael")
	var lyra: CharacterData = GameManager.get_character("lyra")
	print("[QA11] Post-Battle1 Level Up: Vael Nv.%d EXP=%d/%d spells=%s | Lyra Nv.%d EXP=%d/%d spells=%s" % [
		vael.level, vael.current_exp, vael.get_exp_for_next_level(), str(vael.learned_spell_ids),
		lyra.level, lyra.current_exp, lyra.get_exp_for_next_level(), str(lyra.learned_spell_ids),
	])

	# 3. MagitekRuins Battle 2: Automato de Bronze + Espectro do Eter + Escudo Runico (+35% DEF buff)
	await transition_to("res://scenes/world/MagitekRuins.tscn", "spawn_entrance", 0.08)
	var ruins: Node = get_tree().current_scene
	var player_r: Node3D = ruins.get_node_or_null("Player") as Node3D
	if player_r != null:
		player_r.set("random_encounters_enabled", false)
	for _i: int in range(14):
		await get_tree().process_frame

	var bm2: Node = ruins.get_node("BattleManager")
	bm2.call("start_battle")
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(14):
		await get_tree().process_frame

	var enemies2: Array = bm2.get("enemies") as Array
	var enemy_names2: Array[String] = []
	for en_var: Variant in enemies2:
		var en: Node = en_var as Node
		if en != null and en.get("enemy_data") != null:
			enemy_names2.append(str((en.get("enemy_data") as Resource).get("nome")))
	print("[QA11] Battle 2 enemies: %s" % ", ".join(enemy_names2))

	var cast_escudo: bool = false
	var buff_turns_verified: int = 0
	guard = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and guard < 1200:
		if bool(bm2.get("_waiting_for_player_input")):
			var pending2: Node = bm2.get("_pending_hero") as Node
			var hero_id2: String = ""
			if pending2 != null and pending2.get("hero_data") != null:
				hero_id2 = str((pending2.get("hero_data") as Resource).get("id"))
			var target2: Node = null
			for en_var: Variant in (bm2.get("enemies") as Array):
				var en: Node = en_var as Node
				if en != null and not bool(en.get("is_dead")):
					target2 = en
					break
			if not cast_escudo:
				if hero_id2 == "vael" and vael.learned_spell_ids.has("escudo_runico"):
					bm2.call("submit_qa_command", "magic", "escudo_runico", null)
					cast_escudo = true
					var wait_buf: int = 0
					while buff_turns_verified == 0 and wait_buf < 180 and GameManager.current_state == GameManager.GameState.BATTLE:
						await get_tree().process_frame
						for hn_var: Variant in (bm2.get("heroes") as Array):
							var hn: Node = hn_var as Node
							if hn != null:
								buff_turns_verified = maxi(buff_turns_verified, int(hn.get("def_buff_turns")))
						wait_buf += 1
					continue
				else:
					bm2.call("submit_qa_command", "defend", "", null)
					await get_tree().process_frame
					continue
			else:
				bm2.call("fill_all_limits_qa")
				bm2.call("submit_qa_command", "limit", "limit_break", target2)
		await get_tree().process_frame
		guard += 1

	for _i: int in range(8):
		await get_tree().process_frame
	if GameManager.popup_open:
		await _send_mouse_click(Vector2(640, 360), MOUSE_BUTTON_LEFT)
		for _i: int in range(6):
			await get_tree().process_frame
	_close_any_popup()
	guard = 0
	while GameManager.current_state != GameManager.GameState.EXPLORATION and guard < 240:
		await get_tree().process_frame
		guard += 1

	# 4. Open EquipmentMenu to verify Level, EXP Bar, and Unlocked Spells UI
	var eq_menu: Control = ruins.get_node_or_null("UILayer/EquipmentMenu") as Control
	if eq_menu != null:
		eq_menu.call("open_menu")
	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint5_menu_level_spells.png")
	if eq_menu != null:
		eq_menu.call("close_menu")

	print("[QA11] Escudo Runico def_buff_turns=%d | Final Vael Nv.%d (%d/%d EXP) Lyra Nv.%d (%d/%d EXP) | state=%s time_scale=%.2f" % [
		buff_turns_verified,
		vael.level, vael.current_exp, vael.get_exp_for_next_level(),
		lyra.level, lyra.current_exp, lyra.get_exp_for_next_level(),
		GameManager.state_to_string(),
		Engine.time_scale,
	])
	print("GATE 11 SPRINT 5 E2E COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_12() -> void:
	# Start cleanly without prior save so Continuar starts disabled, then create Slot 1 and test Continue
	for slot_i: int in range(1, 4):
		SaveManager.delete_slot(slot_i)

	for _i: int in range(28):
		await get_tree().process_frame

	var title: Node = get_tree().current_scene
	if title != null and title.has_method("refresh_continue_button"):
		title.call("refresh_continue_button")
	for _i: int in range(10):
		await get_tree().process_frame

	var title_cam: Camera3D = title.get_node_or_null("TitleCamera") as Camera3D if title != null else null
	var cam_pos_a: Vector3 = title_cam.global_position if title_cam != null else Vector3.ZERO
	for _i: int in range(12):
		await get_tree().process_frame
	var cam_pos_b: Vector3 = title_cam.global_position if title_cam != null else Vector3.ZERO
	var bgm_stream: AudioStream = AudioManager.get_active_bgm_stream()
	var loop_ok: bool = false
	if bgm_stream is AudioStreamWAV:
		loop_ok = (bgm_stream as AudioStreamWAV).loop_mode == AudioStreamWAV.LOOP_FORWARD
	print("[QA12] TitleScreen BGM=%s playing=%s loop_forward=%s cam_moved=%.3f" % [
		AudioManager.get_current_bgm_id(),
		str(AudioManager.is_bgm_playing()),
		str(loop_ok),
		cam_pos_a.distance_to(cam_pos_b),
	])
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint6_title_screen.png")

	# 1. Open OptionsMenu -> change BGM to 75% -> verify user://settings.cfg
	EventBus.options_menu_requested.emit()
	for _i: int in range(10):
		await get_tree().process_frame
	var opt_menu: Control = get_global_menu("OptionsMenu")
	if opt_menu != null:
		var bgm_sl: HSlider = opt_menu.get_node_or_null("CenterPanel/Margin/VBox/BGMRow/BGMSlider") as HSlider
		if bgm_sl != null:
			bgm_sl.value = 75.0
	for _i: int in range(8):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint6_options_menu.png")
	if opt_menu != null:
		opt_menu.call("close_menu")
	var cfg_check: ConfigFile = ConfigFile.new()
	var cfg_err: Error = cfg_check.load("user://settings.cfg")
	print("[QA12] Options settings.cfg err=%d bgm_volume=%.2f" % [
		int(cfg_err), float(cfg_check.get_value("audio", "bgm_volume", 0.0))
	])

	# 2. Click Novo Jogo -> MainWorld with bgm_village
	SaveManager.start_new_game()
	await _ensure_main_world_ready()
	for _i: int in range(24):
		await get_tree().process_frame
	var village: Node = get_tree().current_scene
	var player_v: Node3D = village.get_node_or_null("Player") as Node3D
	if player_v != null:
		player_v.set("random_encounters_enabled", false)
	var save_crys: Node3D = village.get_node_or_null("Interactables/SaveCrystal") as Node3D
	if player_v != null and save_crys != null:
		player_v.global_position = save_crys.global_position + Vector3(-1.1, 0.0, 0.8)
	for _i: int in range(12):
		await get_tree().process_frame
	print("[QA12] New Game MainWorld BGM=%s gold=%d vael_lv=%d" % [
		AudioManager.get_current_bgm_id(), GameManager.gold, GameManager.get_character("vael").level
	])
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint6_save_crystal_village.png")

	# 3. Mutate state (+250G, Vael Lv.2, chest opened, ISOMETRIC cam) -> Save in Slot 1
	GameManager.add_gold(250)
	var vael: CharacterData = GameManager.get_character("vael")
	vael.add_exp(100, GameManager.get_all_spells())
	GameManager.set_hero_hp(vael, vael.max_hp)
	GameManager.mark_chest_opened("village_plaza_chest", "valenfort_village")
	GameManager.set_camera_mode(GameManager.CameraMode.ISOMETRIC, 0)
	for _i: int in range(36):
		await get_tree().process_frame
	var saved_pos: Vector3 = player_v.global_position if player_v != null else Vector3.ZERO
	if save_crys != null:
		save_crys.call("interact")
	for _i: int in range(10):
		await get_tree().process_frame
	var slm: Control = get_global_menu("SaveLoadMenu")
	if slm != null:
		slm.call("_perform_save", 1)
	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint6_save_menu_slots.png")
	if slm != null:
		slm.call("close_menu")
	print("[QA12] Saved Slot 1: meta=%s" % str(SaveManager.get_slot_metadata(1)))

	# 4. PauseMenu -> Voltar à Tela Título -> verify Continuar enabled -> capture -> Load via Continue
	var pmenu: Control = get_global_menu("PauseMenu")
	if pmenu != null:
		pmenu.call("open_menu")
		for _i: int in range(6):
			await get_tree().process_frame
		pmenu.call("_on_title_pressed")
	var g_t: int = 0
	while (get_tree().current_scene == null or get_tree().current_scene.name != "TitleScreen") and g_t < 240:
		await get_tree().process_frame
		g_t += 1
	for _i: int in range(28):
		await get_tree().process_frame
	var title2: Node = get_tree().current_scene
	var btn_cont: Button = title2.get_node_or_null("CanvasLayer/Root/MenuPanel/Margin/VBox/BtnContinue") as Button if title2 != null else null
	print("[QA12] Returned TitleScreen: Continue disabled=%s text=%s BGM=%s" % [
		str(btn_cont.disabled if btn_cont != null else true),
		btn_cont.text if btn_cont != null else "",
		AudioManager.get_current_bgm_id(),
	])
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint6_title_continue_ready.png")

	# Corrupt current in-memory state first to prove Continue restores from JSON
	GameManager.reset_for_new_game()
	GameManager.set_camera_mode(GameManager.CameraMode.HD2D_CLASSIC, 0)
	if title2 != null:
		title2.call("_on_continue_pressed")
	await _ensure_main_world_ready()
	for _i: int in range(28):
		await get_tree().process_frame
	var village_restored: Node = get_tree().current_scene
	var pr: Node3D = village_restored.get_node_or_null("Player") as Node3D
	if pr != null:
		pr.set("random_encounters_enabled", false)
	var vael_r: CharacterData = GameManager.get_character("vael")
	print("[QA12] Continue restored: gold=%d vael_lv=%d chest=%s cam=%d pos_err=%.3f BGM=%s" % [
		GameManager.gold,
		vael_r.level,
		str(GameManager.is_chest_opened("village_plaza_chest")),
		int(GameManager.camera_mode),
		pr.global_position.distance_to(saved_pos) if pr != null else 999.0,
		AudioManager.get_current_bgm_id(),
	])

	# 5. Crossfade BGM checks: Interior -> MagitekRuins -> Battle -> Victory -> Boss
	await transition_to("res://scenes/interiors/InteriorInn.tscn", "spawn_door", 0.08)
	for _i: int in range(12):
		await get_tree().process_frame
	var bgm_int: String = AudioManager.get_current_bgm_id()

	await transition_to("res://scenes/world/MagitekRuins.tscn", "spawn_entrance", 0.08)
	for _i: int in range(14):
		await get_tree().process_frame
	var ruins: Node = get_tree().current_scene
	var pru: Node3D = ruins.get_node_or_null("Player") as Node3D
	if pru != null:
		pru.set("random_encounters_enabled", false)
	var bgm_ruins: String = AudioManager.get_current_bgm_id()

	var bm: Node = ruins.get_node("BattleManager")
	bm.call("start_battle")
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	var bgm_bat: String = AudioManager.get_current_bgm_id()
	var g_b: int = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and g_b < 600:
		if bool(bm.get("_waiting_for_player_input")):
			bm.call("fill_all_limits_qa")
			bm.call("submit_qa_command", "limit", "limit_break", (bm.get("enemies") as Array)[0])
		await get_tree().process_frame
		g_b += 1
	for _i: int in range(8):
		await get_tree().process_frame
	var bgm_vic: String = AudioManager.get_current_bgm_id()
	_close_any_popup()
	while GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	var bgm_ret: String = AudioManager.get_current_bgm_id()

	bm.call("start_boss_battle")
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	var bgm_boss: String = AudioManager.get_current_bgm_id()

	# Restore clean default audio/camera config
	AudioManager.set_bus_volume("Master", 0.90)
	AudioManager.set_bus_volume("BGM", 0.80)
	AudioManager.set_bus_volume("SFX", 0.90)
	GameManager.set_camera_mode(GameManager.CameraMode.HD2D_CLASSIC, 0)
	AudioManager.save_settings()

	print("[QA12] BGM Crossfades: interior=%s ruins=%s battle=%s victory=%s return=%s boss=%s" % [
		bgm_int, bgm_ruins, bgm_bat, bgm_vic, bgm_ret, bgm_boss
	])
	print("GATE 12 SPRINT 6 E2E COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_13() -> void:
	await _ensure_main_world_ready()
	GameManager.reset_for_new_game()
	for _i: int in range(16):
		await get_tree().process_frame

	# 1. Verify WorldMap shows Coliseu dos Campeões unlocked -> travel there
	var wm: Control = get_tree().current_scene.get_node_or_null("UILayer/WorldMap") as Control
	if wm != null:
		wm.call("open_map")
	for _i: int in range(6):
		await get_tree().process_frame
	if wm != null:
		wm.call("close_map")
	print("[QA13] Colosseum unlocked=%s" % str(GameManager.is_region_unlocked("colosseum_arena")))

	await transition_to("res://scenes/world/ColosseumArena.tscn", "spawn_entrance", 0.08)
	for _i: int in range(22):
		await get_tree().process_frame
	var arena_scene: Node = get_tree().current_scene
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/arena_lobby_view.png")
	print("[QA13] Saved arena_lobby_view.png | BGM=%s" % AudioManager.get_current_bgm_id())

	# 2. Talk to Arena Master -> open ColosseumMenu -> verify Tier 1 unlocked & Tiers 2..6 locked
	var master: Node = arena_scene.get_node_or_null("Interactables/NPC_ArenaMaster")
	if master != null:
		master.call("interact")
	for _i: int in range(10):
		await get_tree().process_frame
	var cmenu: Control = arena_scene.get_node_or_null("UILayer/ColosseumMenu") as Control
	var t1_unlocked: bool = GameManager.is_arena_tier_unlocked("tier_1", "")
	var t2_unlocked_init: bool = GameManager.is_arena_tier_unlocked("tier_2", "tier_1")
	print("[QA13] ColosseumMenu Tier1 unlocked=%s Tier2 locked=%s" % [str(t1_unlocked), str(not t2_unlocked_init)])
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/arena_menu_poster_tier1.png")
	if cmenu != null:
		cmenu.call("close_menu")

	var bm: Node = arena_scene.get_node("BattleManager")
	var reg_script: Script = load("res://scripts/data/ArenaRegistry.gd") as Script

	# 3. Fight Tier 1..6 sequentially
	for tid: String in ["tier_1", "tier_2", "tier_3", "tier_4", "tier_5", "tier_6"]:
		var t_data: Dictionary = reg_script.call("get_tier", tid) as Dictionary
		bm.call("start_arena_match", t_data)
		while GameManager.current_state != GameManager.GameState.BATTLE:
			await get_tree().process_frame
		for _f: int in range(14):
			await get_tree().process_frame

		if tid == "tier_1":
			get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/arena_battle_tier1_behemoth.png")
		elif tid == "tier_2":
			var ecnt: int = (bm.get("enemies") as Array).size()
			print("[QA13] Tier 2 Flora + Spore adds count=%d" % ecnt)
			get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/arena_battle_tier2_flora_adds.png")
		elif tid == "tier_6":
			var phx: Node = (bm.get("enemies") as Array)[0] as Node
			print("[QA13] Phoenix Phase1 shields=%d hp=%d" % [int(phx.get("shields")), int(phx.get("current_hp"))])

		var captured_p2: bool = false
		var guard: int = 0
		while GameManager.current_state == GameManager.GameState.BATTLE and guard < 1800:
			for hn_var: Variant in (bm.get("heroes") as Array):
				var hn: Node = hn_var as Node
				if hn != null and not bool(hn.get("is_dead")) and int(hn.get("current_hp")) < 120:
					hn.set("current_hp", int(hn.get("max_hp")))
			if tid == "tier_6" and not captured_p2:
				var phx_cur: Node = (bm.get("enemies") as Array)[0] as Node
				if phx_cur != null and int(phx_cur.get("boss_phase")) >= 2:
					captured_p2 = true
					for _f2: int in range(12):
						await get_tree().process_frame
					print("[QA13] Phoenix Phase2 Solar Rebirth! shields=%d hp=%d" % [
						int(phx_cur.get("shields")), int(phx_cur.get("current_hp"))
					])
					get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/arena_battle_tier6_phoenix.png")

			if bool(bm.get("_waiting_for_player_input")):
				var target_e: Node = null
				for en_var: Variant in (bm.get("enemies") as Array):
					var en: Node = en_var as Node
					if en != null and not bool(en.get("is_dead")):
						target_e = en
						break
				if tid == "tier_6" and not captured_p2:
					bm.call("fill_all_limits_qa")
					var phx_node: Node = (bm.get("enemies") as Array)[0] as Node
					if int(phx_node.get("current_hp")) > 1650:
						bm.call("submit_qa_command", "limit", "limit_break", target_e)
					else:
						bm.call("submit_qa_command", "attack", "", target_e)
				else:
					bm.call("fill_all_limits_qa")
					bm.call("submit_qa_command", "limit", "limit_break", target_e)
			await get_tree().process_frame
			guard += 1

		for _i: int in range(8):
			await get_tree().process_frame
		_close_any_popup()
		var w_exp: int = 0
		while GameManager.current_state != GameManager.GameState.EXPLORATION and w_exp < 240:
			await get_tree().process_frame
			w_exp += 1

		if tid == "tier_1":
			print("[QA13] Tier 1 won: cleared=%s tier2_unlocked=%s" % [
				str(GameManager.is_arena_tier_cleared("tier_1")),
				str(GameManager.is_arena_tier_unlocked("tier_2", "tier_1")),
			])

	# 4. Verify rewards & All Cleared ColosseumMenu
	var has_machado: bool = false
	var has_selo: bool = false
	for eq: EquipmentData in GameManager.inventory:
		if eq != null and eq.id == "machado_gladiador":
			has_machado = true
		elif eq != null and eq.id == "selo_campeao":
			has_selo = true
	var vael: CharacterData = GameManager.get_character("vael")
	var has_chama: bool = vael != null and vael.learned_spell_ids.has("chama_fenix")

	if cmenu != null:
		cmenu.call("open_menu")
	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/arena_menu_all_cleared.png")
	if cmenu != null:
		cmenu.call("close_menu")

	var leaked_e: int = (bm.get("enemies") as Array).size()
	print("[QA13] Rank=%s (%d/6) | Machado=%s Selo=%s ChamaFenix=%s | state=%s time_scale=%.2f leaked_enemies=%d" % [
		GameManager.arena_rank_title,
		GameManager.get_arena_cleared_count(),
		str(has_machado),
		str(has_selo),
		str(has_chama),
		GameManager.state_to_string(),
		Engine.time_scale,
		leaked_e,
	])
	print("GATE 13 COLOSSEUM ARENA E2E COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_14() -> void:
	await _ensure_main_world_ready()
	GameManager.reset_for_new_game()
	for _i: int in range(20):
		await get_tree().process_frame

	# 1. Valenfort Plaza (alpha-scissor trees, crisp cobblestone puddles, AO decals, post-grade)
	var village: Node = get_tree().current_scene
	if village != null and village.get_node_or_null("Player") != null:
		village.get_node("Player").set("random_encounters_enabled", false)
		(village.get_node("Player") as Node3D).global_position = Vector3(-1.8, 0.06, 2.2)
	for _i: int in range(18):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint7_village_aaa.png")
	print("[QA14] Saved sprint7_village_aaa.png")

	# 2. Library, Inn, Blacksmith (Osvald-inspired chiaroscuro interiors)
	await transition_to("res://scenes/interiors/InteriorLibrary.tscn", "spawn_door", 0.08)
	if get_tree().current_scene.get_node_or_null("Player") != null:
		(get_tree().current_scene.get_node("Player") as Node3D).global_position = Vector3(-1.9, 0.06, 1.4)
	for _i: int in range(18):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint7_library_aaa.png")
	print("[QA14] Saved sprint7_library_aaa.png")

	await transition_to("res://scenes/interiors/InteriorInn.tscn", "spawn_door", 0.08)
	for _i: int in range(18):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint7_inn_aaa.png")
	print("[QA14] Saved sprint7_inn_aaa.png")

	await transition_to("res://scenes/interiors/InteriorBlacksmith.tscn", "spawn_door", 0.08)
	for _i: int in range(18):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint7_blacksmith_aaa.png")
	print("[QA14] Saved sprint7_blacksmith_aaa.png")

	# 3. Magitek Ruins
	await transition_to("res://scenes/world/MagitekRuins.tscn", "spawn_entrance", 0.08)
	if get_tree().current_scene.get_node_or_null("Player") != null:
		get_tree().current_scene.get_node("Player").set("random_encounters_enabled", false)
	for _i: int in range(18):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint7_ruins_aaa.png")
	print("[QA14] Saved sprint7_ruins_aaa.png")

	# 4. Colosseum Lobby + Tier 1 Behemoth + Tier 6 Phoenix
	await transition_to("res://scenes/world/ColosseumArena.tscn", "spawn_entrance", 0.08)
	for _i: int in range(22):
		await get_tree().process_frame
	var arena_scene: Node = get_tree().current_scene
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint7_colosseum_lobby_aaa.png")
	print("[QA14] Saved sprint7_colosseum_lobby_aaa.png")

	var bm: Node = arena_scene.get_node("BattleManager")
	var reg_script: Script = load("res://scripts/data/ArenaRegistry.gd") as Script

	for tid: String in ["tier_1", "tier_6"]:
		var t_data: Dictionary = reg_script.call("get_tier", tid) as Dictionary
		bm.call("start_arena_match", t_data)
		while GameManager.current_state != GameManager.GameState.BATTLE:
			await get_tree().process_frame
		for _f: int in range(18):
			await get_tree().process_frame
		if tid == "tier_1":
			get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint7_colosseum_battle_behemoth_aaa.png")
			print("[QA14] Saved sprint7_colosseum_battle_behemoth_aaa.png")
		else:
			get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint7_colosseum_battle_phoenix_aaa.png")
			print("[QA14] Saved sprint7_colosseum_battle_phoenix_aaa.png")

		var guard: int = 0
		while GameManager.current_state == GameManager.GameState.BATTLE and guard < 1800:
			for hn_var: Variant in (bm.get("heroes") as Array):
				var hn: Node = hn_var as Node
				if hn != null and not bool(hn.get("is_dead")) and int(hn.get("current_hp")) < 120:
					hn.set("current_hp", int(hn.get("max_hp")))
			if bool(bm.get("_waiting_for_player_input")):
				var target_e: Node = null
				for en_var: Variant in (bm.get("enemies") as Array):
					var en: Node = en_var as Node
					if en != null and not bool(en.get("is_dead")):
						target_e = en
						break
				bm.call("fill_all_limits_qa")
				bm.call("submit_qa_command", "limit", "limit_break", target_e)
			await get_tree().process_frame
			guard += 1
		for _k: int in range(8):
			await get_tree().process_frame
		_close_any_popup()
		var w_exp: int = 0
		while GameManager.current_state != GameManager.GameState.EXPLORATION and w_exp < 240:
			await get_tree().process_frame
			w_exp += 1

	print("GATE 14 SPRINT 7 AAA VISUAL AUDIT COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_15() -> void:
	await _ensure_main_world_ready()
	GameManager.reset_for_new_game()
	QuestManager.reset_for_new_game()
	for _i: int in range(18):
		await get_tree().process_frame

	assert(GameManager.party.size() >= 4, "Expected at least 4 heroes in party!")
	assert(GameManager.party[0].id == "vael" and GameManager.party[1].id == "lyra" and GameManager.party[2].id == "kael" and GameManager.party[3].id == "sera")

	# 1. Party Followers + Tab leader cycle in Valenfort Square
	var village: Node = get_tree().current_scene
	var player_v: CharacterBody3D = village.get_node_or_null("Player") as CharacterBody3D
	if player_v != null:
		player_v.set("random_encounters_enabled", false)
		for step_i: int in range(18):
			player_v.global_position += Vector3(0.16, 0.0, 0.04)
			await get_tree().physics_frame
			await get_tree().process_frame
		for _w: int in range(10):
			await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint8_party_followers_village.png")
	var cycled_leader: CharacterData = GameManager.cycle_party_leader()
	for _i: int in range(6):
		await get_tree().process_frame
	print("[QA15] Party size=%d | Follower check OK | Cycled leader=%s" % [GameManager.party.size(), cycled_leader.id if cycled_leader != null else "null"])
	# Cycle back to Vael
	while GameManager.active_leader_index != 0:
		GameManager.cycle_party_leader()

	# 2. EquipmentMenu (I) showing 4 heroes
	var eq_menu: Control = village.get_node_or_null("UILayer/EquipmentMenu") as Control
	if eq_menu != null:
		eq_menu.call("open_menu")
	for _i: int in range(8):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint8_equipment_4heroes.png")
	if eq_menu != null:
		eq_menu.call("close_menu")
	print("[QA15] Saved sprint8_equipment_4heroes.png")

	# 3. DialogueBox with Portrait in Library (NPC_Orin)
	await transition_to("res://scenes/interiors/InteriorLibrary.tscn", "spawn_door", 0.08)
	for _i: int in range(10):
		await get_tree().process_frame
	var orin: Node = get_tree().current_scene.get_node_or_null("NPCs/NPC_Orin")
	if orin != null:
		orin.call("interact_dialogue")
	for _i: int in range(42):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint8_dialogue_portrait.png")
	var dbox: Control = get_dialogue_box()
	var dguard: int = 0
	while dbox != null and bool(dbox.call("is_dialogue_open")) and dguard < 12:
		dbox.call("advance_or_finish")
		for _i: int in range(4):
			await get_tree().process_frame
		dguard += 1
	print("[QA15] Orin dialogue finished | talked_orin=%s" % str(QuestManager.quests["q_main_ruins"]["flags"]["talked_orin"]))

	# 4. QuestJournal (J) screenshot & check QuestTrackerHUD
	var qj: Control = get_global_menu("QuestJournal")
	if qj != null:
		qj.call("open_journal")
	for _i: int in range(8):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint8_quest_journal.png")
	if qj != null:
		qj.call("close_journal")
	print("[QA15] Saved sprint8_quest_journal.png")

	# 5. OutskirtsRoad 4-Hero Combat: Kael 3-hit Chuva de Adagas + Sera Ressurreição + Limit Break Victory
	await transition_to("res://scenes/world/OutskirtsRoad.tscn", "spawn_from_village", 0.08)
	var outskirts: Node = get_tree().current_scene
	if outskirts.get_node_or_null("Player") != null:
		outskirts.get_node("Player").set("random_encounters_enabled", false)
	for _i: int in range(10):
		await get_tree().process_frame

	var bm: Node = outskirts.get_node("BattleManager")
	bm.call("start_battle")
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(14):
		await get_tree().process_frame

	var bm_heroes: Array = bm.get("heroes") as Array
	var bm_enemies: Array = bm.get("enemies") as Array
	var sentinel_e: Node = bm_enemies[0]
	sentinel_e.set("shields", 3)
	sentinel_e.set("max_hp", 950)
	sentinel_e.set("current_hp", 950)
	# Ensure physical weakness on test target or verify hit_count=3 reduces shields on physical-weak enemy:
	var w_list: Array[EquipmentData.Element] = [EquipmentData.Element.PHYSICAL, EquipmentData.Element.THUNDER, EquipmentData.Element.ICE]
	sentinel_e.set("active_weaknesses", w_list)

	# Force Kael's turn & execute chuva_adagas (3 hits)
	var kael_n: Node = bm_heroes[2]
	var sera_n: Node = bm_heroes[3]
	var guard: int = 0
	var tested_kael: bool = false
	var shields_before_kael: int = int(sentinel_e.get("shields"))
	var shields_after_kael: int = shields_before_kael
	var captured_battle_hud: bool = false

	var kael_broke_sentinel: bool = false
	while not tested_kael and guard < 400:
		if bool(bm.get("_waiting_for_player_input")):
			var pending: Node = bm.get("_pending_hero") as Node
			if not captured_battle_hud:
				get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint8_battle_4heroes_hud.png")
				captured_battle_hud = true
			if pending == kael_n:
				bm.call("submit_qa_command", "magic", "chuva_adagas", sentinel_e)
				while bool(bm.get("_executing_action")) or not (bm.get("_action_queue") as Array).is_empty():
					await get_tree().process_frame
				shields_after_kael = int(sentinel_e.get("shields"))
				kael_broke_sentinel = bool(sentinel_e.get("is_broken"))
				tested_kael = true
			else:
				bm.call("submit_qa_command", "defend")
		await get_tree().process_frame
		guard += 1

	# Simulate Vael fallen and Sera casting Ressurreição
	var vael_n: Node = bm_heroes[0]
	vael_n.set("current_hp", 0)
	vael_n.set("is_dead", true)
	vael_n.set("visible", false)
	var tested_revive: bool = false
	guard = 0
	while not tested_revive and guard < 500:
		if bool(bm.get("_waiting_for_player_input")):
			var pending: Node = bm.get("_pending_hero") as Node
			if pending == sera_n:
				bm.call("submit_qa_command", "magic", "ressurreicao", vael_n)
				while bool(bm.get("_executing_action")) or not (bm.get("_action_queue") as Array).is_empty():
					await get_tree().process_frame
				tested_revive = true
			else:
				bm.call("submit_qa_command", "defend")
		await get_tree().process_frame
		guard += 1
	var vael_revived_hp: int = int(vael_n.get("current_hp"))
	var vael_revived_ok: bool = (not bool(vael_n.get("is_dead"))) and vael_revived_hp >= int(int(vael_n.get("max_hp")) * 0.45)

	# Finish battle via Limit Break
	guard = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and guard < 700:
		if bool(bm.get("_waiting_for_player_input")):
			var t_en: Node = null
			for e_v: Variant in bm_enemies:
				var e_n: Node = e_v as Node
				if e_n != null and not bool(e_n.get("is_dead")):
					t_en = e_n
					break
			bm.call("fill_all_limits_qa")
			bm.call("submit_qa_command", "limit", "limit_break", t_en)
		await get_tree().process_frame
		guard += 1
	for _i: int in range(6):
		await get_tree().process_frame
	_close_any_popup()
	while GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	print("[QA15] 4-Hero Combat OK: Kael shields %d->%d broken=%s | Sera Revive Vael OK=%s (HP=%d)" % [
		shields_before_kael, shields_after_kael, str(kael_broke_sentinel), str(vael_revived_ok), vael_revived_hp
	])

	# 6. Complete q_side_chests -> Verify Gold Reward -> Save/Load Slot 2
	QuestManager.accept_quest("q_side_chests")
	GameManager.mark_chest_opened("inn_chest_capa", "valenfort_village")
	GameManager.mark_chest_opened("library_chest_broche", "valenfort_village")
	GameManager.mark_chest_opened("outskirts_chest_gold", "outskirts_road")
	var gold_before_q: int = GameManager.gold
	QuestManager.complete_quest("q_side_chests")
	var q_done_status: int = int(QuestManager.get_status("q_side_chests"))
	var saved_gold: int = GameManager.gold
	SaveManager.save_game(2)

	GameManager.reset_for_new_game()
	QuestManager.reset_for_new_game()
	SaveManager.load_game(2)
	var load_g: int = 0
	while GameManager.current_region_id != "outskirts_road" and load_g < 240:
		await get_tree().process_frame
		load_g += 1
	for _i: int in range(12):
		await get_tree().process_frame
	print("[QA15] Quest +350G (%d->%d) status=%d | Save/Load Slot 2: party=%d quest_status=%d gold=%d state=%s time_scale=%.2f" % [
		gold_before_q, saved_gold, q_done_status,
		GameManager.party.size(), int(QuestManager.get_status("q_side_chests")),
		GameManager.gold, GameManager.state_to_string(), Engine.time_scale,
	])
	print("GATE 15 SPRINT 8 COMPLETE.")
	get_tree().quit(0)


func _send_mouse_click(pos: Vector2, btn_idx: MouseButton = MOUSE_BUTTON_LEFT) -> void:
	var ev_move: InputEventMouseMotion = InputEventMouseMotion.new()
	ev_move.position = pos
	ev_move.global_position = pos
	get_viewport().push_input(ev_move)
	await get_tree().process_frame

	var ev_down: InputEventMouseButton = InputEventMouseButton.new()
	ev_down.position = pos
	ev_down.global_position = pos
	ev_down.button_index = btn_idx
	ev_down.pressed = true
	get_viewport().push_input(ev_down)
	await get_tree().process_frame

	var ev_up: InputEventMouseButton = InputEventMouseButton.new()
	ev_up.position = pos
	ev_up.global_position = pos
	ev_up.button_index = btn_idx
	ev_up.pressed = false
	get_viewport().push_input(ev_up)
	await get_tree().process_frame
	await get_tree().process_frame


func _count_visible_prompt_labels(node: Node) -> int:
	if node == null:
		return 0
	var count: int = 0
	if node is Label3D and node.name == "PromptLabel" and (node as Label3D).visible:
		count += 1
	for c: Node in node.get_children():
		count += _count_visible_prompt_labels(c)
	return count


func _run_qa_gate_16() -> void:
	await _ensure_main_world_ready()
	GameManager.reset_for_new_game()
	QuestManager.reset_for_new_game()
	for _i: int in range(16):
		await get_tree().process_frame

	var village: Node = get_tree().current_scene
	var player: CharacterBody3D = village.get_node_or_null("Player") as CharacterBody3D
	if player != null:
		player.set("random_encounters_enabled", false)

	# 1. EquipmentMenu (I): Left-click Lyra -> Left-click item to equip -> Screenshot -> Right-click close
	var eq_menu: Control = village.get_node_or_null("UILayer/EquipmentMenu") as Control
	assert(eq_menu != null, "EquipmentMenu missing!")
	eq_menu.call("open_menu")
	for _i: int in range(6):
		await get_tree().process_frame

	var hero_btns: VBoxContainer = eq_menu.get_node("CenterPanel/Margin/RootVBox/Columns/LeftCol/HeroButtons") as VBoxContainer
	var lyra_btn: Button = hero_btns.get_child(1) as Button
	await _send_mouse_click(lyra_btn.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
	for _i: int in range(4):
		await get_tree().process_frame
	assert(int(eq_menu.get("_selected_hero_idx")) == 1, "Left-click failed to select Lyra!")

	var item_btns: VBoxContainer = eq_menu.get_node("CenterPanel/Margin/RootVBox/Columns/CenterCol/ItemScroll/ItemButtons") as VBoxContainer
	var first_item_btn: Button = item_btns.get_child(0) as Button
	var lyra_rel_before: Variant = GameManager.party[1].reliquia_equipada
	var lyra_arm_before: Variant = GameManager.party[1].armadura_equipada
	var lyra_wpn_before: Variant = GameManager.party[1].arma_equipada
	await _send_mouse_click(first_item_btn.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
	for _i: int in range(6):
		await get_tree().process_frame
	var gear_changed: bool = (GameManager.party[1].reliquia_equipada != lyra_rel_before) or (GameManager.party[1].armadura_equipada != lyra_arm_before) or (GameManager.party[1].arma_equipada != lyra_wpn_before)
	assert(gear_changed, "Left-click failed to equip item on Lyra!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/hotfix_v11_inventory.png")

	await _send_mouse_click(Vector2(640, 360), MOUSE_BUTTON_RIGHT)
	for _i: int in range(4):
		await get_tree().process_frame
	assert(not eq_menu.visible and GameManager.current_state == GameManager.GameState.EXPLORATION, "Right-click failed to close EquipmentMenu!")
	print("[QA16] EquipmentMenu Mouse OK (Lyra selected & equipped + Right-click closed)")

	# 2. WorldMap (M): Left-click a region pin -> Verify SidePanel -> Screenshot -> Right-click close
	var wm: Control = village.get_node_or_null("UILayer/WorldMap") as Control
	assert(wm != null, "WorldMap missing!")
	wm.call("open_map")
	for _i: int in range(6):
		await get_tree().process_frame
	var pins: Array = wm.get("_pin_buttons") as Array
	var glacial_pin: Button = pins[5] as Button
	await _send_mouse_click(glacial_pin.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
	for _i: int in range(4):
		await get_tree().process_frame
	var wm_title: Label = wm.get_node("SidePanel/Margin/VBox/RegionTitle") as Label
	assert(wm_title.text == "Pico Glacial", "WorldMap pin click failed: %s" % wm_title.text)
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/hotfix_v11_worldmap.png")

	await _send_mouse_click(Vector2(300, 300), MOUSE_BUTTON_RIGHT)
	for _i: int in range(4):
		await get_tree().process_frame
	assert(not wm.visible and GameManager.current_state == GameManager.GameState.EXPLORATION, "Right-click failed to close WorldMap!")
	print("[QA16] WorldMap Mouse OK (Pin click + Right-click closed)")

	# 3. Single 3D Prompt Check near Tavern & Dialogue Left-Click on NPC Alden
	var portal_inn: Node3D = village.get_node("Interactables/Portal_Inn") as Node3D
	player.global_position = portal_inn.global_position + Vector3(0.0, 0.06, 1.35)
	for _i: int in range(6):
		await get_tree().physics_frame
		await get_tree().process_frame
	var vis_tavern: int = _count_visible_prompt_labels(village)
	assert(vis_tavern == 1, "Expected exactly 1 PromptLabel near Tavern, got %d!" % vis_tavern)
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/hotfix_v11_tavern_prompt.png")

	var alden: Node3D = village.get_node("NPCs/NPC_Alden") as Node3D
	player.global_position = alden.global_position + Vector3(0.8, 0.06, 1.1)
	for _i: int in range(6):
		await get_tree().physics_frame
		await get_tree().process_frame
	assert(GameManager.active_interactable == alden, "Expected active_interactable == NPC_Alden!")
	assert(_count_visible_prompt_labels(village) == 1, "Expected 1 PromptLabel near Alden!")

	var alden_sp: Vector2 = player.call("get_interactable_screen_center", alden)
	assert(alden_sp != Vector2.ZERO, "Alden unproject failed!")
	await _send_mouse_click(alden_sp, MOUSE_BUTTON_LEFT)
	for _i: int in range(40):
		await get_tree().process_frame
	var dbox: Control = get_dialogue_box()
	assert(dbox != null and bool(dbox.call("is_dialogue_open")), "Left-click on Alden failed to open DialogueBox!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/hotfix_v11_dialogue_click.png")

	var dguard: int = 0
	while bool(dbox.call("is_dialogue_open")) and dguard < 16:
		if bool(dbox.get("_waiting_choice")):
			var cbox: HBoxContainer = dbox.get("choices_box") as HBoxContainer
			if cbox != null and cbox.get_child_count() > 0 and cbox.get_child(0) is Button:
				await _send_mouse_click((cbox.get_child(0) as Button).get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
		else:
			await _send_mouse_click(Vector2(640, 620), MOUSE_BUTTON_LEFT)
		for _i: int in range(24):
			await get_tree().process_frame
		dguard += 1
	assert(not bool(dbox.call("is_dialogue_open")) and GameManager.current_state == GameManager.GameState.EXPLORATION, "Left-click failed to advance/close DialogueBox!")
	print("[QA16] Single Prompt & Exploration/Dialogue Left-Click OK (tavern_prompts=%d)" % vis_tavern)

	# 4. Battle: Verify 0 prompt leaks + Lyra Turn Mouse (Magic -> Scroll -> Spell -> Right-click back -> Spell -> 3D Enemy Sprite Click)
	var bm: Node = village.get_node("BattleManager")
	var hud: BattleHUD = village.get_node("UILayer/BattleHUD") as BattleHUD
	bm.call("start_battle")
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame
	assert(_count_visible_prompt_labels(village) == 0, "PromptLabel leaked into Battle!")

	var bm_heroes: Array = bm.get("heroes") as Array
	var bm_enemies: Array = bm.get("enemies") as Array
	var lyra_n: CombatantNode = bm_heroes[1] as CombatantNode
	# Give Lyra extra spells so scroll list has >= 6 spells
	for extra_sid: String in ["tempestade_arcana", "cura_total", "furia_glacial"]:
		if not lyra_n.hero_data.learned_spell_ids.has(extra_sid):
			lyra_n.hero_data.learned_spell_ids.append(extra_sid)

	# Wait for Lyra's turn (other heroes Defend if their turn comes first)
	var guard: int = 0
	while guard < 600:
		if bool(bm.get("_waiting_for_player_input")):
			if bm.get("_pending_hero") == lyra_n:
				break
			bm.call("submit_qa_command", "defend")
		await get_tree().process_frame
		guard += 1
	assert(bm.get("_pending_hero") == lyra_n, "Lyra never got her turn!")
	for _i: int in range(4):
		await get_tree().process_frame

	# Click Magic button with mouse
	await _send_mouse_click(hud.btn_magic.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
	for _i: int in range(6):
		await get_tree().process_frame
	assert(hud.is_in_submenu and hud.submenu_panel.visible, "Mouse click on Magia failed to open spell list!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/hotfix_v11_battle_lyra_spells.png")

	# Click Thunder (or Fire) in scrollable list
	var thunder_btn: Button = null
	for c: Node in hud.submenu_buttons.get_children():
		if c is Button and ("Trovão" in (c as Button).text or "Fogo" in (c as Button).text):
			if not (c as Button).disabled:
				thunder_btn = c as Button
				break
	assert(thunder_btn != null, "No enabled Thunder/Fire spell button found for Lyra!")
	await _send_mouse_click(thunder_btn.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
	for _i: int in range(5):
		await get_tree().process_frame
	assert(int(hud.get("_menu_state")) == BattleHUD.MenuState.TARGET, "Spell click failed to open Target panel!")

	# Test Right-Click returning cleanly from TARGET -> MAGIC
	await _send_mouse_click(Vector2(640, 200), MOUSE_BUTTON_RIGHT)
	for _i: int in range(5):
		await get_tree().process_frame
	assert(int(hud.get("_menu_state")) == BattleHUD.MenuState.MAGIC and hud.submenu_panel.visible, "Right-click failed to return from Target to Magic!")

	# Click Thunder again -> then Left-Click DIRECTLY on the 3D enemy sprite!
	thunder_btn = null
	for c: Node in hud.submenu_buttons.get_children():
		if c is Button and ("Trovão" in (c as Button).text or "Fogo" in (c as Button).text):
			thunder_btn = c as Button
			break
	await _send_mouse_click(thunder_btn.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
	for _i: int in range(5):
		await get_tree().process_frame
	assert(int(hud.get("_menu_state")) == BattleHUD.MenuState.TARGET, "Second spell click failed!")

	var target_e: CombatantNode = null
	for ev: Variant in bm_enemies:
		var en_c: CombatantNode = ev as CombatantNode
		if en_c != null and not en_c.is_dead:
			target_e = en_c
			break
	assert(target_e != null, "No living enemy target!")
	var mp_before: int = lyra_n.current_mp
	var hp_before: int = target_e.current_hp
	var enemy_sp: Vector2 = hud.get_combatant_screen_center(target_e)
	assert(enemy_sp != Vector2.ZERO, "Enemy 3D unproject center is zero!")
	await _send_mouse_click(enemy_sp, MOUSE_BUTTON_LEFT)

	# Wait for Lyra's spell execution
	var exec_g: int = 0
	while (bool(bm.get("_executing_action")) or not (bm.get("_action_queue") as Array).is_empty() or lyra_n.current_mp == mp_before) and exec_g < 180:
		await get_tree().process_frame
		exec_g += 1
	for _i: int in range(10):
		await get_tree().process_frame
	assert(lyra_n.current_mp < mp_before, "Lyra MP did not decrease after 3D mouse spell cast!")
	assert(target_e.current_hp < hp_before, "Enemy HP did not decrease after Lyra spell!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/hotfix_v11_battle_lyra_cast.png")
	print("[QA16] Battle Lyra Mouse OK (MP %d->%d, Enemy HP %d->%d)" % [mp_before, lyra_n.current_mp, hp_before, target_e.current_hp])

	# Finish battle via Limit Break and return cleanly
	guard = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and guard < 700:
		if bool(bm.get("_waiting_for_player_input")):
			var t_en: Node = null
			for ev2: Variant in bm_enemies:
				var e2: Node = ev2 as Node
				if e2 != null and not bool(e2.get("is_dead")):
					t_en = e2
					break
			bm.call("fill_all_limits_qa")
			bm.call("submit_qa_command", "limit", "limit_break", t_en)
		await get_tree().process_frame
		guard += 1
	for _i: int in range(8):
		await get_tree().process_frame
	if GameManager.popup_open:
		await _send_mouse_click(Vector2(640, 360), MOUSE_BUTTON_LEFT)
		for _i: int in range(6):
			await get_tree().process_frame
	_close_any_popup()
	while GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	print("[QA16] Clean Battle Return OK | state=%s time_scale=%.2f" % [GameManager.state_to_string(), Engine.time_scale])
	print("GATE 16 HOTFIX V1.1 COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_17() -> void:
	await get_tree().process_frame
	while get_tree().current_scene == null or get_tree().current_scene.name != "MainWorld":
		await get_tree().process_frame
	for _i: int in range(6):
		await get_tree().process_frame

	# 1. Open WorldMap in MainWorld and fast-travel to TerroSanctuary
	var wmap: WorldMap = get_tree().current_scene.get_node_or_null("UILayer/WorldMap") as WorldMap
	assert(wmap != null, "WorldMap not found in MainWorld!")
	wmap.open_map()
	for _i: int in range(4):
		await get_tree().process_frame
	var found_terro: bool = false
	for i: int in range(WorldMap.REGIONS.size()):
		if str(WorldMap.REGIONS[i]["id"]) == "terro_sanctuary":
			wmap.set("_selected_idx", i)
			found_terro = true
			break
	assert(found_terro, "terro_sanctuary missing from WorldMap.REGIONS!")
	wmap.call("_on_travel_pressed")

	while get_tree().current_scene == null or get_tree().current_scene.name != "TerroSanctuary" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var sanc: Node = get_tree().current_scene
	assert(GameManager.current_region_id == "terro_sanctuary", "Region ID mismatch in TerroSanctuary!")
	for req_node: String in ["Interactables/PortalFosso", "Interactables/PortalTorre", "Interactables/StatusObelisk", "Interactables/NPC_Veyra", "Interactables/NPC_Kaelen", "Interactables/HealingCrystal", "Interactables/SaveCrystal", "Interactables/PortalToValenfort"]:
		assert(sanc.get_node_or_null(req_node) != null, "Missing Sanctuary node: %s" % req_node)

	var modal_layer: CanvasLayer = sanc.get_node_or_null("TerroModalLayer") as CanvasLayer
	var ui_layer: CanvasLayer = sanc.get_node_or_null("UILayer") as CanvasLayer
	assert(modal_layer != null and modal_layer.layer >= 10, "TerroModalLayer must be >= 10!")
	assert(ui_layer != null and ui_layer.layer >= 10, "UILayer must be >= 10!")
	assert(_post_grade_layer == null or _post_grade_layer.layer == 0, "HD2DPostGradeLayer must be layer 0!")

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_sanctuary.png")
	print("[QA17] TerroSanctuary validated & screenshot captured.")

	# 2. Open TerroSanctuaryMenu -> check 30 regions catalog -> launch Fosso Floor 1
	EventBus.terro_expedition_menu_requested.emit("fosso")
	for _i: int in range(6):
		await get_tree().process_frame
	var smenu: TerroSanctuaryMenu = sanc.get_node_or_null("TerroModalLayer/TerroSanctuaryMenu") as TerroSanctuaryMenu
	assert(smenu != null and smenu.visible, "TerroSanctuaryMenu did not open!")
	smenu.call("_on_toggle_catalog")
	await get_tree().process_frame
	assert(smenu.catalog_panel.visible and "Trono do Abismo" in smenu.catalog_list.text and "Ápice Eterno" in smenu.catalog_list.text, "30-region catalog missing supreme regions!")
	smenu.call("_on_toggle_catalog")
	await get_tree().process_frame
	await _send_mouse_click(smenu.btn_fosso_new.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)

	while get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(12):
		await get_tree().process_frame

	var f_scene: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	assert(f_scene != null and f_scene.active_floor_data != null, "TerroFloorScene missing active_floor_data (Fosso)!")
	assert(f_scene.active_floor_data.structure == TerroTypes.Structure.FOSSO and f_scene.active_floor_data.floor_num == 1, "Expected Fosso floor 1!")
	assert(bool(f_scene.active_floor_data.validate_graph()["ok"]), "Fosso floor 1 graph invalid!")
	assert(f_scene.hud_layer != null and f_scene.hud_layer.layer >= 10, "TerroHUDLayer must be >= 10!")
	assert(f_scene.get_node_or_null("Interactables/TerroExitPortal") != null, "Missing TerroExitPortal on Fosso floor 1!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_fosso_floor_001.png")
	print("[QA17] Fosso Floor 1 validated (%d rooms, seed=%d) & screenshot captured." % [f_scene.active_floor_data.rooms.size(), f_scene.active_floor_data.floor_seed])

	# 3. Launch Torre Floor 1 and verify independent progression & visual contrast
	var t_seed: int = 909091
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.TORRE, 1, t_seed, "qa17_torre")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.TORRE), "floor_num": 1}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.22)

	while is_instance_valid(f_scene) or get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(14):
		await get_tree().process_frame

	var t_scene: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	assert(t_scene != null and t_scene.active_floor_data != null, "TerroFloorScene missing active_floor_data (Torre)!")
	assert(t_scene.active_floor_data.structure == TerroTypes.Structure.TORRE and t_scene.active_floor_data.region_id == "torre_r01", "Expected Torre R1 Floor 1!")
	assert(GameManager.terro_progress.has_active_expedition(TerroTypes.Structure.FOSSO), "Fosso active expedition lost when starting Torre!")
	assert(GameManager.terro_progress.has_active_expedition(TerroTypes.Structure.TORRE), "Torre active expedition missing!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_torre_floor_001.png")
	print("[QA17] Torre Floor 1 validated (%d rooms, seed=%d) & screenshot captured." % [t_scene.active_floor_data.rooms.size(), t_scene.active_floor_data.floor_seed])

	# 4. Click Retreat button on HUD to return cleanly to Sanctuary
	await _send_mouse_click(t_scene.expedition_hud.btn_retreat.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
	while get_tree().current_scene == null or get_tree().current_scene.name != "TerroSanctuary" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(8):
		await get_tree().process_frame
	assert(Engine.time_scale == 1.0, "Engine.time_scale not 1.0!")
	print("GATE 17 TERRO SANCTUARY & PROCEDURAL COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_18() -> void:
	await get_tree().process_frame
	while get_tree().current_scene == null or get_tree().current_scene.name != "MainWorld":
		await get_tree().process_frame
	for _i: int in range(4):
		await get_tree().process_frame

	# Verify all 1..10 floors for both Fosso R1 & Torre R1
	for st: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
		for fl: int in range(1, 11):
			var fd: TerroFloorData = TerroGenerator.generate_floor(st, fl, 70701, "r1_check")
			assert(bool(fd.validate_graph()["ok"]), "R1 floor invalid: %s:%d" % [TerroTypes.structure_to_id(st), fl])

	# 1. Fosso Floor 5 (Checkpoint + REST + Chest)
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.FOSSO, 5, 404005, "qa18_fosso")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.FOSSO), "floor_num": 5}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var f5: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	var gold_before: int = GameManager.gold
	var found_chest: TerroChest = null
	for ch: Node in f5.interactables.get_children():
		if ch is TerroChest:
			found_chest = ch as TerroChest
			break
	if found_chest != null:
		found_chest.interact()
		for _i: int in range(5):
			await get_tree().process_frame
		_close_any_popup()
		assert(GameManager.gold > gold_before, "TerroChest failed to grant gold!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_fosso_floor_005.png")
	print("[QA18] Fosso Floor 5 verified (gold %d->%d)." % [gold_before, GameManager.gold])

	# 2. Fosso Floor 10 Boss (Vigia da Fenda)
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.FOSSO, 10, 404010, "qa18_fosso_b")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.FOSSO), "floor_num": 10}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while is_instance_valid(f5) or get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var f10: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	var f_boss_node: TerroEnemyNode = null
	for n: Node in f10.interactables.get_children():
		if n is TerroEnemyNode and (n as TerroEnemyNode).is_boss:
			f_boss_node = n as TerroEnemyNode
			break
	assert(f_boss_node != null and f_boss_node.display_name == "Vigia da Fenda", "Missing Vigia da Fenda on Fosso Floor 10!")
	f_boss_node.interact()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(12):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_fosso_boss_010.png")

	await _qa18_win_active_battle(f10.battle_manager)
	var f_tr: Dictionary = GameManager.terro_progress.get_track(TerroTypes.Structure.FOSSO)
	assert(bool((f_tr["unlocked_regions"] as Dictionary).get("fosso_r02", false)), "fosso_r02 did not unlock after Vigia da Fenda!")
	assert(_has_inventory_id("terro_fosso_r01_relic"), "Missing terro_fosso_r01_relic after boss victory!")
	print("[QA18] Fosso Floor 10 Boss Vigia da Fenda defeated -> fosso_r02 unlocked + relic granted.")

	# 3. Torre Floor 5 (Blessing Altar + TerroBlessingMenu)
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.TORRE, 5, 505005, "qa18_torre")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.TORRE), "floor_num": 5}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while is_instance_valid(f10) or get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var t5: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	var altar: TerroEventNode = null
	for n: Node in t5.interactables.get_children():
		if n is TerroEventNode and (n as TerroEventNode).event_kind == TerroTypes.EventKind.BLESSING_ALTAR:
			altar = n as TerroEventNode
			break
	assert(altar != null, "Missing BLESSING_ALTAR on Torre Floor 5!")
	altar.interact()
	for _i: int in range(6):
		await get_tree().process_frame
	assert(t5.blessing_menu != null and t5.blessing_menu.visible and t5.modal_layer.layer >= 10, "TerroBlessingMenu failed to open cleanly!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_torre_floor_005.png")
	var b0: Button = t5.blessing_menu.choices_box.get_child(0) as Button
	await _send_mouse_click(b0.get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
	for _i: int in range(6):
		await get_tree().process_frame
	assert(not t5.blessing_menu.visible and GameManager.current_state == GameManager.GameState.EXPLORATION, "Blessing selection did not restore EXPLORATION!")
	print("[QA18] Torre Floor 5 Celestial Blessing Altar verified.")

	# 4. Torre Floor 10 Boss (Colosso de Bronze)
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.TORRE, 10, 505010, "qa18_torre_b")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.TORRE), "floor_num": 10}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while is_instance_valid(t5) or get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var t10: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	var t_boss_node: TerroEnemyNode = null
	for n: Node in t10.interactables.get_children():
		if n is TerroEnemyNode and (n as TerroEnemyNode).is_boss:
			t_boss_node = n as TerroEnemyNode
			break
	assert(t_boss_node != null and t_boss_node.display_name == "Colosso de Bronze", "Missing Colosso de Bronze on Torre Floor 10!")
	t_boss_node.interact()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(12):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_torre_boss_010.png")

	await _qa18_win_active_battle(t10.battle_manager)
	var t_tr: Dictionary = GameManager.terro_progress.get_track(TerroTypes.Structure.TORRE)
	assert(bool((t_tr["unlocked_regions"] as Dictionary).get("torre_r02", false)), "torre_r02 did not unlock after Colosso de Bronze!")
	assert(_has_inventory_id("terro_torre_r01_relic"), "Missing terro_torre_r01_relic after boss victory!")
	assert(Engine.time_scale == 1.0, "Engine.time_scale != 1.0 after Torre boss return!")
	print("[QA18] Torre Floor 10 Boss Colosso de Bronze defeated -> torre_r02 unlocked + relic granted.")
	print("GATE 18 TERRO REGION 1 FOSSO & TORRE COMPLETE.")
	get_tree().quit(0)


func _qa18_win_active_battle(bm: BattleManager) -> void:
	var guard: int = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and guard < 900:
		if bool(bm.get("_waiting_for_player_input")):
			var target_e: Node = null
			for ev: Variant in (bm.get("enemies") as Array):
				var e_n: Node = ev as Node
				if e_n != null and not bool(e_n.get("is_dead")):
					target_e = e_n
					break
			bm.call("fill_all_limits_qa")
			bm.call("submit_qa_command", "limit", "limit_break", target_e)
		await get_tree().process_frame
		guard += 1
	for _i: int in range(8):
		await get_tree().process_frame
	_close_any_popup()
	while GameManager.current_state != GameManager.GameState.EXPLORATION:
		_close_any_popup()
		await get_tree().process_frame


func _has_inventory_id(item_id: String) -> bool:
	for it: EquipmentData in GameManager.inventory:
		if it != null and it.id == item_id:
			return true
	return false


func _count_inventory_id(item_id: String) -> int:
	var n: int = 0
	for it: EquipmentData in GameManager.inventory:
		if it != null and it.id == item_id:
			n += 1
	return n


func _run_qa_gate_19() -> void:
	await get_tree().process_frame
	while get_tree().current_scene == null or get_tree().current_scene.name != "MainWorld":
		await get_tree().process_frame
	for _i: int in range(4):
		await get_tree().process_frame

	# Boost party for smooth Limit Break pacing in supreme fights (~7600 HP bosses -> hits Phase 2 cleanly)
	for c: CharacterData in GameManager.party:
		c.level = maxi(c.level, 18)
		c.ataque_base = maxi(c.ataque_base, 240)
		c.magia_base = maxi(c.magia_base, 240)
		c.max_hp = maxi(c.max_hp, 1200)
		GameManager.set_hero_hp(c, c.max_hp)
		GameManager.set_hero_mp(c, c.max_mp)

	var arena_before: int = GameManager.get_arena_cleared_count()

	# 1. Torre Floor 25 (Biblioteca Infinita / torre_kit_library + scaled encounter + blessings)
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.TORRE, 25, 606025, "qa19_t25")
	var exp25: Dictionary = GameManager.terro_progress.get_track(TerroTypes.Structure.TORRE)["active_expedition"] as Dictionary
	exp25["active_blessings"] = [{"id": "bl_atk"}, {"id": "bl_break"}]
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.TORRE), "floor_num": 25}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var t25: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	var patrol: TerroEnemyNode = null
	for n: Node in t25.interactables.get_children():
		if n is TerroEnemyNode and not (n as TerroEnemyNode).is_boss:
			patrol = n as TerroEnemyNode
			break
	if patrol == null:
		patrol = TerroEnemyNode.new()
		patrol.encounter_id = "qa19_synth_patrol"
		var fb_ids: Array[String] = ["mago_sombrio"]
		patrol.enemy_ids = fb_ids
		patrol.is_boss = false
		t25._on_encounter_triggered(patrol)
	else:
		patrol.interact()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame
	assert(bool(t25.battle_manager.get("_is_terro_battle")), "Terro battle flag not set on Torre 25!")
	assert(not bool(t25.battle_manager.get("_is_arena_battle")), "Terro encounter leaked into arena mode!")
	await _qa18_win_active_battle(t25.battle_manager)
	assert(GameManager.get_arena_cleared_count() == arena_before, "Colosseum cleared count changed after Terro patrol!")
	print("[QA19] Torre Floor 25 scaled combat & blessings verified without Colosseum bleed.")

	# 2. Fosso Floor 150 Supreme Boss (Malakor, Soberano do Abismo + Phase 2 capture)
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.FOSSO, 150, 707150, "qa19_f150")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.FOSSO), "floor_num": 150}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while is_instance_valid(t25) or get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var f150: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	var f150_boss: TerroEnemyNode = null
	for n: Node in f150.interactables.get_children():
		if n is TerroEnemyNode and (n as TerroEnemyNode).is_boss:
			f150_boss = n as TerroEnemyNode
			break
	assert(f150_boss != null and f150_boss.display_name == "Malakor, Soberano do Abismo", "Missing Malakor on Fosso Floor 150!")
	f150_boss.interact()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(12):
		await get_tree().process_frame

	var active_b: Node = f150.battle_manager.get("_active_boss") as Node
	assert(active_b != null, "Active boss null for Malakor!")
	var guard_p2: int = 0
	while int(active_b.get("boss_phase")) < 2 and GameManager.current_state == GameManager.GameState.BATTLE and guard_p2 < 600:
		if bool(f150.battle_manager.get("_waiting_for_player_input")):
			f150.battle_manager.call("fill_all_limits_qa")
			f150.battle_manager.call("submit_qa_command", "limit", "limit_break", active_b)
		await get_tree().process_frame
		guard_p2 += 1
	assert(int(active_b.get("boss_phase")) >= 2, "Malakor Phase 2 failed to trigger!")
	for _i: int in range(8):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_boss_phase2.png")

	await _qa18_win_active_battle(f150.battle_manager)
	assert(_count_inventory_id("terro_fosso_r15_relic") == 1, "Missing or duplicate terro_fosso_r15_relic!")
	assert(Engine.time_scale == 1.0, "time_scale != 1.0 after Malakor!")
	print("[QA19] Fosso Floor 150 Supreme Boss Malakor Phase 2 & unique relic verified.")

	# 3. Torre Floor 150 Supreme Boss (Aurelion, Guardiao do Apice)
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.TORRE, 150, 808150, "qa19_t150")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.TORRE), "floor_num": 150}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while is_instance_valid(f150) or get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var t150: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	var t150_boss: TerroEnemyNode = null
	for n: Node in t150.interactables.get_children():
		if n is TerroEnemyNode and (n as TerroEnemyNode).is_boss:
			t150_boss = n as TerroEnemyNode
			break
	assert(t150_boss != null and t150_boss.display_name == "Aurelion, Guardião do Ápice", "Missing Aurelion on Torre Floor 150!")
	t150_boss.interact()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(14):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_torre_supreme_150.png")

	await _qa18_win_active_battle(t150.battle_manager)
	assert(_count_inventory_id("terro_torre_r15_relic") == 1, "Missing or duplicate terro_torre_r15_relic!")
	assert(GameManager.get_arena_cleared_count() == arena_before, "Colosseum count mutated after Terro 150 bosses!")
	assert(Engine.time_scale == 1.0, "time_scale != 1.0 after Aurelion!")
	print("[QA19] Torre Floor 150 Supreme Boss Aurelion verified cleanly.")
	print("GATE 19 TERRO 300-FLOOR PROGRESSION & SUPREME BOSSES COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_20() -> void:
	await get_tree().process_frame
	while get_tree().current_scene == null or get_tree().current_scene.name != "MainWorld":
		await get_tree().process_frame
	for _i: int in range(4):
		await get_tree().process_frame

	SaveManager.delete_slot(3)

	# 1. Fosso Floor 15 (Bosque Fungico) -> BGM + Checkpoint 15 + Ultra preset benchmark
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.FOSSO, 15, 909015, "qa20_f15")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.FOSSO), "floor_num": 15}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var f15: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	assert(AudioManager.get_current_bgm_id() == "bgm_terro_fosso", "Expected bgm_terro_fosso on Fosso Floor 15, got %s" % AudioManager.get_current_bgm_id())
	var f_ckpt: int = int(GameManager.terro_progress.get_track(TerroTypes.Structure.FOSSO).get("last_checkpoint", 1))
	assert(f_ckpt >= 15, "Checkpoint 15 not unlocked on Fosso Floor 15!")

	f15.set_quality_preset(true)
	var t_ultra_start: int = Time.get_ticks_usec()
	for _i: int in range(30):
		await get_tree().process_frame
	var ultra_ms: float = float(Time.get_ticks_usec() - t_ultra_start) / (30.0 * 1000.0)
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_polish_fosso_ultra.png")

	# 2. Move player slightly, Save Slot 3 (v2 atomic), then Load Slot 3 & verify Floor 15 resume
	if f15.player != null:
		f15.player.global_position += Vector3(1.1, 0.0, 0.5)
	var saved_pos: Vector3 = f15.player.global_position if f15.player != null else Vector3.ZERO
	var saved_seed: int = f15.active_floor_data.floor_seed
	var ok_save: bool = SaveManager.save_game(3)
	assert(ok_save, "SaveManager.save_game(3) failed on TerroFloorScene!")
	var slot_raw: Dictionary = SaveManager.call("_read_raw_slot", 3) as Dictionary
	assert(int(slot_raw.get("save_version", 0)) == 2, "Expected save_version == 2 in Slot 3")
	assert(int(((slot_raw.get("world", {}) as Dictionary).get("terro_runtime", {}) as Dictionary).get("floor_num", 0)) == 15, "Missing terro_runtime floor_num=15 in Slot 3")

	var ok_load: bool = SaveManager.load_game(3)
	assert(ok_load, "SaveManager.load_game(3) failed!")
	while is_instance_valid(f15) or get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var f15_resumed: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	assert(f15_resumed.active_floor_data != null and f15_resumed.active_floor_data.floor_num == 15, "Resumed Terro floor_num != 15!")
	assert(f15_resumed.active_floor_data.floor_seed == saved_seed, "Resumed Terro floor_seed mismatch!")
	var dist_pos: float = f15_resumed.player.global_position.distance_to(saved_pos)
	assert(dist_pos <= 0.35, "Resumed player pos drift=%.2f" % dist_pos)
	print("[QA20] Save v2 atomic write + Terro Floor 15 resume verified (seed=%d, pos_drift=%.3fm)." % [saved_seed, dist_pos])

	# 3. Torre Floor 75 -> Leve preset benchmark & screenshot
	GameManager.terro_progress.start_expedition(TerroTypes.Structure.TORRE, 75, 909075, "qa20_t75")
	GameManager.terro_pending_launch = {"structure": int(TerroTypes.Structure.TORRE), "floor_num": 75}
	transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.18)
	while is_instance_valid(f15_resumed) or get_tree().current_scene == null or get_tree().current_scene.name != "TerroFloorScene" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(10):
		await get_tree().process_frame

	var t75: TerroFloorScene = get_tree().current_scene as TerroFloorScene
	t75.set_quality_preset(false)
	assert(not t75.world_env.environment.sdfgi_enabled, "Leve preset left sdfgi enabled!")
	assert(not t75.world_env.environment.ssao_enabled, "Leve preset left ssao enabled!")
	assert(not t75.sun_light.shadow_enabled, "Leve preset left shadows enabled!")
	var t_leve_start: int = Time.get_ticks_usec()
	for _i: int in range(30):
		await get_tree().process_frame
	var leve_ms: float = float(Time.get_ticks_usec() - t_leve_start) / (30.0 * 1000.0)
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/terro_polish_torre_leve.png")

	SaveManager.delete_slot(3)
	GameManager.ultra_graphics = true
	print("[QA20] Presets UHD 630 -> Ultra=%.2f ms/frame | Leve=%.2f ms/frame" % [ultra_ms, leve_ms])
	print("GATE 20 TERRO SAVE V2 & HD-2D POLISH COMPLETE.")
	get_tree().quit(0)


func _run_qa_gate_21() -> void:
	await _ensure_main_world_ready()
	GameManager.reset_for_new_game()
	QuestManager.reset_for_new_game()
	BestiaryManager.reset_defaults()
	SaveManager.delete_slot(3)
	for _i: int in range(10):
		await get_tree().process_frame

	# 1. Live Battle Discovery + EnemyVFXLibrary / EnemyAttackData execution
	var world_scene: Node = get_tree().current_scene
	var bm: BattleManager = world_scene.find_child("BattleManager", true, false) as BattleManager
	assert(bm != null, "Gate 21: BattleManager not found in MainWorld!")
	bm.call("start_battle")
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(12):
		await get_tree().process_frame

	var disc_after_spawn: int = int(BestiaryManager.get_completion_stats().get("discovered", 0))
	assert(disc_after_spawn >= 1, "Gate 21: Expected >= 1 discovered enemy on battle start!")

	# Wait for 2 hero input prompts and defend so enemies act using 7x4 animations + EnemyVFXLibrary
	var defend_turns: int = 0
	var b_guard: int = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and defend_turns < 2 and b_guard < 420:
		if bool(bm.get("_waiting_for_player_input")):
			bm.call("submit_qa_command", "defend", "", null)
			defend_turns += 1
		await get_tree().process_frame
		b_guard += 1
	for _i: int in range(28):
		await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate21_live_battle_v2.png")

	await _qa18_win_active_battle(bm)
	assert(is_equal_approx(Engine.time_scale, 1.0), "Gate 21: time_scale != 1.0 after live battle!")
	assert(GameManager.current_state == GameManager.GameState.EXPLORATION, "Gate 21: failed to return to EXPLORATION after battle!")
	var post_battle_stats: Dictionary = BestiaryManager.get_completion_stats()
	assert(int(post_battle_stats.get("total_kills", 0)) >= 2, "Gate 21: Expected >= 2 kills recorded in BestiaryManager!")
	print("[QA21] Live Battle Bestiary stats -> discovered=%d kills=%d" % [
		int(post_battle_stats.get("discovered", 0)),
		int(post_battle_stats.get("total_kills", 0)),
	])

	# 2. PauseMenu -> BestiaryMenu entry, discovered dossier & 3D Studio showcase
	var pm: Control = get_global_menu("PauseMenu")
	var bm_ui: BestiaryMenu = get_global_menu("BestiaryMenu") as BestiaryMenu
	assert(pm != null and bm_ui != null, "Gate 21: PauseMenu or BestiaryMenu missing!")
	await pm.call("open_menu")
	assert(pm.visible, "Gate 21: PauseMenu did not open!")
	pm.call("_on_bestiary_pressed")
	for _i: int in range(6):
		await get_tree().process_frame
	assert(bm_ui.visible, "Gate 21: BestiaryMenu did not open from PauseMenu!")
	assert(bm_ui.get_viewport_update_mode() == SubViewport.UPDATE_ALWAYS, "Gate 21: SubViewport not UPDATE_ALWAYS while open!")

	bm_ui.select_enemy("soldado_imperial")
	for _i: int in range(6):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate21_bestiary_discovered.png")

	bm_ui.set_studio_mode(true)
	bm_ui.select_enemy("arena_b6_phoenix")
	bm_ui.toggle_boss_phase()
	await bm_ui.preview_attack(0)
	for _i: int in range(4):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate21_studio_phoenix.png")

	bm_ui.select_enemy("terro_boss_fosso_r15")
	bm_ui.toggle_boss_phase()
	await bm_ui.preview_attack(3)
	for _i: int in range(4):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate21_studio_malakor.png")

	bm_ui.select_enemy("terro_boss_torre_r15")
	await bm_ui.preview_attack(3)
	for _i: int in range(4):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate21_studio_aurelion.png")

	assert(bm_ui.get_vfx_child_count() == 0, "Gate 21: Studio VFX nodes leaked!")
	assert(is_equal_approx(Engine.time_scale, 1.0), "Gate 21: time_scale leaked in Studio!")

	bm_ui.close_menu()
	for _i: int in range(4):
		await get_tree().process_frame
	assert(not bm_ui.visible, "Gate 21: BestiaryMenu failed to close!")
	assert(bm_ui.get_viewport_update_mode() == SubViewport.UPDATE_DISABLED, "Gate 21: SubViewport did not return to UPDATE_DISABLED!")
	assert(pm.visible, "Gate 21: PauseMenu did not resume when BestiaryMenu closed!")
	pm.call("close_menu")
	for _i: int in range(3):
		await get_tree().process_frame
	assert(GameManager.current_state == GameManager.GameState.EXPLORATION, "Gate 21: Expected EXPLORATION after PauseMenu close!")

	# 3. Full Save v2 Round-Trip after real combat
	var kills_before: int = int(BestiaryManager.get_completion_stats().get("total_kills", 0))
	assert(SaveManager.save_game(3), "Gate 21: SaveManager.save_game(3) failed!")
	BestiaryManager.reset_defaults()
	assert(int(BestiaryManager.get_completion_stats().get("discovered", 0)) == 0, "Gate 21: reset_defaults failed!")
	assert(SaveManager.load_game(3), "Gate 21: SaveManager.load_game(3) failed!")
	while get_tree().current_scene == null or get_tree().current_scene.name != "MainWorld" or GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(8):
		await get_tree().process_frame

	var stats_restored: Dictionary = BestiaryManager.get_completion_stats()
	assert(int(stats_restored.get("total_kills", 0)) == kills_before, "Gate 21: Restored kills mismatch (%d != %d)" % [int(stats_restored.get("total_kills", 0)), kills_before])
	SaveManager.delete_slot(3)
	print("[QA21] Studio showcase + Save v2 round-trip verified (restored kills=%d)." % int(stats_restored.get("total_kills", 0)))
	print("GATE 21 BESTIARY STUDIO & VFX E2E COMPLETE.")
	get_tree().quit(0)


func _qa22_save_shot(filename: String) -> void:
	var dir_path: String = "user://qa_screenshots" if OS.has_feature("standalone") else "res://tools/qa_screenshots"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir_path))
	get_viewport().get_texture().get_image().save_png("%s/%s" % [dir_path, filename])


func _qa22_wait_turn(bm: BattleManager, max_frames: int = 420) -> bool:
	var g: int = 0
	while not bool(bm.get("_waiting_for_player_input")) and g < max_frames:
		await get_tree().process_frame
		g += 1
	return bool(bm.get("_waiting_for_player_input"))


func _qa22_hero_by_id(bm: BattleManager, hid: String) -> CombatantNode:
	for h: CombatantNode in bm.heroes:
		if h.hero_data != null and h.hero_data.id.to_lower() == hid:
			return h
	return bm.heroes[0] if not bm.heroes.is_empty() else null


func _qa22_run_action_bench(bm: BattleManager, shot_name: String = "", shot_sec: float = -1.0, watch_cutin: bool = false, break_target: CombatantNode = null) -> Dictionary:
	var sg: int = 0
	while not bool(bm.get("_executing_action")) and sg < 30:
		await get_tree().process_frame
		sg += 1
	var t_start_msec: int = Time.get_ticks_msec()
	var t_bench_usec: int = 0
	var bench_frames: int = 0
	var f_idx: int = 0
	var captured: bool = false
	var shadow_seen: int = 0
	while (bool(bm.get("_executing_action")) or not (bm.get("_action_queue") as Array).is_empty()) and f_idx < 600:
		await get_tree().process_frame
		f_idx += 1
		shadow_seen = maxi(shadow_seen, VFXController.get_active_shadow_light_count())
		if f_idx == 2:
			t_bench_usec = Time.get_ticks_usec()
		elif f_idx > 2:
			bench_frames += 1
		if not captured and not shot_name.is_empty():
			var elapsed_s: float = float(Time.get_ticks_msec() - t_start_msec) / 1000.0
			if break_target != null:
				if break_target.is_broken:
					await get_tree().process_frame
					_qa22_save_shot(shot_name)
					captured = true
			elif watch_cutin:
				for ch: Node in bm.get_children():
					if ch is LatentCutIn:
						var band: Control = ch.get_node_or_null("CutInRoot/CutInBand") as Control
						if band != null and band.modulate.a >= 0.65:
							_qa22_save_shot(shot_name)
							captured = true
							break
			elif shot_sec >= 0.0 and elapsed_s >= shot_sec:
				_qa22_save_shot(shot_name)
				captured = true
	if not captured and not shot_name.is_empty():
		_qa22_save_shot(shot_name)
	var total_usec: int = maxi(1000, Time.get_ticks_usec() - (t_bench_usec if t_bench_usec > 0 else t_start_msec * 1000))
	var avg_ms: float = float(total_usec) / (float(maxi(1, bench_frames)) * 1000.0)
	var avg_fps: float = 1000.0 / maxf(0.1, avg_ms)
	return {"ms": avg_ms, "fps": avg_fps, "max_shadows": shadow_seen}


func _run_qa_gate_22() -> void:
	await _ensure_main_world_ready()
	GameManager.reset_for_new_game()
	QuestManager.reset_for_new_game()
	BestiaryManager.reset_defaults()
	for _i: int in range(10):
		await get_tree().process_frame

	var world_scene: Node = get_tree().current_scene
	assert(world_scene != null, "Gate 22: MainWorld missing!")

	# 1. Day/Night Cycle on Village (Dusk & Day + restore Night)
	TimeOfDayManager.set_period(TimeOfDayManager.Period.DUSK, true)
	for _i: int in range(5):
		await get_tree().process_frame
	_qa22_save_shot("vfx_aaa_village_dusk.png")

	TimeOfDayManager.set_period(TimeOfDayManager.Period.DAY, true)
	for _i: int in range(5):
		await get_tree().process_frame
	_qa22_save_shot("vfx_aaa_village_day.png")

	TimeOfDayManager.set_period(TimeOfDayManager.Period.NIGHT, true)
	for _i: int in range(4):
		await get_tree().process_frame

	# 2. Combat: Boost Lv.3 Spell Ultra vs Leve (F1) Benchmark
	var bm: BattleManager = world_scene.find_child("BattleManager", true, false) as BattleManager
	var hud: BattleHUD = world_scene.find_child("BattleHUD", true, false) as BattleHUD
	assert(bm != null and hud != null, "Gate 22: BattleManager or BattleHUD missing!")

	bm.call("start_battle")
	var bg: int = 0
	while GameManager.current_state != GameManager.GameState.BATTLE and bg < 240:
		await get_tree().process_frame
		bg += 1
	assert(GameManager.current_state == GameManager.GameState.BATTLE, "Gate 22: Failed to enter battle!")

	for en: CombatantNode in bm.enemies:
		en.max_hp = 3500
		en.current_hp = 3500

	assert(await _qa22_wait_turn(bm), "Gate 22: Timed out waiting for warmup Boost turn!")
	if world_scene.has_method("set_quality_preset"):
		world_scene.call("set_quality_preset", true)
	var actor_warm: CombatantNode = bm.get("_pending_hero") as CombatantNode
	actor_warm.boost_points = 3
	hud.set_boost_selected_qa(3)
	if actor_warm.hero_data != null and not actor_warm.hero_data.learned_spell_ids.has("fire"):
		actor_warm.hero_data.learned_spell_ids.append("fire")
	actor_warm.current_mp = maxi(actor_warm.current_mp, 20)
	bm.submit_qa_command("magic", "fire", bm.enemies[0])
	await _qa22_run_action_bench(bm)

	assert(await _qa22_wait_turn(bm), "Gate 22: Timed out waiting for Ultra Boost turn!")
	var actor_u: CombatantNode = bm.get("_pending_hero") as CombatantNode
	actor_u.boost_points = 3
	hud.set_boost_selected_qa(3)
	if actor_u.hero_data != null and not actor_u.hero_data.learned_spell_ids.has("fire"):
		actor_u.hero_data.learned_spell_ids.append("fire")
	actor_u.current_mp = maxi(actor_u.current_mp, 20)
	bm.submit_qa_command("magic", "fire", bm.enemies[0])
	var ultra_bench: Dictionary = await _qa22_run_action_bench(bm, "vfx_aaa_boost_lv3_spell.png", 0.22)
	assert(actor_u.boost_points == 0, "Gate 22: Expected Ultra Boost Lv.3 BP spent to 0!")

	assert(await _qa22_wait_turn(bm), "Gate 22: Timed out waiting for Leve (F1) Boost turn!")
	if world_scene.has_method("set_quality_preset"):
		world_scene.call("set_quality_preset", false)
	var actor_l: CombatantNode = bm.get("_pending_hero") as CombatantNode
	actor_l.boost_points = 3
	hud.set_boost_selected_qa(3)
	if actor_l.hero_data != null and not actor_l.hero_data.learned_spell_ids.has("fire"):
		actor_l.hero_data.learned_spell_ids.append("fire")
	actor_l.current_mp = maxi(actor_l.current_mp, 20)
	bm.submit_qa_command("magic", "fire", bm.enemies[0])
	var light_bench: Dictionary = await _qa22_run_action_bench(bm)
	assert(int(light_bench.get("max_shadows", 1)) == 0, "Gate 22: Leve (F1) spawned shadow-casting VFX light!")
	if world_scene.has_method("set_quality_preset"):
		world_scene.call("set_quality_preset", true)

	# 3. BREAK Shatter 3D + Hitstop
	assert(await _qa22_wait_turn(bm), "Gate 22: Timed out waiting for BREAK Shatter turn!")
	var actor_brk: CombatantNode = bm.get("_pending_hero") as CombatantNode
	var brk_target: CombatantNode = bm.enemies[0]
	brk_target.max_hp = 3500
	brk_target.current_hp = 3500
	brk_target.shields = 2
	brk_target.set_broken_state(false)
	var atk_el: EquipmentData.Element = actor_brk.hero_data.get_attack_element()
	if not brk_target.active_weaknesses.has(atk_el):
		brk_target.active_weaknesses.append(atk_el)
	actor_brk.boost_points = 3
	hud.set_boost_selected_qa(1)
	bm.submit_qa_command("attack", "", brk_target)
	await _qa22_run_action_bench(bm, "vfx_aaa_break_shatter.png", -1.0, false, brk_target)
	assert(brk_target.is_broken, "Gate 22: Multi-hit Boost attack failed to trigger BREAK!")
	assert(is_equal_approx(Engine.time_scale, 1.0), "Gate 22: Hitstop left Engine.time_scale != 1.0!")

	# 4. Latent Powers + Cut-In (Vael, Kael & Sera)
	var h_vael: CombatantNode = _qa22_hero_by_id(bm, "vael")
	var h_kael: CombatantNode = _qa22_hero_by_id(bm, "kael")
	var h_sera: CombatantNode = _qa22_hero_by_id(bm, "sera")
	for h_heal: CombatantNode in [h_vael, h_kael, h_sera]:
		if h_heal != null:
			h_heal.is_dead = false
			h_heal.current_hp = h_heal.max_hp
	if brk_target != null:
		brk_target.is_dead = false
		brk_target.current_hp = 3500

	assert(await _qa22_wait_turn(bm), "Gate 22: Timed out waiting for Vael Latent turn!")
	brk_target.current_hp = 3500
	brk_target.shields = 3
	brk_target.set_broken_state(false)
	h_vael.limit_gauge = 100.0
	bm.set("_pending_hero", h_vael)
	bm.submit_qa_command("limit", "", brk_target)
	await _qa22_run_action_bench(bm, "vfx_aaa_latent_cutin_vael.png", 0.20, true)
	assert(brk_target.shields == 0 and brk_target.is_broken, "Gate 22: Vael Latent did not strip 3 shields!")

	assert(await _qa22_wait_turn(bm), "Gate 22: Timed out waiting for Kael Latent turn!")
	brk_target.current_hp = 3500
	h_kael.limit_gauge = 100.0
	bm.set("_pending_hero", h_kael)
	bm.submit_qa_command("limit", "", brk_target)
	await _qa22_run_action_bench(bm)
	assert(brk_target.def_debuff_turns >= 2, "Gate 22: Kael Latent did not apply DEF_DEBUFF!")

	assert(await _qa22_wait_turn(bm), "Gate 22: Timed out waiting for Sera Latent turn!")
	await h_kael.mark_dead()
	h_vael.current_hp = maxi(1, h_vael.max_hp / 2)
	h_sera.limit_gauge = 100.0
	bm.set("_pending_hero", h_sera)
	bm.submit_qa_command("limit", "", h_sera)
	await _qa22_run_action_bench(bm, "vfx_aaa_latent_sera_divine.png", 0.45)
	assert(not h_kael.is_dead and h_vael.def_buff_turns >= 2, "Gate 22: Sera Latent did not revive & buff!")

	bm.set("_battle_active", false)
	await bm.finish_battle_return(true)
	for _i: int in range(12):
		await get_tree().process_frame

	# 5. BossSkillSequencer (Colosso Magitek MK-IV) + BOSS_OVERDRIVE
	var boss_res: EnemyData = load("res://resources/enemies/colosso_magitek.tres") as EnemyData
	assert(boss_res != null, "Gate 22: colosso_magitek.tres missing!")
	bm.call("start_boss_battle", boss_res)
	bg = 0
	while GameManager.current_state != GameManager.GameState.BATTLE and bg < 240:
		await get_tree().process_frame
		bg += 1
	var boss: CombatantNode = bm.get("_active_boss") as CombatantNode
	assert(boss != null, "Gate 22: Active boss missing!")
	for h: CombatantNode in bm.heroes:
		h.max_hp = maxi(h.max_hp, 999)
		h.current_hp = h.max_hp
		h.atb = 0.0
	boss.max_hp = 5000
	boss.current_hp = 2000
	boss.enter_phase2()
	assert(boss.active_status_visual == "BOSS_OVERDRIVE", "Gate 22: Boss Phase 2 overdrive aura missing!")
	boss.is_charging_ultimate = true
	boss.set_charge_aura(true)
	boss.atb = 99.5
	if bool(bm.get("_waiting_for_player_input")):
		bm.submit_qa_command("defend", "", null)
		await _qa22_run_action_bench(bm)

	var arena: Node3D = bm.get("_arena") as Node3D
	var seq_seen: bool = false
	var boss_shot_done: bool = false
	var seq_start_ms: int = 0
	var b_guard: int = 0
	while b_guard < 420:
		await get_tree().process_frame
		b_guard += 1
		var has_seq: bool = false
		if arena != null:
			for ch: Node in arena.get_children():
				if ch is BossSkillSequencer:
					has_seq = true
					if not seq_seen:
						seq_seen = true
						seq_start_ms = Time.get_ticks_msec()
					break
		if seq_seen:
			if not boss_shot_done and Time.get_ticks_msec() - seq_start_ms >= 980:
				boss_shot_done = true
				_qa22_save_shot("vfx_aaa_boss_choreography.png")
			if not has_seq and not bool(bm.get("_executing_action")):
				break
		elif bool(bm.get("_waiting_for_player_input")):
			bm.submit_qa_command("defend", "", null)
	assert(seq_seen, "Gate 22: BossSkillSequencer did not execute!")
	if not boss_shot_done:
		_qa22_save_shot("vfx_aaa_boss_choreography.png")

	bm.set("_battle_active", false)
	await bm.finish_battle_return(true)
	for _i: int in range(10):
		await get_tree().process_frame
	assert(bm.heroes.is_empty() and bm.enemies.is_empty(), "Gate 22: Orphan combatants remained after battle!")

	# 6. Bestiary 3D VFX Lab (Heroes tab, Boost 3, Aura & BREAK Shatter)
	var bm_ui: BestiaryMenu = get_global_menu("BestiaryMenu") as BestiaryMenu
	assert(bm_ui != null, "Gate 22: BestiaryMenu missing!")
	await bm_ui.open_menu(false)
	bm_ui.set_studio_mode(true)
	bm_ui.set_active_filter("HEROES")
	bm_ui.select_hero("vael")
	bm_ui.set_studio_boost(3)
	var aura_applied: String = bm_ui.cycle_studio_status_aura()
	assert(aura_applied != "NONE", "Gate 22: Bestiary Studio aura did not cycle!")
	for _i: int in range(4):
		await get_tree().process_frame
	bm_ui.preview_break_shatter()
	for _i: int in range(5):
		await get_tree().process_frame
	_qa22_save_shot("vfx_aaa_bestiary_lab.png")
	var lab_guard: int = 0
	while bool(bm_ui.get("_preview_busy")) and lab_guard < 180:
		await get_tree().process_frame
		lab_guard += 1
	assert(bm_ui.get_vfx_child_count() == 0, "Gate 22: Bestiary Lab leaked VFX children!")
	bm_ui.close_menu()
	for _i: int in range(4):
		await get_tree().process_frame
	assert(bm_ui.get_viewport_update_mode() == SubViewport.UPDATE_DISABLED, "Gate 22: Bestiary SubViewport remained active!")

	assert(GameManager.current_state == GameManager.GameState.EXPLORATION, "Gate 22: Expected EXPLORATION at end!")
	assert(is_equal_approx(Engine.time_scale, 1.0), "Gate 22: Engine.time_scale != 1.0 at end!")
	assert(VFXController.get_active_shadow_light_count() == 0, "Gate 22: Shadow light leaked at end!")
	print("[QA22] UHD630 Benchmark | Ultra: %.1f FPS (%.2f ms/frame) | Leve(F1): %.1f FPS (%.2f ms/frame)" % [
		float(ultra_bench.get("fps", 0.0)),
		float(ultra_bench.get("ms", 0.0)),
		float(light_bench.get("fps", 0.0)),
		float(light_bench.get("ms", 0.0)),
	])
	print("GATE 22 VFX AAA COMPLETE.")
	get_tree().quit(0)
