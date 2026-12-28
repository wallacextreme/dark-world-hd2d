class_name EnemyData
extends Resource

@export var id: String = ""
@export var nome: String = ""
@export var max_hp: int = 180
@export var ataque: int = 24
@export var magia: int = 14
@export var defesa: int = 14
@export var velocidade: int = 18
@export var max_shields: int = 3
@export_range(0, 50) var guarded_skill_reduction_pct: int = 0
@export var weaknesses: Array[EquipmentData.Element] = []
@export var sprite_key: String = "soldado_imperial"
@export var exp_reward: int = 45

@export var is_boss: bool = false
@export var boss_title: String = ""
@export var boss_scale_multiplier: float = 1.0
@export var phase2_hp_ratio: float = 0.5
@export var phase2_shields: int = 8
@export var phase2_weaknesses: Array[EquipmentData.Element] = []
@export var phase2_heal_amount: int = 0
@export var phase2_banner_text: String = "SOBRECARGA MAGITEK — FASE 2!"
@export var ultimate_charge_text: String = "⚠ CARREGANDO CANHÃO DE ÉTER — QUEBRE OS ESCUDOS! ⚠"
@export var emissive_phase1_color: Color = Color(0.32, 0.92, 1.0, 1.0)
@export var gold_reward: int = 120
@export var guaranteed_drop: EquipmentData = null
@export var enemy_attacks: Array[EnemyAttackData] = []
@export_multiline var lore_entry: String = ""
@export var habitat_region: String = ""
@export var visual_treatment_status: String = "BASE"
