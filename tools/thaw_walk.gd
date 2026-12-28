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
	GameManager.pending_world_pos=Vector3(-44,.06,0)
	GameManager.has_pending_world_pos=true
	tree.change_scene_to_file("res://scenes/world/MainWorld.tscn")
	await loaded("valenfort_village",-44)
	await walk("move_left",3.3)
	await passage("glacial_peak",22)
	await walk("move_left",10)
	await visit(12,"StarHall")
	await walk("move_left",24)
	await visit(-12,"SnowInn")
	await walk("move_left",13.2)
	await passage("ash_port",-14.23)
	await walk("move_left",3.21)
	await passage("glacial_peak",-22)
	await walk("move_right",22)
	await walk("move_down",25)
	await walk("move_left",19.7)
	await walk("move_down",3.25)
	await check_chest("mill_yarn")
	await walk("move_up",3.25)
	await walk("move_right",39.1)
	await walk("move_up",2.46)
	await check_chest("mill_glass")
	await walk("move_down",2.46)
	await walk("move_left",19.4)
	await walk("move_up",25)
	print("PASS mills")
	await walk("move_up",5.12)
	await passage("bell_grotto",0)
	await walk("move_up",1.26)
	await ring(0)
	assert(not GameManager.is_puzzle_solved("glacier_chord"))
	await walk("move_down",1.26)
	await walk("move_left",12)
	await walk("move_up",6)
	await walk("move_left",23.34)
	await check_chest("roots_spring")
	await walk("move_up",15.19)
	await walk("move_right",5.35)
	await check_chest("roots_choir")
	await walk("move_down",3.19)
	await walk("move_right",19.92)
	await walk("move_down",6)
	await walk("move_left",1.96)
	print("PASS garden")
	await walk("move_up",.93)
	await ring(1)
	await walk("move_down",12.93)
	await walk("move_right",12)
	await walk("move_up",1.32)
	await ring(2)
	await walk("move_down",1.32)
	await walk("move_right",12)
	await walk("move_up",12.99)
	await ring(3)
	assert(GameManager.is_puzzle_solved("glacier_chord"))
	await walk("move_right",2.03)
	await walk("move_up",11.03)
	await walk("move_left",14)
	await walk("move_up",8.6)
	assert(hero.position.z < -19.9)
	var chest := GameManager.update_active_interactable(hero.position)
	assert(chest is TreasureChest)
	chest.interact()
	GameManager.popup_open=false
	print("PASS vault")
	await walk("move_down",8.47)
	await walk("move_left",10.15)
	await walk("move_down",23.91)
	await walk("move_right",10.15)
	await walk("move_down",2.85)
	await passage("glacial_peak",0)
	await walk("move_up",1.76)
	await passage("bell_grotto",0)
	assert(tree.current_scene.progress==3)
	print("PASS solved on re-entry")
	await walk("move_down",2.92)
	await passage("glacial_peak",0)
	await walk("move_down",3.6)
	await walk("move_right",25.21)
	await passage("valenfort_village",-44.06)
	var region: Dictionary = WorldMap.REGIONS[5]
	assert(region.id=="glacial_peak" and region.unlocked)
	SceneTransition.transition_to(region.scene,region.spawn)
	await loaded("glacial_peak",0)
	print("PASS Valenfort return and map")
	tree.quit()

func ring(expected: int) -> void:
	var bell := GameManager.update_active_interactable(hero.position)
	assert(bell!=null and bell.has_signal("struck"))
	bell.interact()
	GameManager.popup_open=false
	await settle(6)
	assert(get_tree().current_scene.progress==expected)
	print("PASS note ",expected)

func visit(x: float, room: String) -> void:
	await walk("move_up",4.92)
	await passage("glacial_peak",-3.2)
	assert(get_tree().current_scene.name==room)
	await walk("move_right",6.86)
	assert(GameManager.update_active_interactable(hero.position) is TreasureChest)
	await walk("move_left",8)
	await passage("glacial_peak",x)
	await walk("move_down",3.6)
	print("PASS ",room)

func check_chest(id: String) -> void:
	var chest := GameManager.update_active_interactable(hero.position)
	assert(chest is TreasureChest and chest.chest_id==id)
	print("PASS ",id)
