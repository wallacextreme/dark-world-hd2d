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
	await walk("move_right",26)
	assert(hero.position.x>-34.25)
	print("PASS dyers, return and crossing")
	await enter("world/MainWorld","valenfort_village",-.8,2.8)
	await walk("move_left",3.92)
	await walk("move_up",5.2)
	assert(hero.position.z < -1.5)
	await walk("move_down",5.2)
	await walk("move_right",7.02)
	assert(hero.position.x>1.7)
	print("PASS fountain")
	await enter("world/AshPort","ash_port",0,1.4)
	await walk("move_up",14.7)
	assert(hero.position.z < -12.7)
	await walk("move_down",13.3)
	await walk("move_left",9)
	assert(hero.position.x < -8.5)
	print("PASS pier and market")
	tree.quit()

func enter(scene: String,id: String,x: float,z: float) -> void:
	GameManager.pending_world_pos=Vector3(x,1.56 if x==-34 else .06,z)
	GameManager.has_pending_world_pos=true
	get_tree().change_scene_to_file("res://scenes/"+scene+".tscn")
	await loaded(id,x)

func check_chest(id: String) -> void:
	var chest := GameManager.update_active_interactable(hero.position)
	assert(chest is TreasureChest and chest.chest_id==id)
	print("PASS ",id)
