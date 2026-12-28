extends Node

func _ready() -> void:
	call_deferred("verify")

func settle(count:int) -> void:
	for frame in count: await get_tree().process_frame

func verify() -> void:
	GameManager.reset_for_new_game()
	GameManager.ultra_graphics=false
	GameManager.set_state(GameManager.GameState.EXPLORATION)
	QuestManager.deserialize({"q_side_forja":{"status":1}})
	QuestManager.accept_quest("q_hunt_casco")
	assert(QuestManager.get_status("q_hunt_casco")==QuestManager.Status.LOCKED)
	var town:Node=load("res://scenes/world/MainWorld.tscn").instantiate()
	add_child(town)
	await settle(5)
	var npc:NPC
	for actor in town.find_children("*","NPC",true,false):
		if actor.resident_id==QuestManager.MASTER: npc=actor
	assert(npc!=null)
	assert(GameManager.update_active_interactable(npc.global_position+Vector3(0,0,.8))==npc)
	npc.reparent(self)
	npc.position=Vector3(100,0,100)
	town.queue_free()
	await settle(3)
	var paths:Dictionary={"outskirts_road":"world/OutskirtsRoad","tidal_cistern":"dungeon/Cistern","magitek_ruins":"world/MagitekRuins","bell_grotto":"dungeon/BellGrotto"}
	var bosses:=GameManager.defeated_bosses.duplicate()
	var last_gold:=0
	var last_exp:=0
	for id in QuestManager.HUNTS:
		var q:=QuestManager.current_hunt()
		assert(q.id==id)
		var initial_gold:=GameManager.gold
		var initial_exp:=GameManager.party_exp
		var entry:Dictionary=npc.conversation(npc.resident_id).back()
		entry.choices[0].callback.call()
		QuestManager.deserialize(JSON.parse_string(JSON.stringify(QuestManager.serialize())))
		q=QuestManager.current_hunt()
		assert(q.status==QuestManager.Status.ACTIVE)
		GameManager.pending_world_pos=Vector3(q.x,.06,q.z+.96)
		GameManager.has_pending_world_pos=true
		var world:Node=load("res://scenes/"+paths[q.region]+".tscn").instantiate()
		add_child(world)
		world.player.random_encounters_enabled=false
		await settle(6)
		var target:=world.get_node("Interactables/HuntTarget")
		var bm:BattleManager=world.battle_manager
		assert(target.enemy.sprite_key==q.enemy)
		var base:=AssetManifest.load_sprite_texture(q.enemy)
		assert(base!=null and target.sprite.texture==base)
		for tex in [base,AssetManifest.load_normal_texture(q.enemy),AssetManifest.load_emissive_texture(q.enemy)]:
			assert(tex!=null and tex.get_width()==512 and tex.get_height()==896)
		assert(BestiaryManager.get_enemy_data(q.enemy).sprite_key==q.enemy)
		var source:=Image.new()
		assert(source.load_png_from_buffer(FileAccess.get_file_as_bytes(AssetManifest.get_entry(q.enemy).path))==OK)
		var imported:=base.get_image()
		assert(imported!=null)
		for y in range(0,896,3):
			for x in range(0,512,3):
				var pixel:=source.get_pixel(x,y)
				if pixel.a==1.: assert(pixel.is_equal_approx(imported.get_pixel(x,y)))
		var total_gold:int=q.reward_gold+target.enemy.gold_reward
		var total_exp:int=q.reward_exp+target.enemy.exp_reward
		assert(total_gold>last_gold and total_exp>last_exp)
		last_gold=total_gold
		last_exp=total_exp
		print(id," ",world.player.global_position," ",target.global_position)
		assert(GameManager.update_active_interactable(world.player.global_position)==target)
		QuestManager.hunt_victory("other")
		EventBus.battle_finished.emit(true)
		assert(q.status==QuestManager.Status.ACTIVE)
		# Keep the turn clock paused while simulating defeat and victory.
		bm.set_process(false)
		target.interact()
		await settle(56)
		assert(bm.enemies.size()==1 and bm.enemies[0].enemy_data.id==q.enemy)
		var actor:=bm.enemies[0]
		var states:=["idle","move","windup","attack_phys","attack_magic","hit","death"]
		for row in states.size():
			actor.play_anim(states[row])
			assert(actor._cached_row_idx==row)
		actor.play_anim("idle")
		if q.rank=="E":
			bm._handle_defeat()
			bm._on_retry_requested()
			await settle(56)
			assert(bm.enemies[0].enemy_data.id==q.enemy)
			bm._handle_defeat()
			bm._on_lobby_requested()
			await settle(58)
			assert(target.visible and q.status==QuestManager.Status.ACTIVE)
			target.interact()
			await settle(56)
			print("PASS retry and retreat")
		bm.enemies[0].current_hp=1
		await bm._check_boss_phase2_trigger(bm.enemies[0])
		assert(bm.enemies[0].boss_phase==2)
		bm.enemies[0].is_dead=true
		bm.enemies[0].current_hp=0
		bm._check_battle_end()
		await settle(3)
		GameManager.popup_open=false
		await settle(58)
		assert(q.status==QuestManager.Status.READY_TO_TURN_IN and not target.visible)
		assert(GameManager.defeated_bosses==bosses and GameManager.get_arena_cleared_count()==0)
		world.queue_free()
		await settle(3)
		QuestManager.deserialize(JSON.parse_string(JSON.stringify(QuestManager.serialize())))
		var money:=GameManager.gold
		var xp:=GameManager.party_exp
		var n:=GameManager.inventory.size()
		entry=npc.conversation(npc.resident_id).back()
		entry.choices[0].callback.call()
		assert(QuestManager.complete_quest(id).is_empty())
		assert(GameManager.gold==money+q.reward_gold and GameManager.party_exp==xp+q.reward_exp)
		assert(GameManager.inventory.size()==n+1)
		assert(QuestManager.hunt_rank()==q.promotion)
		assert(GameManager.gold==initial_gold+total_gold)
		assert(GameManager.party_exp==initial_exp+total_exp)
		print("REWARD ",q.rank," ",total_gold," ",total_exp)
		print("PASS ",id," -> ",q.promotion)
	assert(QuestManager.current_hunt().is_empty())
	if OS.get_user_data_dir().contains("/.godot/qa_userdata/") and not FileAccess.file_exists(SaveManager.get_slot_path(3)) and not FileAccess.file_exists(SaveManager.get_backup_path(3)) and not FileAccess.file_exists(SaveManager.get_temp_path(3)):
		GameManager.current_region_id="valenfort_village"
		var tree:=get_tree()
		tree.current_scene=null
		assert(SaveManager.save_game(3))
		QuestManager.reset_for_new_game()
		GameManager.inventory.clear()
		assert(SaveManager.load_game(3))
		assert(QuestManager.hunt_rank()=="Lenda")
		for contract in QuestManager.HUNTS.values():
			assert(GameManager.inventory.has(GameManager.load_item_by_id(contract.reward_item_id)))
		SaveManager.delete_slot(3)
		await settle(180)
		print("PASS Lenda and all trophies after save and reload")
	AudioManager.quit_game()
