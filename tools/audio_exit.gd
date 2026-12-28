extends Node

func _ready() -> void:
	AudioManager.start_ambience()
	AudioManager.play_bgm("bgm_village")
	await get_tree().process_frame
	AudioManager.play_bgm("bgm_ruins")
	AudioManager.play_sfx("ui_confirm")
	await get_tree().process_frame
	print("Exit while crossfading")
	if OS.get_cmdline_user_args().has("direct"):
		get_tree().quit()
	elif OS.get_cmdline_user_args().has("window"):
		AudioManager.notification(NOTIFICATION_WM_CLOSE_REQUEST)
	else:
		AudioManager.quit_game()

