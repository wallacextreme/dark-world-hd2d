extends Node

func _ready() -> void:
	call_deferred("capture")

func shot(label: String, frames: int) -> void:
	for i in frames:
		if i % 5 == 0:
			print(label, i)
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var path := "res://tools/qa_screenshots/" + OS.get_cmdline_user_args()[0] + "_" + label + ".png"
	print(path, " ", get_viewport().get_texture().get_image().save_png(path))

func capture() -> void:
	GameManager.reset_for_new_game()
	seed(42)
	var world := preload("res://scenes/world/MainWorld.tscn").instantiate()
	add_child(world)
	print("World ready")
	world.set_quality_preset(true)
	await shot("vila", 40)
	seed(45)
	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	await shot("combate", 35)
	world.set_quality_preset(false)
	await shot("leve", 6)
	get_tree().quit()

