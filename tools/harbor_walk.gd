extends Node

var hero: Player

func _ready() -> void:
	# Keep the test harness alive while SceneTransition replaces the active scene.
	call_deferred("run")

func settle(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func loaded(id: String, x: float) -> void:
	await settle(60)
	assert(GameManager.current_region_id==id)
	hero=get_tree().current_scene.get_node("Player")
	assert(absf(hero.global_position.x-x)<.2)
	assert(hero.is_on_floor())
	if id == "ash_port":
		assert(not hero.random_encounters_enabled)
	hero.random_encounters_enabled=false
	for obj in tree_nodes():
		if obj is NPC and not obj.resident_id.is_empty():
			var lines: Array = obj._build_dialogue_lines(obj.get_npc_key())
			assert(lines.size()==1 and lines[0]["text"]==obj.dialogue_text)
			if obj.interaction_type == "inn":
				assert(lines[0]["choices"][0]["callback"].is_valid())
	print("Spawn ",id," ",hero.position)

func tree_nodes() -> Array[Node]:
	return get_tree().current_scene.get_node("Interactables").get_children()

func walk(action: String, distance: float) -> void:
	Input.action_press(action)
	await settle(roundi(distance/4.6*60.0))
	Input.action_release(action)
	await settle(15)
	print("Walk ",hero.position)
	assert(hero.is_on_floor())

func passage(id: String,x: float) -> void:
	var door := GameManager.update_active_interactable(hero.global_position)
	assert(door is DoorPortal)
	door.interact()
	await loaded(id,x)

func run() -> void:
	var tree := get_tree()
	tree.current_scene=null
	GameManager.reset_for_new_game()
	GameManager.ultra_graphics=false
	GameManager.set_state(GameManager.GameState.EXPLORATION)
	GameManager.pending_spawn_id="spawn_port"
	tree.change_scene_to_file("res://scenes/world/MainWorld.tscn")
	await loaded("valenfort_village",41)
	await walk("move_left",16)
	assert(hero.position.x < 26)
	await walk("move_right",19.3)
	await passage("ash_port",-18)
	await walk("move_right",4)
	await walk("move_up",14.8)
	assert(hero.position.z < -10.65 and hero.position.z > -12.8)
	var chest := GameManager.update_active_interactable(hero.global_position)
	assert(chest is TreasureChest)
	chest.interact()
	assert(GameManager.is_chest_opened("ash_west"))
	GameManager.popup_open=false
	await walk("move_left",3)
	assert(hero.position.x > -16)
	await walk("move_down",-hero.position.z)
	await walk("move_right",21.51-hero.position.x)
	await passage("outskirts_road",30)
	await walk("move_left",14.5)
	assert(hero.position.x < 17.5)
	await walk("move_right",18)
	await passage("ash_port",18)
	for obj in tree.current_scene.get_node("Interactables").get_children():
		if obj is TreasureChest and obj.chest_id=="ash_west":
			assert(not obj.is_interactable_available())
			print("PASS chest persists")
	await walk("move_left",39.5)
	await passage("valenfort_village",41)
	print("PASS four crossings, road, market and pier")
	var port: Dictionary = WorldMap.REGIONS[2]
	assert(port.id=="ash_port" and port.unlocked)
	SceneTransition.transition_to(port.scene,port.spawn)
	await loaded("ash_port",0)
	await walk("move_up",16.1)
	assert(hero.position.z < -13.0 and hero.position.z > -15.5)
	await walk("move_down",-hero.position.z)
	await walk("move_right",14)
	await walk("move_up",14)
	assert(hero.position.z < -10.6)
	var east := GameManager.update_active_interactable(hero.global_position)
	assert(east is TreasureChest)
	east.interact()
	assert(GameManager.get_region_chests_opened("ash_port")==2)
	print("PASS residents, map destination, all piers and both chests")
	queue_free()
	tree.quit()
