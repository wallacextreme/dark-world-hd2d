class_name CharacterData
extends Resource

@export var id: String = ""
@export var nome: String = ""
@export var classe: String = ""
@export var level: int = 1
@export var current_exp: int = 0
@export var max_hp: int = 200
@export var max_mp: int = 40
@export var ataque_base: int = 20
@export var magia_base: int = 15
@export var defesa_base: int = 15
@export var velocidade_base: int = 20
@export var hp_growth: int = 24
@export var mp_growth: int = 6
@export var atk_growth: int = 3
@export var mag_growth: int = 3
@export var def_growth: int = 2
@export var vel_growth: int = 2
@export var learned_spell_ids: Array[String] = []
@export var sprite_key: String = "vael"
@export var arma_equipada: EquipmentData = null
@export var armadura_equipada: EquipmentData = null
@export var reliquia_equipada: EquipmentData = null


func get_exp_for_next_level() -> int:
	match level:
		1:
			return 100
		2:
			return 220
		3:
			return 380
		4:
			return 580
		_:
			return int(100.0 * pow(float(level), 1.45))


func add_exp(amount: int, all_spells: Array = []) -> Dictionary:
	var old_level: int = level
	var gains: Dictionary = {"hp": 0, "mp": 0, "atk": 0, "mag": 0, "def": 0, "vel": 0}
	var unlocked_spells: Array[String] = []

	if amount > 0:
		current_exp += amount

	while current_exp >= get_exp_for_next_level():
		current_exp -= get_exp_for_next_level()
		level += 1
		max_hp += hp_growth
		max_mp += mp_growth
		ataque_base += atk_growth
		magia_base += mag_growth
		defesa_base += def_growth
		velocidade_base += vel_growth

		gains["hp"] = int(gains["hp"]) + hp_growth
		gains["mp"] = int(gains["mp"]) + mp_growth
		gains["atk"] = int(gains["atk"]) + atk_growth
		gains["mag"] = int(gains["mag"]) + mag_growth
		gains["def"] = int(gains["def"]) + def_growth
		gains["vel"] = int(gains["vel"]) + vel_growth

		for sp_var: Variant in all_spells:
			if sp_var is SpellData:
				var sp: SpellData = sp_var as SpellData
				if sp.unlock_level <= level and sp.allowed_heroes.has(id) and not learned_spell_ids.has(sp.id):
					learned_spell_ids.append(sp.id)
					unlocked_spells.append(sp.nome)

	return {
		"leveled_up": level > old_level,
		"old_level": old_level,
		"new_level": level,
		"stat_gains": gains,
		"unlocked_spells": unlocked_spells,
	}


func _equipped_items() -> Array[EquipmentData]:
	var items: Array[EquipmentData] = []
	if arma_equipada != null:
		items.append(arma_equipada)
	if armadura_equipada != null:
		items.append(armadura_equipada)
	if reliquia_equipada != null:
		items.append(reliquia_equipada)
	return items


func get_total_ataque() -> int:
	var total: int = ataque_base
	for item: EquipmentData in _equipped_items():
		total += item.bonus_ataque
	return total


func get_total_magia() -> int:
	var total: int = magia_base
	for item: EquipmentData in _equipped_items():
		total += item.bonus_magia
	return total


func get_total_defesa() -> int:
	var total: int = defesa_base
	for item: EquipmentData in _equipped_items():
		total += item.bonus_defesa
	return total


func get_total_velocidade() -> int:
	var total: int = velocidade_base
	for item: EquipmentData in _equipped_items():
		total += item.bonus_velocidade
	return total


func get_attack_element() -> EquipmentData.Element:
	if arma_equipada != null:
		return arma_equipada.elemento_ataque
	return EquipmentData.Element.PHYSICAL


func get_equipped_for_slot(slot: EquipmentData.Slot) -> EquipmentData:
	match slot:
		EquipmentData.Slot.WEAPON:
			return arma_equipada
		EquipmentData.Slot.ARMOR:
			return armadura_equipada
		EquipmentData.Slot.RELIC:
			return reliquia_equipada
	return null


func set_equipped_for_slot(slot: EquipmentData.Slot, item: EquipmentData) -> EquipmentData:
	var previous: EquipmentData = get_equipped_for_slot(slot)
	match slot:
		EquipmentData.Slot.WEAPON:
			arma_equipada = item
		EquipmentData.Slot.ARMOR:
			armadura_equipada = item
		EquipmentData.Slot.RELIC:
			reliquia_equipada = item
	return previous
