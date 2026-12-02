@tool
extends Node

const BLUEPRINTS_REL: String = "res://references/hd2d_visual_vault/enemy_blueprints.json"
const MASTERPIECE_IDS: Array[String] = [
	"colosso_magitek",
	"arena_b1_behemoth",
	"arena_b2_flora",
	"arena_b3_drake",
	"arena_b4_sandlion",
	"arena_b5_leviathan",
	"arena_b6_phoenix",
	"terro_boss_fosso_r01",
	"terro_boss_fosso_r15",
	"terro_boss_torre_r01",
	"terro_boss_torre_r15",
]


static func build() -> void:
	var abs_bp: String = ProjectSettings.globalize_path(BLUEPRINTS_REL)
	if not FileAccess.file_exists(abs_bp):
		push_error("populate_enemy_attacks: missing %s" % abs_bp)
		return
	var raw_txt: String = FileAccess.get_file_as_string(abs_bp)
	var parsed: Variant = JSON.parse_string(raw_txt)
	if not (parsed is Dictionary):
		push_error("populate_enemy_attacks: invalid JSON in %s" % abs_bp)
		return

	var bp_map: Dictionary = {}
	for entry_v: Variant in ((parsed as Dictionary).get("blueprints", []) as Array):
		if entry_v is Dictionary:
			var d: Dictionary = entry_v as Dictionary
			bp_map[str(d.get("enemy_id", ""))] = d

	var updated: int = 0
	for eid: String in bp_map.keys():
		var res_path: String = "res://resources/enemies/%s.tres" % eid
		if not ResourceLoader.exists(res_path):
			push_warning("populate_enemy_attacks: missing %s" % res_path)
			continue
		var ed: EnemyData = ResourceLoader.load(res_path) as EnemyData
		if ed == null:
			continue
		var bp: Dictionary = bp_map[eid] as Dictionary

		if eid == "sentinela_magitek":
			ed.sprite_key = "sentinela_magitek"

		var habitat: String = str(bp.get("habitat_region", "Valenfort"))
		var arch: String = str(bp.get("visual_archetype", "magitek_automaton"))
		ed.habitat_region = habitat
		ed.visual_treatment_status = "MASTERPIECE" if MASTERPIECE_IDS.has(eid) else "ENHANCED"
		if ed.lore_entry.is_empty():
			var sub_title: String = (" — " + ed.boss_title) if not ed.boss_title.is_empty() else ""
			ed.lore_entry = "%s%s. Criatura catalogada em %s (Arquétipo Visual: %s)." % [
				ed.nome, sub_title, habitat, arch
			]

		var atk_arr: Array[EnemyAttackData] = []
		for raw_a_v: Variant in (bp.get("signature_attacks", []) as Array):
			if not (raw_a_v is Dictionary):
				continue
			var ad: Dictionary = raw_a_v as Dictionary
			var atk: EnemyAttackData = EnemyAttackData.new()
			atk.id = str(ad.get("attack_id", ""))
			atk.nome = str(ad.get("nome", "Ataque"))
			atk.descricao = str(ad.get("descricao", ""))
			atk.element = (int(ad.get("element", 0)) as EquipmentData.Element)
			atk.target_scope = str(ad.get("target_scope", "SINGLE_ALLY"))
			atk.power_multiplier = float(ad.get("power_multiplier", 1.15))
			atk.hit_count = maxi(1, int(ad.get("hit_count", 1)))
			atk.anim_state = str(ad.get("anim_state", "attack_phys"))
			atk.vfx_id = str(ad.get("vfx_preset_id", "fx_claw_rend"))
			atk.sfx_id = str(ad.get("sfx_id", "hit_normal"))
			atk.is_telegraphed = bool(ad.get("is_telegraphed", false))
			atk.telegraph_banner = str(ad.get("telegraph_text", ""))
			atk.status_effect = str(ad.get("status_effect", "NONE"))
			atk.weight = maxf(0.1, float(ad.get("weight", 1.0)))
			atk.phase_requirement = int(ad.get("phase_requirement", 0))
			atk_arr.append(atk)

		ed.enemy_attacks = atk_arr
		var save_err: Error = ResourceSaver.save(ed, res_path)
		if save_err == OK:
			updated += 1
		else:
			push_error("populate_enemy_attacks: failed saving %s (%d)" % [res_path, int(save_err)])

	print("[PopulateEnemyAttacks] Updated %d / %d EnemyData .tres cleanly." % [updated, bp_map.size()])
