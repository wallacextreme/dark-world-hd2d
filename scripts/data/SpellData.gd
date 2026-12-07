class_name SpellData
extends Resource

enum Category { DAMAGE, HEAL, BUFF_DEF, BUFF_ATK, REVIVE }
enum TargetScope { SINGLE_ENEMY, ALL_ENEMIES, SINGLE_ALLY, ALL_ALLIES }

@export var id: String = ""
@export var nome: String = ""
@export_multiline var descricao: String = ""
@export var mp_cost: int = 6
@export var power_multiplier: float = 1.45
@export var element: EquipmentData.Element = EquipmentData.Element.FIRE
@export var category: Category = Category.DAMAGE
@export var target_scope: TargetScope = TargetScope.SINGLE_ENEMY
@export var hit_count: int = 1
@export var debuff_def_turns: int = 0
@export var unlock_level: int = 1
@export var allowed_heroes: Array[String] = []
@export var vfx_key: String = "fire"
@export var sfx_name: String = "magic_fire"
@export var hp_cost_ratio: float = 0.0
@export var cooldown_turns: int = 0
@export var requires_berserker: bool = false
@export var ignores_def_ratio: float = 0.0
@export var lifesteal_ratio: float = 0.0
@export var uses_physical_atk: bool = false
@export var special_effect: String = ""
