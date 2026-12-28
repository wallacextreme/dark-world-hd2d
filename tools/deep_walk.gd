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
	GameManager.pending_spawn_id="spawn_quay"
	tree.change_scene_to_file("res://scenes/world/AshPort.tscn")
	await loaded("ash_port",0)
	await walk("move_up",23.36)
	await passage("tidal_cistern",0)
	await walk("move_up",27)
	assert(hero.position.z > -6.0 and hero.position.z < -4.6)
	print("PASS locked")
	await walk("move_down",-hero.position.z)
	await wing(-1)
	await walk("move_down",22.15)
	await passage("ash_port",0)
	await walk("move_up",2.41)
	await passage("tidal_cistern",0)
	assert(GameManager.is_puzzle_solved("cistern_left"))
	assert(not GameManager.is_puzzle_solved("cistern_gate"))
	for obj in tree_nodes():
		if obj is LeverSwitch and obj.lever_id=="cistern_left":
			assert(not obj.is_interactable_available())
	print("PASS partial progress")
	await walk("move_up",18)
	await wing(1)
	assert(GameManager.is_puzzle_solved("cistern_gate"))
	await walk("move_up",18.96)
	assert(hero.position.z < -18)
	await walk("move_left",3.35)
	await loot()
	await walk("move_right",3.35)
	await walk("move_up",3)
	await passage("magitek_ruins",4.13)
	assert(not GameManager.is_puzzle_solved("ruins_lever_seal"))
	await walk("move_right",2.45)
	await passage("tidal_cistern",0)
	assert(hero.position.z < -17 and GameManager.get_region_chests_opened("tidal_cistern")==3)
	await walk("move_down",40.12)
	await passage("ash_port",0)
	print("PASS chests, return through shortcut, main seal untouched")
	AudioManager.quit_game()

func loot() -> void:
	var chest := GameManager.update_active_interactable(hero.global_position)
	assert(chest is TreasureChest)
	chest.interact()
	GameManager.popup_open=false
	await settle(10)

func wing(side: int) -> void:
	var toward := "move_left" if side < 0 else "move_right"
	var back := "move_right" if side < 0 else "move_left"
	await walk(toward,18.0)
	var lever := GameManager.update_active_interactable(hero.global_position)
	assert(lever is LeverSwitch)
	lever.interact()
	GameManager.popup_open=false
	await settle(8)
	await walk(toward,3.68)
	await walk("move_down",1.57)
	await loot()
	await walk("move_up",hero.position.z)
	await walk(back,absf(hero.position.x))
	print("PASS wing ",side)
