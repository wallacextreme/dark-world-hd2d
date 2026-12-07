extends Node3D

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run")


func _get_enemy_id() -> String:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--enemy-id="):
			return arg.substr(len("--enemy-id=")).strip_edges()
	return "observador"


func _run() -> void:
	for _i: int in range(4):
		await get_tree().process_frame

	var eid: String = _get_enemy_id()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))

	var bm: BestiaryMenu = SceneTransition.get_global_menu("BestiaryMenu") as BestiaryMenu
	if bm == null:
		push_error("[SINGLE_BESTIARY] BestiaryMenu missing")
		get_tree().quit(1)
		return

	var menu_layer: CanvasLayer = bm.get_parent() as CanvasLayer
	if menu_layer != null:
		menu_layer.visible = true

	GameManager.set_state(GameManager.GameState.EXPLORATION)
	await bm.open_menu(false)
	bm.set_studio_mode(true)
	bm.set_view_mode_3d(false)
	bm.select_enemy(eid)

	for st_name: String in ["idle", "windup", "attack_magic", "idle"]:
		bm.set_anim_state(st_name)
		await get_tree().process_frame
		await get_tree().process_frame

	var out_p: String = "res://tools/qa_screenshots/postproc_%s_bestiary_d3d12.png" % eid
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(out_p))
	print("[SINGLE_BESTIARY] Captured %s for %s" % [out_p, eid])

	bm.close_menu()
	if menu_layer != null:
		menu_layer.visible = false
	get_tree().quit(0)
