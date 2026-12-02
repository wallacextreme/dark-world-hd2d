class_name FlickerLight
extends OmniLight3D

@export var base_energy: float = 1.45
@export var flicker_amplitude: float = 0.22
@export var flicker_speed: float = 5.5

var _phase: float = 0.0


func _ready() -> void:
	_phase = randf() * TAU
	light_energy = base_energy


func _process(delta: float) -> void:
	if base_energy <= 0.02:
		light_energy = 0.0
		return
	_phase += delta * flicker_speed
	var wave: float = sin(_phase) * 0.6 + sin(_phase * 2.37 + 1.1) * 0.4
	light_energy = maxf(0.2, base_energy + wave * flicker_amplitude)
