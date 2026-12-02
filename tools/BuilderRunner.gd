extends Node


func _ready() -> void:
	var target: String = "all"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--build="):
			target = arg.replace("--build=", "")

	if target == "stage3" or target == "all":
		var b3: Variant = load("res://tools/build_stage3_scenes.gd").new()
		b3.call("run")
	if target == "stage4" or target == "all_4":
		var b4: Variant = load("res://tools/build_stage4_scenes.gd").new()
		b4.call("run")
	if target == "sprint3":
		var bs3: Variant = load("res://tools/build_sprint3_scenes.gd").new()
		bs3.call("run")
	if target == "sprint4":
		var b4s: Variant = load("res://tools/build_stage4_scenes.gd").new()
		b4s.call("run")
		var bs4: Variant = load("res://tools/build_sprint4_scenes.gd").new()
		bs4.call("run")
	if target == "ruins":
		var bs4_only: Variant = load("res://tools/build_sprint4_scenes.gd").new()
		bs4_only.call("run")
	if target == "sprint6":
		var bs6: Variant = load("res://tools/build_sprint6_scenes.gd").new()
		bs6.call("run")
	if target == "colosseum":
		var bc: Variant = load("res://tools/build_colosseum_scene.gd").new()
		bc.call("run")
	if target == "terro_sanctuary" or target == "terro_all":
		var bts: Variant = load("res://tools/build_terro_sanctuary.gd").new()
		bts.call("run")
	if target == "terro_floor" or target == "terro_all":
		var btf: Variant = load("res://tools/build_terro_floor_scene.gd").new()
		btf.call("run")
	if target == "terro_resources" or target == "terro_all":
		var btr: Variant = load("res://tools/build_terro_300_resources.gd")
		btr.call("build")
	if target == "enemy_attacks":
		var bea: Variant = load("res://tools/populate_enemy_attacks.gd")
		bea.call("build")
	if target == "main_world" or target == "all" or target == "all_4" or target == "sprint3":
		var bw: Variant = load("res://tools/build_main_world.gd").new()
		bw.call("run")

	get_tree().quit(0)
