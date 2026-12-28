extends "res://scenes/world/OutskirtsRoad.gd"

func _ready() -> void:
	GameManager.current_region_id="glacial_peak"
	player.random_encounters_enabled=false
	_materials=DioramaMaterials.new()
	var landscape := preload("res://scripts/world/Alpine.gd").new(world_geo)
	landscape.climate(_materials,false)
	landscape.village_peak(interactables)
	preload("res://scripts/world/Filigree.gd").new(world_geo).arcade()
	if GameManager.pending_spawn_id.is_empty():
		GameManager.pending_spawn_id="square"
	_place_player_at_spawn()
	hd2d_camera.set_follow_target(player)
	debug_overlay.bind_world(self,player)
	battle_manager.setup_references(self,hd2d_camera,player,battle_arena,battle_hud,ui_layer)
	preload("res://scripts/world/Relief.gd").apply(world_geo)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("village_night")
	AudioManager.start_ambience("rain_loop")
	AudioManager.set_ambience_volume(-32.0)
	AudioManager.play_bgm("bgm_village",.9,true)
