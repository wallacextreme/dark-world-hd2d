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
	GameManager.pending_world_pos=Vector3(-10,.06,25)
	GameManager.has_pending_world_pos=true
	tree.change_scene_to_file("res://scenes/world/GlacialPeak.tscn")
	await loaded("glacial_peak",-10)
	await workshop(-10,"GrainMill")
	await walk("move_right",20)
	await workshop(10,"CopperMill")
	await walk("move_right",7)
	await workshop(17,"WinterGarden")
	await walk("move_left",37)
	await climb("mill_belfry")
	await walk("move_right",20)
	await walk("move_up",30.1)
	await passage("bell_grotto",0)
	await walk("move_left",12)
	await walk("move_up",6)
	await walk("move_left",24)
	await walk("move_up",6)
	await walk("move_left",1.4)
	await climb("roots_planet")
	print("PASS complete")
	AudioManager.quit_game()

func climb(id: String) -> void:
	await walk("move_left",5)
	assert(hero.position.y>.45 and hero.position.y<1.1)
	await walk("move_left",9.16)
	assert(hero.position.y>1.4)
	await walk("move_up",2.76)
	await check_chest(id)
	await walk("move_down",2.76)
	await walk("move_right",14.16)
	assert(absf(hero.position.y)<.1)
	print("PASS stairs ",id)

func workshop(x: float,room: String) -> void:
	await walk("move_up",3.72)
	await passage("glacial_peak",-3.2)
	assert(get_tree().current_scene.name==room)
	await walk("move_right",6.86)
	await check_chest("loft_"+room)
	await walk("move_left",8)
	await passage("glacial_peak",x)
	assert(absf(hero.position.z-23.4)<.1)
	await walk("move_down",1.6)
	print("PASS ",room)

func check_chest(id: String) -> void:
	var chest := GameManager.update_active_interactable(hero.position)
	assert(chest is TreasureChest and chest.chest_id==id)
	print("PASS ",id)
