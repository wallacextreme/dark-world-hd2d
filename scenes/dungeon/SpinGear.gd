class_name SpinGear
extends Node3D

@export var spin_speed: float = 0.35
@export var spin_axis: Vector3 = Vector3(0.0, 0.0, 1.0)


func _process(delta: float) -> void:
	rotate_object_local(spin_axis.normalized(), spin_speed * delta)
