extends RefCounted

static func decorate(geometry: Node3D, lights: Node3D) -> void:
	_village(geometry)
	var halo := QuadMesh.new()
	halo.size = Vector2(2.1, 2.1)
	var glow := ShaderMaterial.new()
	glow.shader = preload("res://shaders/lantern_halo.gdshader")
	halo.material = glow
	for light in lights.get_children():
		if light is FlickerLight:
			var corona := _place(light, halo, "Halo")
			corona.position.y = 0.02
			corona.visibility_range_end = 26.0

	var fountain := geometry.get_node_or_null("PlazaFountain")
	if fountain == null:
		return
	var pool := fountain.find_child("*Fountain_Water*", true, false) as MeshInstance3D
	if pool != null:
		pool.position.y += 0.035
		var water := ShaderMaterial.new()
		water.shader = preload("res://shaders/plaza_water.gdshader")
		pool.material_override = water

	var jet := CylinderMesh.new()
	jet.height = 1.0
	jet.top_radius = 0.041
	jet.bottom_radius = 0.022
	jet.radial_segments = 6
	jet.rings = 12
	var flow := ShaderMaterial.new()
	flow.shader = preload("res://shaders/plaza_water.gdshader")
	flow.set_shader_parameter("stream", true)
	jet.material = flow
	for i in 8:
		var stream := _place(fountain, jet, "Jet%d" % i)
		stream.rotation.y = TAU * i / 8.0
		stream.extra_cull_margin = 1.6


static func _place(parent: Node, mesh: Mesh, label: String) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = label
	instance.mesh = mesh
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	return instance

const PARTS := {
	"Gallery": preload("res://assets/models/valenfort/Gallery.res"),
	"Crown": preload("res://assets/models/valenfort/Crown.res"),
	"Banner": preload("res://assets/models/valenfort/Banner.res"),
	"Urn": preload("res://assets/models/valenfort/Urn.res"),
	"Herbs": preload("res://assets/models/valenfort/Herbs.res"),
	"Linden": preload("res://assets/models/valenfort/Linden.res"),
}


static func _village(geo: Node3D) -> void:
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://shaders/valenfort.gdshader")
	var velvet := paint.duplicate() as ShaderMaterial
	velvet.set_shader_parameter("cloth", true)
	var blue := velvet.duplicate() as ShaderMaterial
	blue.set_shader_parameter("dye", Vector3(0.1, 7.0, 6.0))
	for house in geo.get_children():
		if not str(house.name).begins_with("House_"):
			continue
		var large: bool = house.name in ["House_Inn", "House_Library"]
		var front := 1.95 if large else 1.8
		var gallery := _detail(house, "Gallery", Vector3(0,0,front), paint)
		if large:
			gallery.scale = Vector3(1.15,1.09,1.0)
		for side in [-1,1]:
			var pos := Vector3(side * (2.23 if large else 1.94), 3.76 if large else 3.46, front + 0.86)
			_detail(house, "Banner", pos, blue if large else velvet).scale *= 0.77
			_detail(house, "Urn", Vector3(side * 1.97,0,front + 0.48), paint).scale *= 0.82
	_detail(geo, "Crown", Vector3(-0.8,0,-0.6), paint)
	var bark := ShaderMaterial.new()
	bark.shader = preload("res://shaders/grove.gdshader")
	bark.set_shader_parameter("weather",preload("res://assets/models/vista/Weather.res"))
	for p in [Vector3(-5.2,0,-5.3),Vector3(3.4,0,-5.2),Vector3(14.4,0,-5.7),Vector3(21.15,0,-5.5),Vector3(-16.3,0,-5.5),Vector3(-8.1,0,-6.2)]:
		var canopy := preload("res://assets/models/gilded/LimeCrown.res") if absf(p.x)<6 else preload("res://assets/models/grove/Elm.res")
		var tree := _place(geo, canopy, "Elm")
		if absf(p.x)<6:
			tree.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			tree.scale*=1.24
		tree.position = p
		tree.material_override = bark
		tree.visibility_range_end = 32.0
		tree.set_instance_shader_parameter("hue",Vector3(1.0+sin(p.x)*.38,1.0,.86))
		tree.rotation.y = p.x
		tree.scale *= 0.89 + 0.16 * sin(p.x)
	for p in [Vector3(-4.32,0,-3.0),Vector3(3.46,0,2.56),Vector3(-6.4,0,5.86),Vector3(5.32,0,5.9),Vector3(15.35,0,-3.15),Vector3(21.6,0,-3.05)]:
		_detail(geo, "Urn", p, paint)
	for p in [Vector3(-2.45,0,-0.63),Vector3(0.9,0,-0.8),Vector3(3.26,0,2.86),Vector3(-4.5,0,-3.0),Vector3(5.73,0,1.57),Vector3(-5.54,0,6.66),Vector3(4.75,0,6.6),Vector3(14,0,4.2),Vector3(22.7,0,4.41),Vector3(15.46,0,-2.86),Vector3(22,0,-2.86)]:
		var herbs := _detail(geo, "Herbs", p, paint)
		herbs.rotation.y = p.x * 0.7
		herbs.scale *= 0.84 if p.z < 4.0 else 1.42


static func _detail(parent: Node3D, key: String, pos: Vector3, material: ShaderMaterial) -> MeshInstance3D:
	var piece := _place(parent, PARTS[key], key)
	piece.position = pos
	piece.material_override = material
	piece.extra_cull_margin = 0.22
	piece.visibility_range_end = 32.0
	return piece
