extends RefCounted

const ACTORS := 1 << 15
static var footprint: PlaneMesh
const INTERIOR_SCALE := .62

static func field_scale(actor: Node) -> float:
	var ancestor := actor.get_parent()
	while ancestor:
		if ancestor is InteriorScene: return INTERIOR_SCALE
		ancestor=ancestor.get_parent()
	return 1.


static func ground_sprite(sprite: Sprite3D) -> void:
	sprite.layers |= ACTORS
	if footprint == null:
		footprint = PlaneMesh.new()
		footprint.size = Vector2(1.54, 0.92)
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_texture = preload("res://assets/textures/vfx/contact_shadow.png")
		mat.albedo_color = Color(0.025, 0.02, 0.06, 0.86)
		footprint.material = mat
	var shadow := MeshInstance3D.new()
	shadow.name = "ContactShadow"
	shadow.mesh = footprint
	shadow.scale = Vector3.ONE * field_scale(sprite.get_parent())
	shadow.position.y = 0.018
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sprite.get_parent().add_child(shadow)


static func add_fill(camera: Camera3D) -> void:
	var fill := DirectionalLight3D.new()
	fill.name = "SpriteFill"
	fill.light_cull_mask = ACTORS
	fill.light_color = Color("#c9dcff")
	fill.light_energy = 0.46
	fill.light_indirect_energy = 0.0
	fill.light_volumetric_fog_energy = 0.0
	fill.rotation_degrees = Vector3(8, 18, 0)
	camera.add_child(fill)
