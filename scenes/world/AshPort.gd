extends "res://scenes/world/OutskirtsRoad.gd"

func _ready() -> void:
	GameManager.current_region_id = "ash_port"
	player.random_encounters_enabled = false
	_materials = DioramaMaterials.new()
	preload("res://scripts/world/HarborRoutes.gd").new(world_geo).port(interactables,_materials.mat_interior_flagstone)
	preload("res://scripts/world/Filigree.gd").new(world_geo).waterfront()
	preload("res://scripts/world/ShopStreets.gd").new(world_geo).north(interactables,_materials.mat_interior_flagstone)
	preload("res://scripts/world/Tideworks.gd").new(world_geo).entrance(interactables,true)
	preload("res://scripts/world/Alpine.gd").new(world_geo).passage(interactables,true)
	_materials.apply_recursive(interactables)
	if GameManager.pending_spawn_id.is_empty():
		GameManager.pending_spawn_id = "spawn_quay"
	_place_player_at_spawn()
	hd2d_camera.set_follow_target(player)
	debug_overlay.bind_world(self,player)
	battle_manager.setup_references(self,hd2d_camera,player,battle_arena,battle_hud,ui_layer)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("village_night")
	if TimeOfDayManager.current_period != TimeOfDayManager.Period.NIGHT:
		TimeOfDayManager.apply_to_scene(self,true)
	AudioManager.start_ambience("rain_loop")
	AudioManager.set_ambience_volume(-16.0)
	AudioManager.play_bgm("bgm_village",.9,true)
