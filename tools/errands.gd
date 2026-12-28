extends Node

func _ready() -> void:
	call_deferred("verify")

func verify() -> void:
	GameManager.reset_for_new_game()
	QuestManager.deserialize({"q_side_forja":{"status":1,"flags":{"gear_ready":true}}})
	assert(QuestManager.get_status("q_side_forja")==QuestManager.Status.ACTIVE)
	var residents:Dictionary={}
	var caches:Dictionary={}
	for path in ["world/MainWorld","world/OutskirtsRoad","world/AshPort","world/GlacialPeak","interiors/GreenHouse","interiors/ClockHouse","interiors/CopperMill","interiors/GrainMill","interiors/WinterGarden","interiors/WeaverHouse","interiors/SnowInn","interiors/InteriorInn","interiors/InteriorLibrary","interiors/PilotHouse","dungeon/Cistern","dungeon/BellGrotto","world/MagitekRuins","terro/TerroSanctuary"]:
		var scene:Node=load("res://scenes/"+path+".tscn").instantiate()
		add_child(scene)
		await get_tree().process_frame
		for actor in scene.find_children("*","NPC",true,false):
			if not actor.resident_id.is_empty():
				residents[actor.get_npc_key()]=actor.npc_name
		for chest in scene.find_children("*","TreasureChest",true,false):
			caches[chest.chest_id]=true
		scene.queue_free()
		await get_tree().process_frame
	print("Residents ",residents.keys()," chests ",caches.keys())
	var npc:=preload("res://scenes/characters/NPC.tscn").instantiate() as NPC
	add_child(npc)
	GameManager.mark_chest_opened("fair_garden")
	for id in QuestManager.JOBS:
		var q:=QuestManager.get_quest(id)
		assert(residents.has(q.giver_key),id)
		npc.resident_id=q.giver_key
		npc.npc_name=q.giver
		assert(QuestManager.get_npc_marker_type(q.giver_key)=="!")
		var entry:Dictionary=npc.conversation(q.giver_key).back()
		assert(entry.choices.size()==2)
		entry.choices[0].callback.call()
		for target in q.targets:
			match q.kind:
				"talk":
					var key:=QuestManager.resident_key(target)
					assert(residents.has(key))
					assert(not QuestManager.report_line(key).is_empty())
					if target in ["Alba","Nélio"]:
						npc.interaction_type="inn"
						npc.inn_cost=9999999
						var response:Dictionary=npc.conversation(key).back()
						response.choices[0].callback.call()
						assert(QuestManager.report_line(key).is_empty())
						npc.interaction_type="dialogue"
					EventBus.dialogue_finished.emit(key)
					EventBus.dialogue_finished.emit(key)
				"battle":
					GameManager.current_region_id="ash_port"
					var step:int=q.step
					EventBus.battle_finished.emit(true)
					GameManager.current_region_id=q.region
					EventBus.battle_finished.emit(false)
					assert(q.step==step)
					EventBus.battle_finished.emit(true)
				"chest":
					assert(caches.has(target))
					GameManager.mark_chest_opened(target)
			QuestManager.deserialize(JSON.parse_string(JSON.stringify(QuestManager.serialize())))
			q=QuestManager.get_quest(id)
		assert(QuestManager.get_npc_marker_type(q.giver_key)=="?")
		var money:=GameManager.gold
		var xp:=GameManager.party_exp
		var n:=GameManager.inventory.size()
		entry=npc.conversation(q.giver_key).back()
		entry.choices[0].callback.call()
		assert(QuestManager.complete_quest(id).is_empty())
		assert(GameManager.gold==money+q.reward_gold and GameManager.party_exp==xp+q.reward_exp)
		assert(GameManager.inventory.size()==n+1+int(q.has("supply")))
		var item:EquipmentData=GameManager.inventory[n]
		if q.has("supply"):
			var supply:EquipmentData=GameManager.inventory.back()
			assert(supply.id==q.supply and supply.slot==EquipmentData.Slot.SUPPLY)
			var hero:CharacterData=GameManager.party[0]
			GameManager.restore_party_full()
			GameManager.set_state(GameManager.GameState.MENU)
			assert(not GameManager.equip_item(hero.id,supply))
			assert(not GameManager.use_supply(hero,supply))
			GameManager.set_hero_hp(hero,1)
			GameManager.set_hero_mp(hero,0)
			assert(GameManager.use_supply(hero,supply))
			assert(not GameManager.use_supply(hero,supply))
			assert(GameManager.get_hero_hp(hero)==mini(hero.max_hp,1+supply.restore_hp))
			assert(GameManager.get_hero_mp(hero)==mini(hero.max_mp,supply.restore_mp))
			GameManager.set_state(GameManager.GameState.EXPLORATION)
		assert(item.id==q.reward_item_id and GameManager.equip_item(GameManager.party[0].id,item))
		print("PASS ",id," ",item.id)
	QuestManager.deserialize(JSON.parse_string(JSON.stringify(QuestManager.serialize())))
	for qid in QuestManager.JOBS:
		assert(QuestManager.get_status(qid)==QuestManager.Status.COMPLETED)
		assert(QuestManager.complete_quest(qid).is_empty())
	print("PASS all jobs")
	QuestManager.reset_for_new_game()
	npc.npc_name="Bento"
	npc.resident_id=QuestManager.resident_key("Bento")
	var box:=SceneTransition.get_dialogue_box()
	for choice in [1,0]:
		npc.interact_dialogue()
		box.call("_finish_typing")
		box.call("advance_or_finish")
		box.call("select_choice_qa",choice)
		await get_tree().process_frame
		assert(QuestManager.get_status("q_side_caldeira")== (QuestManager.Status.ACTIVE if choice==0 else QuestManager.Status.AVAILABLE))
	npc.resident_id=QuestManager.resident_key("Alba")
	npc.npc_name="Alba"
	npc.interaction_type="inn"
	npc.interact_dialogue()
	box.call("_finish_typing")
	box.call("advance_or_finish")
	box.call("select_choice_qa",1)
	await get_tree().process_frame
	assert(QuestManager.get_status("q_side_caldeira")==QuestManager.Status.READY_TO_TURN_IN)
	print("PASS actual dialogue choices")
	QuestManager.accept_quest("q_side_horarios")
	QuestManager.accept_quest("q_side_reparo")
	var reply:=QuestManager.report_line(QuestManager.resident_key("Baltasar"))
	assert(reply.contains("Ivo") and reply.contains("feira"))
	EventBus.dialogue_finished.emit(QuestManager.resident_key("Baltasar"))
	for id in ["q_side_horarios","q_side_reparo"]:
		assert(QuestManager.get_quest(id).step==1)
	QuestManager.accept_quest("q_side_cadernos")
	assert(not QuestManager.complete_quest("q_side_cadernos").is_empty())
	var menu:=preload("res://ui/EquipmentMenu.tscn").instantiate() as EquipmentMenu
	add_child(menu)
	GameManager.restore_party_full()
	var partner:=GameManager.party[1]
	GameManager.set_hero_hp(partner,1)
	menu.open_menu()
	await get_tree().process_frame
	menu.hero_list.get_child(1).emit_signal("pressed")
	await get_tree().process_frame
	var dose:=menu.item_list.get_child(-1) as Button
	assert(dose.text.contains("Caldo da Serra"))
	dose.emit_signal("pressed")
	await get_tree().process_frame
	assert(GameManager.get_hero_hp(partner)==mini(partner.max_hp,86))
	menu.close_menu()
	print("PASS shared contacts and inventory UI")
	if OS.get_user_data_dir().contains("/.godot/qa_userdata/") and not FileAccess.file_exists(SaveManager.get_slot_path(3)) and not FileAccess.file_exists(SaveManager.get_backup_path(3)) and not FileAccess.file_exists(SaveManager.get_temp_path(3)):
		QuestManager.accept_quest("q_side_eco")
		GameManager.current_region_id="bell_grotto"
		EventBus.battle_finished.emit(true)
		GameManager.current_region_id="valenfort_village"
		QuestManager.accept_quest("q_side_regata")
		assert(not QuestManager.complete_quest("q_side_regata").is_empty())
		var tree:=get_tree()
		tree.current_scene=null
		assert(SaveManager.save_game(3))
		# Keep this test node alive while the loaded scene fades in.
		QuestManager.reset_for_new_game()
		GameManager.inventory.clear()
		assert(SaveManager.load_game(3))
		assert(QuestManager.get_quest("q_side_eco").step==1)
		assert(QuestManager.get_status("q_side_regata")==QuestManager.Status.COMPLETED)
		assert(GameManager.inventory.has(GameManager.load_item_by_id("agulha_mare")))
		assert(GameManager.inventory.has(GameManager.load_item_by_id("cha_azul")))
		assert(not GameManager.inventory.has(GameManager.load_item_by_id("caldo_serra")))
		SaveManager.delete_slot(3)
		for frame in 180: await tree.process_frame
		assert(tree.current_scene.scene_file_path=="res://scenes/world/MainWorld.tscn")
		assert(GameManager.current_state==GameManager.GameState.EXPLORATION)
		print("PASS isolated save and reload")
	AudioManager.quit_game()

