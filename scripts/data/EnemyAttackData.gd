class_name EnemyAttackData
extends Resource

@export var id: String = ""
@export var nome: String = ""
@export var descricao: String = ""
@export var element: EquipmentData.Element = EquipmentData.Element.PHYSICAL
@export_enum("SINGLE_ALLY", "ALL_ALLIES", "SELF_BUFF") var target_scope: String = "SINGLE_ALLY"
@export var power_multiplier: float = 1.15
@export var hit_count: int = 1
@export var anim_state: String = "attack_phys"
@export var vfx_id: String = "fx_claw_rend"
@export var sfx_id: String = "hit_normal"
@export var is_telegraphed: bool = false
@export var telegraph_banner: String = ""
@export var status_effect: String = "NONE"
@export var weight: float = 1.0
@export var phase_requirement: int = 0
