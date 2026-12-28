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
	await enter("world/GlacialPeak","glacial_peak",-34,25)
	await walk("move_left",26)
	await walk("move_up",3.64)
	await passage("glacial_peak",-3.2)
	assert(tree.current_scene.name=="DyeHouse")
	await walk("move_right",6.86)
	await check_chest("loft_DyeHouse")
	await walk("move_left",8)
	await passage("glacial_peak",-60)
	await walk("move_down",2.6)
	await walk("move_left",10)
	await walk("move_down",3.87)
	await check_chest("arcade_silk")
	await walk("move_up",3.87)
	await walk("move_right",19.85)
	await walk("move_down",3.87)
	await check_chest("arcade_loom")
	await walk("move_up",3.87)
	await walk("move_right",16.14)
	assert(absf(hero.position.x+34)<.3)
	print("PASS street round trip")
	await enter("dungeon/BellGrotto","bell_grotto",-50,0)
	await walk("move_left",26)
	await walk("move_up",9.16)
	assert(hero.position.z > -8 and hero.position.z < -7)
	print("PASS locked")
	await walk("move_down",2.77-hero.position.z)
	await walk("move_right",7.6)
	tree.current_scene.get_node("UILayer/NotificationPopup").close_popup()
	assert(tree.current_scene.lit==[false,true])
	assert(not GameManager.is_puzzle_solved("cloister_stars"))
	await walk("move_left",15.2)
	tree.current_scene.get_node("UILayer/NotificationPopup").close_popup()
	assert(GameManager.is_puzzle_solved("cloister_stars"))
	await walk("move_right",-76.-hero.position.x)
	await walk("move_up",15.86)
	await check_chest("arcade_moon")
	await walk("move_down",13.09)
	await walk("move_right",26)
	assert(absf(hero.position.x+50)<.33)
	print("PASS moon round trip")
	await enter("dungeon/BellGrotto","bell_grotto",-76,-5)
	assert(not tree.current_scene.world_geo.has_node("LunarLock"))
	await walk("move_up",8)
	await check_chest("arcade_moon")
	print("PASS reopened")
	tree.quit()

func enter(scene: String,id: String,x: float,z: float) -> void:
	GameManager.pending_world_pos=Vector3(x,1.56,z)
	GameManager.has_pending_world_pos=true
	get_tree().change_scene_to_file("res://scenes/"+scene+".tscn")
	await loaded(id,x)

func check_chest(id: String) -> void:
	var chest := GameManager.update_active_interactable(hero.position)
	assert(chest is TreasureChest and chest.chest_id==id)
	print("PASS ",id)
