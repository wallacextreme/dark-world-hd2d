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

func visit(key: String, region: String, street_x: float, street_z: float) -> void:
	var door := GameManager.update_active_interactable(hero.global_position)
	assert(door is DoorPortal and door.target_scene.ends_with(key+".tscn"))
	door.interact()
	await loaded(region,-3.2)
	assert(get_tree().current_scene.name==key)
	assert(not hero.random_encounters_enabled)
	await walk("move_right",6.92)
	assert(hero.position.x > 3.6)
	var chest := GameManager.update_active_interactable(hero.global_position)
	assert(chest is TreasureChest)
	chest.interact()
	assert(GameManager.is_chest_opened("cabinet_"+key))
	GameManager.popup_open=false
	await walk("move_left",8.1)
	var out := GameManager.update_active_interactable(hero.global_position)
	assert(out is DoorPortal)
	out.interact()
	await loaded(region,street_x)
	assert(absf(hero.position.z-street_z)<.1)
	print("PASS round trip ",key)

func run() -> void:
	var tree := get_tree()
	tree.current_scene=null
	GameManager.reset_for_new_game()
	GameManager.ultra_graphics=false
	GameManager.set_state(GameManager.GameState.EXPLORATION)
	GameManager.pending_spawn_id="spawn_quay"
	tree.change_scene_to_file("res://scenes/world/AshPort.tscn")
	await loaded("ash_port",0)
	await walk("move_up",20)
	assert(hero.position.z < -18.4)
	await walk("move_left",9)
	await walk("move_up",3.94)
	await visit("PilotHouse","ash_port",-9,-21.58)
	await walk("move_down",3.18)
	await walk("move_right",18)
	await walk("move_up",4.1)
	await visit("WeaverHouse","ash_port",9,-21.58)
	await walk("move_down",3.18)
	await walk("move_left",9)
	await walk("move_down",18)
	assert(hero.position.z > -1)
	print("PASS bridge")
	GameManager.pending_world_pos=Vector3(-21,.06,0)
	GameManager.has_pending_world_pos=true
	SceneTransition.transition_to("res://scenes/world/MainWorld.tscn","")
	await loaded("valenfort_village",-21)
	await walk("move_left",9)
	await walk("move_up",3.65)
	await visit("GreenHouse","valenfort_village",-30,-2.66)
	await walk("move_down",11.2)
	await walk("move_left",12)
	await walk("move_up",12.32)
	await visit("ClockHouse","valenfort_village",-42,-2.66)
	await walk("move_down",2.7)
	await walk("move_right",21)
	assert(hero.position.x > -22)
	print("PASS west loop")
	tree.quit()
