class_name TerroTypes
extends RefCounted

enum Structure {
	FOSSO = 0,
	TORRE = 1,
}

enum RoomKind {
	ENTRANCE = 0,
	SMALL = 1,
	MEDIUM = 2,
	LARGE = 3,
	CORRIDOR_STRAIGHT = 4,
	CORRIDOR_TURN = 5,
	INTERSECTION = 6,
	TREASURE = 7,
	SECRET = 8,
	MECHANISM = 9,
	HAZARD = 10,
	REST = 11,
	BOSS_CHAMBER = 12,
	EXIT = 13,
}

enum ObjectiveKind {
	EXPLORATION = 0,
	MECHANISMS = 1,
	DESTRUCTION = 2,
	HUNT = 3,
	RESCUE = 4,
	TREASURE = 5,
	SURVIVAL = 6,
	PUZZLE = 7,
	INVESTIGATION = 8,
	REGIONAL_BOSS = 9,
}

enum EventKind {
	LOST_MERCHANT = 0,
	WOUNDED_ADVENTURER = 1,
	MYSTERIOUS_CRYSTAL = 2,
	HIDDEN_TREASURE = 3,
	RARE_CREATURE = 4,
	HUNTER_MONSTER = 5,
	ENERGY_SOURCE = 6,
	BLESSING_ALTAR = 7,
	CURSED_ROOM = 8,
	NARRATIVE_EVENT = 9,
	SECRET_PASSAGE = 10,
	REWARD_CHAMBER = 11,
}

enum EnemyModifier {
	ARMORED = 0,       # Blindado
	VAMPIRIC = 1,      # Vampirico
	ARCANE = 2,        # Arcano
	FRENZIED = 3,      # Frenetico
	PROTECTOR = 4,     # Protetor
	CURSED = 5,        # Amaldicoado
	IGNITED = 6,       # Incendiado
	FREEZING = 7,      # Congelante
	UNSTABLE = 8,      # Instavel
	REGENERATIVE = 9,  # Regenerativo
}

enum Direction {
	NORTH = 0,
	EAST = 1,
	SOUTH = 2,
	WEST = 3,
}

const MIN_FLOOR: int = 1
const MAX_FLOOR: int = 150
const FLOORS_PER_REGION: int = 10
const REGIONS_PER_STRUCTURE: int = 15
const CHECKPOINT_INTERVAL: int = 5


static func structure_to_id(structure: Structure) -> String:
	return "torre" if structure == Structure.TORRE else "fosso"


static func structure_from_id(id_str: String) -> Structure:
	if id_str.to_lower() == "torre":
		return Structure.TORRE
	return Structure.FOSSO


static func structure_display_name(structure: Structure) -> String:
	return "A Torre" if structure == Structure.TORRE else "O Fosso"


static func is_valid_floor(floor_num: int) -> bool:
	return floor_num >= MIN_FLOOR and floor_num <= MAX_FLOOR


static func floor_to_region_index(floor_num: int) -> int:
	var clamped: int = clampi(floor_num, MIN_FLOOR, MAX_FLOOR)
	return floori(float(clamped - 1) / float(FLOORS_PER_REGION)) + 1


static func floor_to_local_index(floor_num: int) -> int:
	var clamped: int = clampi(floor_num, MIN_FLOOR, MAX_FLOOR)
	return ((clamped - 1) % FLOORS_PER_REGION) + 1


static func is_boss_floor(floor_num: int) -> bool:
	return is_valid_floor(floor_num) and (floor_num % FLOORS_PER_REGION == 0)


static func is_supreme_boss_floor(floor_num: int) -> bool:
	return floor_num == MAX_FLOOR


static func is_checkpoint_floor(floor_num: int) -> bool:
	return is_valid_floor(floor_num) and (floor_num % CHECKPOINT_INTERVAL == 0)


static func make_region_id(structure: Structure, region_idx: int) -> String:
	var idx: int = clampi(region_idx, 1, REGIONS_PER_STRUCTURE)
	return "%s_r%02d" % [structure_to_id(structure), idx]


static func make_floor_id(structure: Structure, floor_num: int) -> String:
	var clamped: int = clampi(floor_num, MIN_FLOOR, MAX_FLOOR)
	return "%s_%03d" % [structure_to_id(structure), clamped]


static func make_boss_id(structure: Structure, region_idx: int) -> String:
	var idx: int = clampi(region_idx, 1, REGIONS_PER_STRUCTURE)
	return "terro_boss_%s_r%02d" % [structure_to_id(structure), idx]


static func parse_floor_id(floor_id: String) -> Dictionary:
	var parts: PackedStringArray = floor_id.split("_", false)
	if parts.size() != 2:
		return {"valid": false}
	var st_raw: String = parts[0].to_lower()
	if st_raw != "fosso" and st_raw != "torre":
		return {"valid": false}
	if not parts[1].is_valid_int():
		return {"valid": false}
	var floor_num: int = int(parts[1])
	if not is_valid_floor(floor_num):
		return {"valid": false}
	var structure: Structure = structure_from_id(st_raw)
	return {
		"valid": true,
		"floor_id": make_floor_id(structure, floor_num),
		"structure": structure,
		"structure_id": st_raw,
		"floor_num": floor_num,
		"region_index": floor_to_region_index(floor_num),
		"local_floor": floor_to_local_index(floor_num),
		"is_boss": is_boss_floor(floor_num),
		"is_checkpoint": is_checkpoint_floor(floor_num),
	}


static func opposite_dir(d: Direction) -> Direction:
	match d:
		Direction.NORTH:
			return Direction.SOUTH
		Direction.EAST:
			return Direction.WEST
		Direction.SOUTH:
			return Direction.NORTH
		_:
			return Direction.EAST


static func dir_to_grid_delta(d: Direction) -> Vector2i:
	match d:
		Direction.NORTH:
			return Vector2i(0, -1)
		Direction.EAST:
			return Vector2i(1, 0)
		Direction.SOUTH:
			return Vector2i(0, 1)
		_:
			return Vector2i(-1, 0)


static func objective_display_name(kind: ObjectiveKind) -> String:
	match kind:
		ObjectiveKind.EXPLORATION:
			return "Exploração"
		ObjectiveKind.MECHANISMS:
			return "Mecanismos"
		ObjectiveKind.DESTRUCTION:
			return "Destruição"
		ObjectiveKind.HUNT:
			return "Caçada"
		ObjectiveKind.RESCUE:
			return "Resgate"
		ObjectiveKind.TREASURE:
			return "Tesouro"
		ObjectiveKind.SURVIVAL:
			return "Sobrevivência"
		ObjectiveKind.PUZZLE:
			return "Enigma"
		ObjectiveKind.INVESTIGATION:
			return "Investigação"
		ObjectiveKind.REGIONAL_BOSS:
			return "Chefe Regional"
	return "Exploração"


static func modifier_display_name(mod: EnemyModifier) -> String:
	match mod:
		EnemyModifier.ARMORED:
			return "Blindado"
		EnemyModifier.VAMPIRIC:
			return "Vampírico"
		EnemyModifier.ARCANE:
			return "Arcano"
		EnemyModifier.FRENZIED:
			return "Frenético"
		EnemyModifier.PROTECTOR:
			return "Protetor"
		EnemyModifier.CURSED:
			return "Amaldiçoado"
		EnemyModifier.IGNITED:
			return "Incendiado"
		EnemyModifier.FREEZING:
			return "Congelante"
		EnemyModifier.UNSTABLE:
			return "Instável"
		EnemyModifier.REGENERATIVE:
			return "Regenerativo"
	return "Comum"
