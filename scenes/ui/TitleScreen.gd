class_name TitleScreen
extends Node3D

@onready var diorama_mount: Node3D = $DioramaMount
@onready var title_cam: Camera3D = $TitleCamera
@onready var ui_root: Control = $CanvasLayer/Root
@onready var menu_panel: Control = $CanvasLayer/Root/MenuPanel
@onready var btn_continue: Button = $CanvasLayer/Root/MenuPanel/Margin/VBox/BtnContinue
@onready var btn_new_game: Button = $CanvasLayer/Root/MenuPanel/Margin/VBox/BtnNewGame
@onready var btn_load: Button = $CanvasLayer/Root/MenuPanel/Margin/VBox/BtnLoad
@onready var btn_options: Button = $CanvasLayer/Root/MenuPanel/Margin/VBox/BtnOptions
@onready var btn_quit: Button = $CanvasLayer/Root/MenuPanel/Margin/VBox/BtnQuit
@onready var music_label: Label = $CanvasLayer/Root/FooterBar/FooterHBox/MusicLabel

var _orbit_time: float = 0.0
var _recent_slot: int = -1
var _waiting_submenu: bool = false


func _ready() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg in ["--qa-gate=6", "--qa-gate=8", "--qa-gate=9", "--qa-gate=10", "--qa-gate=11", "--qa-gate=13", "--qa-gate=14", "--qa-gate=15", "--qa-gate=16", "--qa-gate=17", "--qa-gate=18", "--qa-gate=19", "--qa-gate=20", "--qa-gate=21", "--qa-gate=22"]:
			GameManager.title_preview_mode = false
			get_tree().call_deferred("change_scene_to_file", "res://scenes/world/MainWorld.tscn")
			return

	GameManager.title_preview_mode = true
	GameManager.set_state(GameManager.GameState.TITLE)
	SceneTransition.set_post_grade_preset("title")

	if diorama_mount != null and ResourceLoader.exists("res://scenes/world/MainWorld.tscn"):
		var bg_scene: Node3D = (load("res://scenes/world/MainWorld.tscn") as PackedScene).instantiate() as Node3D
		bg_scene.name = "ValenfortPreview"
		bg_scene.set("preview_only", true)
		diorama_mount.add_child(bg_scene)

	if title_cam != null:
		title_cam.current = true
		var cam_attr: CameraAttributesPractical = CameraAttributesPractical.new()
		cam_attr.dof_blur_far_enabled = true
		cam_attr.dof_blur_far_distance = 22.0
		cam_attr.dof_blur_far_transition = 8.0
		cam_attr.dof_blur_near_enabled = true
		cam_attr.dof_blur_near_distance = 5.5
		cam_attr.dof_blur_near_transition = 2.5
		cam_attr.dof_blur_amount = 0.08
		title_cam.attributes = cam_attr

	AudioManager.start_ambience("rain_loop")
	AudioManager.set_ambience_volume(-22.0)
	AudioManager.play_bgm("bgm_title", 0.9, false)
	if music_label != null:
		music_label.text = "♪ Tema: Chronicles of Valenfort"

	refresh_continue_button()

	for b: Button in [btn_continue, btn_new_game, btn_load, btn_options, btn_quit]:
		if b != null:
			b.mouse_entered.connect(func() -> void:
				if not b.disabled and b.visible:
					b.grab_focus()
			)
	if btn_continue != null:
		btn_continue.pressed.connect(_on_continue_pressed)
	if btn_new_game != null:
		btn_new_game.pressed.connect(_on_new_game_pressed)
	if btn_load != null:
		btn_load.pressed.connect(_on_load_pressed)
	if btn_options != null:
		btn_options.pressed.connect(_on_options_pressed)
	if btn_quit != null:
		btn_quit.pressed.connect(_on_quit_pressed)
	EventBus.global_menu_closed.connect(_on_global_submenu_closed)

	if ui_root != null:
		ui_root.modulate.a = 0.0
		var tw: Tween = create_tween()
		tw.tween_property(ui_root, "modulate:a", 1.0, 0.75).set_trans(Tween.TRANS_SINE)

	call_deferred("_grab_initial_focus")


func _exit_tree() -> void:
	GameManager.title_preview_mode = false


func _process(delta: float) -> void:
	if title_cam == null:
		return
	_orbit_time += delta
	var focus_pt: Vector3 = Vector3(sin(_orbit_time * 0.08) * 3.5, 1.5, -1.8)
	var cam_x: float = sin(_orbit_time * 0.11) * 7.5 + 1.5
	var cam_z: float = 11.2 + cos(_orbit_time * 0.09) * 1.8
	var cam_y: float = 5.6 + sin(_orbit_time * 0.13) * 0.45
	title_cam.global_position = Vector3(cam_x, cam_y, cam_z)
	title_cam.look_at(focus_pt, Vector3.UP)


func refresh_continue_button() -> void:
	_recent_slot = SaveManager.get_most_recent_slot()
	if btn_continue == null:
		return
	if _recent_slot > 0:
		var meta: Dictionary = SaveManager.get_slot_metadata(_recent_slot)
		var reg: String = str(meta.get("region_name", "Valenfort"))
		btn_continue.disabled = false
		btn_continue.text = "Continuar (Slot %d — %s)" % [_recent_slot, reg]
	else:
		btn_continue.disabled = true
		btn_continue.text = "Continuar (Nenhum Save)"


func _grab_initial_focus() -> void:
	if _recent_slot > 0 and btn_continue != null and not btn_continue.disabled:
		btn_continue.grab_focus()
	elif btn_new_game != null:
		btn_new_game.grab_focus()


func _on_continue_pressed() -> void:
	if _recent_slot > 0:
		SaveManager.load_game(_recent_slot)


func _on_new_game_pressed() -> void:
	SaveManager.start_new_game()


func _on_load_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	_waiting_submenu = true
	if menu_panel != null:
		menu_panel.visible = false
	EventBus.save_menu_requested.emit("load")


func _on_options_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	_waiting_submenu = true
	if menu_panel != null:
		menu_panel.visible = false
	EventBus.options_menu_requested.emit()


func _on_quit_pressed() -> void:
	AudioManager.play_sfx("ui_cancel")
	AudioManager.quit_game()


func _on_global_submenu_closed() -> void:
	if _waiting_submenu:
		_waiting_submenu = false
		GameManager.set_state(GameManager.GameState.TITLE)
		if menu_panel != null:
			menu_panel.visible = true
		refresh_continue_button()
		call_deferred("_grab_initial_focus")
