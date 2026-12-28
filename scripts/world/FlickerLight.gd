class_name FlickerLight
extends OmniLight3D

@export var base_energy: float = 1.45
@export var flicker_amplitude: float = 0.22
@export var flicker_speed: float = 5.5

var _halo: MeshInstance3D = null
var _phase: float = 0.0
var _accum: float = 0.0


func _ready() -> void:
	_phase = randf() * TAU
	_accum = randf() * 0.066
	light_energy = base_energy


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	if _halo == null:
		_halo = get_node_or_null("Halo") as MeshInstance3D
	if _halo != null:
		_halo.visible = base_energy > 0.02
	if base_energy <= 0.02:
		if light_energy != 0.0:
			light_energy = 0.0
		return
	_accum += delta
	if _accum < 0.066:
		return
	_phase += _accum * flicker_speed
	_accum = 0.0
	var wave: float = sin(_phase) * 0.6 + sin(_phase * 2.37 + 1.1) * 0.4
	light_energy = maxf(0.2, base_energy + wave * flicker_amplitude)
