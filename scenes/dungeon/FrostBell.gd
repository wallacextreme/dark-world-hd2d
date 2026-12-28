extends "res://scenes/world/DoorPortal.gd"

signal struck(index: int)
var index: int
var solved := false

func is_interactable_available() -> bool:
	return not solved

func interact() -> void:
	if not solved:
		struck.emit(index)
