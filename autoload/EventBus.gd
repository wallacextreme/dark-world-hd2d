extends Node

signal battle_requested
signal battle_finished(victory: bool)
signal equipment_changed(character_id: String)
signal notification_requested(title: String, message: String)
signal damage_dealt(target: Node3D, amount: int, is_weak: bool, is_heal: bool)
signal enemy_broken(enemy: Node3D)
signal limit_ready(hero: Node3D)
signal state_changed(new_state: int)
signal gold_changed(new_gold: int)
signal shop_requested(shop_title: String, item_ids: Array[String])
signal world_map_requested
signal puzzle_solved(puzzle_id: String)
signal boss_phase_changed(boss_name: String, phase: int)
signal boss_charging_started(boss_name: String)
signal boss_defeated(boss_id: String)
signal camera_mode_changed(mode: int, yaw_deg: float)
signal character_leveled_up(character_id: String, summary: Dictionary)
signal save_menu_requested(mode: String)
signal options_menu_requested
signal pause_menu_requested
signal global_menu_closed
signal arena_match_started(tier_id: String)
signal arena_match_won(tier_id: String, first_clear: bool)
signal colosseum_menu_requested
signal leader_changed(leader_id: String, sprite_key: String)
signal chest_opened(chest_id: String)
signal item_bought(item_id: String)
signal dialogue_finished(npc_id: String)
signal quest_updated(quest_id: String)
signal quest_completed(quest_id: String)
signal terro_expedition_menu_requested(structure_id: String)
signal terro_floor_entered(structure_id: String, floor_num: int, floor_seed: int)
signal terro_floor_cleared(structure_id: String, floor_num: int)
signal terro_checkpoint_reached(structure_id: String, floor_num: int)
signal terro_expedition_retreated(structure_id: String)
signal bestiary_menu_requested
signal bestiary_updated(enemy_id: String)
signal time_of_day_changed(period: int, label: String)
