class_name EquipmentData
extends Resource

enum Slot { WEAPON, ARMOR, RELIC, SUPPLY }
enum Element { PHYSICAL, FIRE, ICE, THUNDER }

@export var id: String = ""
@export var nome: String = ""
@export_multiline var descricao: String = ""
@export var slot: Slot = Slot.WEAPON
@export var bonus_ataque: int = 0
@export var bonus_magia: int = 0
@export var bonus_defesa: int = 0
@export var bonus_velocidade: int = 0
@export var elemento_ataque: Element = Element.PHYSICAL
@export var restore_hp: int = 0
@export var restore_mp: int = 0
@export var price: int = 150
@export var icone: Texture2D = null


static func element_to_name(elem: Element) -> String:
	match elem:
		Element.PHYSICAL:
			return "Físico"
		Element.FIRE:
			return "Fogo"
		Element.ICE:
			return "Gelo"
		Element.THUNDER:
			return "Raio"
	return "Físico"


static func element_icon_path(elem: Element) -> String:
	match elem:
		Element.FIRE:
			return "res://assets/icons/elem_fire.png"
		Element.ICE:
			return "res://assets/icons/elem_ice.png"
		Element.THUNDER:
			return "res://assets/icons/elem_thunder.png"
		_:
			return "res://assets/icons/elem_physical.png"


static func slot_to_name(s: Slot) -> String:
	match s:
		Slot.WEAPON:
			return "Arma"
		Slot.ARMOR:
			return "Armadura"
		Slot.RELIC:
			return "Relíquia"
		Slot.SUPPLY:
			return "Usar"
	return "Item"
