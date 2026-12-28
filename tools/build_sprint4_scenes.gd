extends RefCounted


func run() -> void:
	_build_lever_switch()
	_build_healing_crystal()
	_build_stone_tablet()
	_build_magitek_ruins()
	print("[OK] Built Sprint 4 scenes (LeverSwitch, HealingCrystal, StoneTablet, MagitekRuins).")


func _set_owner_recursive(node: Node, owner_node: Node) -> void:
	node.owner = owner_node
	for c: Node in node.get_children():
		_set_owner_recursive(c, owner_node)


func _spawn_glb(parent: Node3D, owner_node: Node, path: String, node_name: String, pos: Vector3, rot_deg: Vector3 = Vector3.ZERO, scale_vec: Vector3 = Vector3.ONE) -> Node3D:
	var scene: PackedScene = load(path) as PackedScene
	var inst: Node3D = scene.instantiate() as Node3D
	inst.name = node_name
	inst.position = pos
	inst.rotation_degrees = rot_deg
	inst.scale = scale_vec
	parent.add_child(inst)
	inst.owner = owner_node
	return inst


func _set_shadow_recursive(node: Node, enabled: bool) -> void:
	if node is GeometryInstance3D:
		(node as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if enabled else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for ch: Node in node.get_children():
		_set_shadow_recursive(ch, enabled)


func _spawn_multimesh_glb(parent: Node3D, owner_node: Node, path: String, group_name: String, transforms: Array[Transform3D], include_collisions: bool = false) -> void:
	if transforms.is_empty():
		return
	var scene: PackedScene = load(path) as PackedScene
	var proto: Node3D = scene.instantiate() as Node3D
	var mesh_entries: Array[Dictionary] = []
	var col_entries: Array[Dictionary] = []
	var stack: Array[Dictionary] = [{"node": proto, "xf": Transform3D.IDENTITY}]
	while not stack.is_empty():
		var item: Dictionary = stack.pop_back()
		var n: Node = item["node"] as Node
		var xf: Transform3D = item["xf"] as Transform3D
		if n is Node3D and n != proto:
			xf = xf * (n as Node3D).transform
		if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
			mesh_entries.append({"name": n.name, "mesh": (n as MeshInstance3D).mesh, "xf": xf})
		elif include_collisions and n is CollisionShape3D and (n as CollisionShape3D).shape != null:
			col_entries.append({"shape": (n as CollisionShape3D).shape, "xf": xf})
		for ch: Node in n.get_children():
			stack.append({"node": ch, "xf": xf})
	proto.free()

	for entry: Dictionary in mesh_entries:
		var mmi: MultiMeshInstance3D = MultiMeshInstance3D.new()
		var mname: String = str(entry["name"])
		mmi.name = "%s_%s" % [group_name, mname]
		var nlow: String = mname.to_lower()
		if "conduitcyan" in nlow or "glow" in nlow or "lamp_glass" in nlow:
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mm: MultiMesh = MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = entry["mesh"] as Mesh
		mm.instance_count = transforms.size()
		var local_xf: Transform3D = entry["xf"] as Transform3D
		for i: int in range(transforms.size()):
			mm.set_instance_transform(i, transforms[i] * local_xf)
		mmi.multimesh = mm
		parent.add_child(mmi)
		mmi.owner = owner_node

	if include_collisions and not col_entries.is_empty():
		var sb: StaticBody3D = StaticBody3D.new()
		sb.name = "%s_Collision" % group_name
		parent.add_child(sb)
		sb.owner = owner_node
		for i: int in range(transforms.size()):
			for ci: int in range(col_entries.size()):
				var cs: CollisionShape3D = CollisionShape3D.new()
				cs.name = "Col_%d_%d" % [i, ci]
				cs.shape = col_entries[ci]["shape"] as Shape3D
				cs.transform = transforms[i] * (col_entries[ci]["xf"] as Transform3D)
				sb.add_child(cs)
				cs.owner = owner_node


func _add_merged_boxes(parent: Node3D, owner_node: Node, node_name: String, boxes: Array[Array], mat: Material) -> void:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for b_cfg: Array in boxes:
		var box: BoxMesh = BoxMesh.new()
		box.size = b_cfg[1] as Vector3
		var xf: Transform3D = Transform3D(Basis.IDENTITY, b_cfg[0] as Vector3)
		st.append_from(box, 0, xf)
	var mesh: ArrayMesh = st.commit()
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = node_name
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	mi.owner = owner_node


func _add_slab(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3, mat: Material, with_col: bool = true) -> void:
	if with_col:
		var sb: StaticBody3D = StaticBody3D.new()
		sb.name = node_name
		sb.position = pos
		var mi: MeshInstance3D = MeshInstance3D.new()
		mi.name = "%sMesh" % node_name
		var box: BoxMesh = BoxMesh.new()
		box.size = sz
		mi.mesh = box
		mi.material_override = mat
		var cs: CollisionShape3D = CollisionShape3D.new()
		cs.name = "Collision"
		var shape: BoxShape3D = BoxShape3D.new()
		shape.size = sz
		cs.shape = shape
		sb.add_child(mi)
		sb.add_child(cs)
		parent.add_child(sb)
		sb.owner = owner_node
		mi.owner = owner_node
		cs.owner = owner_node
	else:
		var mi2: MeshInstance3D = MeshInstance3D.new()
		mi2.name = node_name
		mi2.position = pos
		var box2: BoxMesh = BoxMesh.new()
		box2.size = sz
		mi2.mesh = box2
		mi2.material_override = mat
		parent.add_child(mi2)
		mi2.owner = owner_node


func _add_wall_blocker(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3) -> StaticBody3D:
	var sb: StaticBody3D = StaticBody3D.new()
	sb.name = node_name
	sb.position = pos
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "Collision"
	var sh: BoxShape3D = BoxShape3D.new()
	sh.size = sz
	cs.shape = sh
	sb.add_child(cs)
	parent.add_child(sb)
	sb.owner = owner_node
	cs.owner = owner_node
	return sb


func _make_prompt_label(txt: String, y: float = 1.65) -> Label3D:
	var lbl: Label3D = Label3D.new()
	lbl.name = "PromptLabel"
	lbl.text = txt
	lbl.position = Vector3(0.0, y, 0.0)
	lbl.visible = false
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 24
	lbl.pixel_size = 0.0085
	lbl.modulate = Color("#f5d061")
	lbl.outline_modulate = Color(0.04, 0.05, 0.08, 0.95)
	lbl.outline_size = 6
	lbl.no_depth_test = true
	lbl.render_priority = 10
	return lbl


func _build_lever_switch() -> void:
	var root: Area3D = Area3D.new()
	root.name = "LeverSwitch"
	root.set_script(load("res://scenes/dungeon/LeverSwitch.gd"))

	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 1.65
	cs.shape = sph
	cs.position = Vector3(0.0, 0.6, 0.0)
	root.add_child(cs)
	cs.owner = root

	_spawn_glb(root, root, "res://assets/models/ruins/magitek_lever.glb", "LeverModel", Vector3.ZERO)
	var lbl: Label3D = _make_prompt_label("[Enter] Puxar Alavanca", 1.75)
	root.add_child(lbl)
	lbl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/dungeon/LeverSwitch.tscn")
	root.free()


func _build_healing_crystal() -> void:
	var root: Area3D = Area3D.new()
	root.name = "HealingCrystal"
	root.set_script(load("res://scenes/dungeon/HealingCrystal.gd"))

	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 1.75
	cs.shape = sph
	cs.position = Vector3(0.0, 0.8, 0.0)
	root.add_child(cs)
	cs.owner = root

	_spawn_glb(root, root, "res://assets/models/ruins/healing_crystal.glb", "CrystalModel", Vector3.ZERO)
	var lbl: Label3D = _make_prompt_label("[Enter] Restaurar Energia", 2.2)
	root.add_child(lbl)
	lbl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/dungeon/HealingCrystal.tscn")
	root.free()


func _build_stone_tablet() -> void:
	var root: Area3D = Area3D.new()
	root.name = "StoneTablet"
	root.set_script(load("res://scenes/dungeon/StoneTablet.gd"))

	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 1.75
	cs.shape = sph
	cs.position = Vector3(0.0, 0.8, 0.0)
	root.add_child(cs)
	cs.owner = root

	_spawn_glb(root, root, "res://assets/models/ruins/stone_tablet.glb", "TabletModel", Vector3.ZERO)
	var lbl: Label3D = _make_prompt_label("[Enter] Ler Inscrição", 2.15)
	root.add_child(lbl)
	lbl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/dungeon/StoneTablet.tscn")
	root.free()


func _add_arena(parent: Node3D, owner_node: Node, arena_name: String, pos: Vector3, is_boss_arena: bool) -> Node3D:
	var arena: Node3D = Node3D.new()
	arena.name = arena_name
	arena.position = pos
	parent.add_child(arena)
	arena.owner = owner_node

	var markers: Array[Array] = [
		["HeroSlot0", Vector3(2.85, 0.0, -1.75) if is_boss_arena else Vector3(1.85, 0.0, -1.75)],
		["HeroSlot1", Vector3(3.65, 0.0, -0.55) if is_boss_arena else Vector3(2.65, 0.0, -0.55)],
		["HeroSlot2", Vector3(4.45, 0.0, 0.65) if is_boss_arena else Vector3(3.45, 0.0, 0.65)],
		["HeroSlot3", Vector3(5.25, 0.0, 1.85) if is_boss_arena else Vector3(4.25, 0.0, 1.85)],
		["EnemySlot0", Vector3(-2.35, 0.0, 0.0) if is_boss_arena else Vector3(-2.35, 0.0, -0.95)],
		["EnemySlot1", Vector3(-2.85, 0.0, 0.95)],
		["BattleCameraAnchor", Vector3(0.2, 4.9, 12.6) if is_boss_arena else Vector3(0.2, 4.3, 10.4)],
	]
	for pair: Array in markers:
		if is_boss_arena and str(pair[0]) == "EnemySlot1":
			continue
		var mk: Marker3D = Marker3D.new()
		mk.name = str(pair[0])
		mk.position = pair[1] as Vector3
		arena.add_child(mk)
		mk.owner = owner_node

	var akey: OmniLight3D = OmniLight3D.new()
	akey.name = "ArenaKeyLight"
	akey.position = Vector3(2.0, 3.4, 2.8)
	akey.light_color = Color("#ffcf94")
	akey.light_energy = 1.65
	akey.omni_range = 13.0
	akey.shadow_enabled = false
	arena.add_child(akey)
	akey.owner = owner_node

	var enemy_fill: OmniLight3D = OmniLight3D.new()
	enemy_fill.name = "ArenaEnemyFillLight"
	enemy_fill.position = Vector3(-1.4, 2.4, 2.5)
	enemy_fill.light_color = Color("#ffd8a6")
	enemy_fill.light_energy = 1.95
	enemy_fill.omni_range = 9.5
	enemy_fill.shadow_enabled = false
	arena.add_child(enemy_fill)
	enemy_fill.owner = owner_node

	var rim: OmniLight3D = OmniLight3D.new()
	rim.name = "ArenaRimLight"
	rim.position = Vector3(0.0, 3.6, -3.2)
	rim.light_color = Color("#58cfff")
	rim.light_energy = 1.10
	rim.omni_range = 14.0
	rim.shadow_enabled = false
	arena.add_child(rim)
	rim.owner = owner_node

	if is_boss_arena:
		for g_cfg: Array in [
			["BattleGodRay_0", Vector3(-2.4, 5.2, -2.6), Vector3(-18.0, 0.0, 14.0), 0.75, 2.1, 7.6],
			["BattleGodRay_1", Vector3(2.6, 5.2, -2.4), Vector3(-16.0, 0.0, -12.0), 0.72, 2.0, 7.6],
		]:
			var gmi: MeshInstance3D = MeshInstance3D.new()
			gmi.name = str(g_cfg[0])
			var gcyl: CylinderMesh = CylinderMesh.new()
			gcyl.top_radius = float(g_cfg[3])
			gcyl.bottom_radius = float(g_cfg[4])
			gcyl.height = float(g_cfg[5])
			gcyl.radial_segments = 16
			gcyl.rings = 1
			gcyl.cap_top = false
			gcyl.cap_bottom = false
			gmi.mesh = gcyl
			gmi.position = g_cfg[1] as Vector3
			gmi.rotation_degrees = g_cfg[2] as Vector3
			gmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var gsmat: ShaderMaterial = ShaderMaterial.new()
			gsmat.shader = load("res://shaders/god_ray.gdshader") as Shader
			gsmat.set_shader_parameter("ray_color", Color(0.62, 0.86, 1.0))
			gsmat.set_shader_parameter("ray_alpha", 0.085)
			gsmat.set_shader_parameter("edge_power", 2.6)
			gmi.material_override = gsmat
			arena.add_child(gmi)
			gmi.owner = owner_node
	return arena


func _add_omni(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, col: Color, energy: float, rng: float, shadows: bool) -> void:
	var omni: OmniLight3D = OmniLight3D.new()
	omni.name = node_name
	omni.position = pos
	omni.light_color = col
	omni.light_energy = energy
	omni.omni_range = rng
	omni.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
	omni.shadow_enabled = shadows
	omni.shadow_bias = 0.05
	if shadows:
		omni.distance_fade_enabled = true
		omni.distance_fade_begin = 20.0
		omni.distance_fade_shadow = 16.0
		omni.distance_fade_length = 5.0
	parent.add_child(omni)
	omni.owner = owner_node


func _build_magitek_ruins() -> void:
	var root: Node3D = Node3D.new()
	root.name = "MagitekRuins"
	root.set_script(load("res://scenes/world/MagitekRuins.gd"))

	var we: WorldEnvironment = WorldEnvironment.new()
	we.name = "WorldEnvironment"
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.01, 0.012, 0.02)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.14, 0.18, 0.28)
	env.ambient_light_energy = 0.36
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.96
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.26
	env.glow_intensity = 0.38
	env.glow_bloom = 0.10
	env.ssao_enabled = true
	env.ssao_radius = 0.85
	env.ssao_intensity = 1.60
	env.ssr_enabled = true
	env.ssr_max_steps = 24
	env.sdfgi_enabled = true
	env.sdfgi_cascades = 2
	env.sdfgi_min_cell_size = 0.35
	env.sdfgi_use_occlusion = true
	env.volumetric_fog_enabled = false
	we.environment = env
	root.add_child(we)
	we.owner = root

	# Shadowed Light #1: DirectionalLight3D
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.name = "DirectionalLight3D"
	sun.light_color = Color("#8cb4e6")
	sun.light_energy = 0.42
	sun.shadow_enabled = true
	sun.shadow_bias = 0.05
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 30.0
	sun.directional_shadow_split_1 = 0.40
	sun.rotation_degrees = Vector3(-52.0, -24.0, 0.0)
	root.add_child(sun)
	sun.owner = root

	var geo: Node3D = Node3D.new()
	geo.name = "WorldGeometry"
	root.add_child(geo)
	geo.owner = root

	var placeholder: StandardMaterial3D = StandardMaterial3D.new()
	var w: float = 16.0
	var d: float = 42.0
	var wall_h: float = 4.6
	var center_z: float = -3.0  # spans z = [-24, +18]

	# Floor & reflective oil/water puddle strip
	_add_slab(geo, root, "RuinsFloorSlab", Vector3(0.0, -0.25, center_z), Vector3(w, 0.5, d), placeholder, true)

	var wet_mat: ShaderMaterial = ShaderMaterial.new()
	wet_mat.shader = load("res://shaders/wet_cobblestone.gdshader") as Shader
	wet_mat.set_shader_parameter("albedo_tex", load("res://assets/textures/ruins_floor_tile.png"))
	wet_mat.set_shader_parameter("normal_tex", load("res://assets/textures/ruins_floor_tile_normal.png"))
	wet_mat.set_shader_parameter("roughness_tex", load("res://assets/textures/ruins_floor_tile_roughness.png"))
	if ResourceLoader.exists("res://assets/textures/noise_cobble_lut.png"):
		wet_mat.set_shader_parameter("noise_lut", load("res://assets/textures/noise_cobble_lut.png"))
		wet_mat.set_shader_parameter("use_noise_lut", true)
	wet_mat.set_shader_parameter("uv_scale", Vector2(4.0, 10.0))
	wet_mat.set_shader_parameter("puddle_threshold", 0.56)
	_add_slab(geo, root, "WetRuinsStrip", Vector3(0.0, -0.24, 3.0), Vector3(5.2, 0.5, 22.0), wet_mat, false)
	var wet_strip: GeometryInstance3D = geo.get_node_or_null("WetRuinsStrip") as GeometryInstance3D
	if wet_strip != null:
		wet_strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Perimeter walls (Cutaway south front!)
	_add_slab(geo, root, "RuinsStoneBackWall", Vector3(0.0, wall_h * 0.5, -24.0), Vector3(w, wall_h, 0.55), placeholder, true)
	_add_slab(geo, root, "RuinsStoneLeftWall", Vector3(-8.0, wall_h * 0.5, center_z), Vector3(0.55, wall_h, d), placeholder, true)
	_add_slab(geo, root, "RuinsStoneRightWall", Vector3(8.0, wall_h * 0.5, center_z), Vector3(0.55, wall_h, d), placeholder, true)
	_add_wall_blocker(geo, root, "SouthFrontGuard", Vector3(0.0, 1.2, 18.2), Vector3(w, 2.5, 0.5))

	# Chamber 1 <-> Chamber 2 divider wall + Broken Archway (center open!)
	_add_slab(geo, root, "RuinsStoneDiv1L", Vector3(-5.2, wall_h * 0.5, 9.8), Vector3(5.4, wall_h, 0.65), placeholder, true)
	_add_slab(geo, root, "RuinsStoneDiv1R", Vector3(5.2, wall_h * 0.5, 9.8), Vector3(5.4, wall_h, 0.65), placeholder, true)
	_spawn_glb(geo, root, "res://assets/models/ruins/broken_archway.glb", "BrokenArchway", Vector3(0.0, 0.0, 9.8))

	# Chamber 2 <-> Chamber 3 divider wall + Monumental Seal Door + Blocker
	_add_slab(geo, root, "RuinsStoneDiv2L", Vector3(-5.2, wall_h * 0.5, -3.8), Vector3(5.4, wall_h, 0.8), placeholder, true)
	_add_slab(geo, root, "RuinsStoneDiv2R", Vector3(5.2, wall_h * 0.5, -3.8), Vector3(5.4, wall_h, 0.8), placeholder, true)
	var seal_door: Node3D = _spawn_glb(geo, root, "res://assets/models/ruins/magitek_seal_door.glb", "MagitekSealDoor", Vector3(0.0, 0.0, -3.8))
	var door_blocker: StaticBody3D = _add_wall_blocker(geo, root, "DoorBlocker", Vector3(0.0, 1.5, -3.8), Vector3(3.2, 3.0, 0.6))

	# Pitch-black Cutaway Caps & Outer Cutaway Skirt merged into 1 draw call (13 -> 1!)
	var cutaway_boxes: Array[Array] = [
		[Vector3(0.0, wall_h + 0.06, -24.0), Vector3(w + 0.8, 0.14, 0.7)],
		[Vector3(-8.0, wall_h + 0.06, center_z), Vector3(0.7, 0.14, d + 0.8)],
		[Vector3(8.0, wall_h + 0.06, center_z), Vector3(0.7, 0.14, d + 0.8)],
		[Vector3(-5.2, wall_h + 0.06, 9.8), Vector3(5.4, 0.14, 0.75)],
		[Vector3(5.2, wall_h + 0.06, 9.8), Vector3(5.4, 0.14, 0.75)],
		[Vector3(-5.2, wall_h + 0.06, -3.8), Vector3(5.4, 0.14, 0.9)],
		[Vector3(5.2, wall_h + 0.06, -3.8), Vector3(5.4, 0.14, 0.9)],
		[Vector3(0.0, 0.10, 18.2), Vector3(w + 1.2, 0.24, 0.45)],
		[Vector3(0.0, 0.0, 22.35), Vector3(w + 20.0, 0.12, 8.0)],
		[Vector3(0.0, -1.75, 18.42), Vector3(w + 20.0, 3.5, 0.18)],
		[Vector3(0.0, 0.0, -28.25), Vector3(w + 20.0, 0.12, 8.0)],
		[Vector3(-12.25, 0.0, center_z), Vector3(8.0, 0.12, d + 16.0)],
		[Vector3(12.25, 0.0, center_z), Vector3(8.0, 0.12, d + 16.0)],
	]
	_add_merged_boxes(geo, root, "CutawayMerged", cutaway_boxes, placeholder)

	# 4 Giant Spinning Gears
	var gear_script: Script = load("res://scenes/dungeon/SpinGear.gd") as Script
	var gear_cfg: Array[Array] = [
		["SpinGear_Div1L", Vector3(-4.5, 2.75, 10.25), 0.35],
		["SpinGear_Div1R", Vector3(4.5, 2.75, 10.25), -0.35],
		["SpinGear_ReactorL", Vector3(-4.8, 3.0, -23.55), 0.28],
		["SpinGear_ReactorR", Vector3(4.8, 3.0, -23.55), -0.28],
	]
	for ginfo: Array in gear_cfg:
		var gear: Node3D = _spawn_glb(geo, root, "res://assets/models/ruins/magitek_gear_wall.glb", str(ginfo[0]), ginfo[1] as Vector3)
		gear.set_script(gear_script)
		gear.set("spin_speed", float(ginfo[2]))
		gear.set("spin_axis", Vector3(0.0, 0.0, 1.0))

	# Magitek Pillars batched into MultiMeshInstance3D (30 -> 3 draw calls!) + Steam Vents
	var pillar_xfs: Array[Transform3D] = []
	for ppos: Vector3 in [
		Vector3(-6.8, 0.0, 16.5), Vector3(6.8, 0.0, 16.5),
		Vector3(-6.8, 0.0, 6.0), Vector3(6.8, 0.0, 6.0),
		Vector3(-6.8, 0.0, -1.2), Vector3(6.8, 0.0, -1.2),
		Vector3(-6.8, 0.0, -12.0), Vector3(6.8, 0.0, -12.0),
		Vector3(-6.8, 0.0, -21.0), Vector3(6.8, 0.0, -21.0),
	]:
		pillar_xfs.append(Transform3D(Basis.IDENTITY, ppos))
	_spawn_multimesh_glb(geo, root, "res://assets/models/ruins/magitek_pillar.glb", "RuinsPillarsMM", pillar_xfs, true)

	for vpos: Vector3 in [
		Vector3(-5.8, 0.0, 11.4), Vector3(5.8, 0.0, 11.4),
		Vector3(-5.8, 0.0, -15.5), Vector3(5.8, 0.0, -15.5),
	]:
		_spawn_glb(geo, root, "res://assets/models/ruins/steam_vent.glb", "SteamVent_%d_%d" % [int(vpos.x), int(vpos.z)], vpos)

	# Boss Reactor Dais at North Chamber
	_spawn_glb(geo, root, "res://assets/models/ruins/boss_reactor_dais.glb", "BossReactorDais", Vector3(0.0, 0.0, -17.5))

	# Battle Kit Architectural Depth batched into MultiMeshInstance3D (21 -> 3 draw calls!)
	var buttress_xfs: Array[Transform3D] = []
	for b_wall: Array in [
		["Buttress_BackL", Vector3(-3.2, 0.0, -23.6), Vector3.ZERO],
		["Buttress_BackC", Vector3(0.0, 0.0, -23.6), Vector3.ZERO],
		["Buttress_BackR", Vector3(3.2, 0.0, -23.6), Vector3.ZERO],
		["Buttress_SideW1", Vector3(-7.6, 0.0, -17.0), Vector3(0, 90, 0)],
		["Buttress_SideE1", Vector3(7.6, 0.0, -17.0), Vector3(0, -90, 0)],
		["Buttress_SideW2", Vector3(-7.6, 0.0, 1.5), Vector3(0, 90, 0)],
		["Buttress_SideE2", Vector3(7.6, 0.0, 1.5), Vector3(0, -90, 0)],
	]:
		var rot_v: Vector3 = b_wall[2] as Vector3
		var basis: Basis = Basis.from_euler(Vector3(deg_to_rad(rot_v.x), deg_to_rad(rot_v.y), deg_to_rad(rot_v.z)))
		buttress_xfs.append(Transform3D(basis, b_wall[1] as Vector3))
	_spawn_multimesh_glb(geo, root, "res://assets/models/battle_kit/battle_wall_buttress.glb", "RuinsButtressesMM", buttress_xfs, false)

	for br_pos: Array in [
		["RuinsBrazier_BossL", Vector3(-4.6, 0.0, -19.8)],
		["RuinsBrazier_BossR", Vector3(4.6, 0.0, -19.8)],
		["RuinsBrazier_ArenaL", Vector3(-4.6, 0.0, -0.5)],
		["RuinsBrazier_ArenaR", Vector3(4.6, 0.0, -0.5)],
	]:
		_spawn_glb(geo, root, "res://assets/models/battle_kit/battle_brazier_magitek.glb", str(br_pos[0]), br_pos[1] as Vector3)
		_add_omni(geo, root, "%sLight" % str(br_pos[0]), (br_pos[1] as Vector3) + Vector3(0.0, 1.85, 0.25), Color("#ff9838"), 1.65, 8.8, false)

	for c_cfg: Array in [
		["RuinsCrystal_BossNW", Vector3(-5.8, 0.0, -21.8), Vector3(0, 28, 0)],
		["RuinsCrystal_BossNE", Vector3(5.8, 0.0, -21.8), Vector3(0, -35, 0)],
		["RuinsCrystal_ArenaW", Vector3(-6.0, 0.0, 4.2), Vector3(0, 50, 0)],
	]:
		_spawn_glb(geo, root, "res://assets/models/battle_kit/battle_crystal_cluster.glb", str(c_cfg[0]), c_cfg[1] as Vector3, c_cfg[2] as Vector3)

	for db_cfg: Array in [
		["RuinsDebris_BossW", Vector3(-5.4, 0.0, -14.2), Vector3(0, 18, 0)],
		["RuinsDebris_BossE", Vector3(5.6, 0.0, -14.5), Vector3(0, -40, 0)],
		["RuinsDebris_ArenaE", Vector3(5.2, 0.0, 4.8), Vector3(0, 24, 0)],
	]:
		_set_shadow_recursive(_spawn_glb(geo, root, "res://assets/models/battle_kit/battle_stone_debris.glb", str(db_cfg[0]), db_cfg[1] as Vector3, db_cfg[2] as Vector3), false)

	# Contact AO, Arcane Seal, Cracks & Moss Decals in Magitek Ruins
	for dcfg: Array in [
		["AO_Tablet", Vector3(2.4, 0.0, 13.6), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_LeverW", Vector3(-5.2, 0.0, 3.0), Vector3(1.5, 0.35, 1.5), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_LeverE", Vector3(5.2, 0.0, 3.0), Vector3(1.5, 0.35, 1.5), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_LeverC", Vector3(0.0, 0.0, -0.5), Vector3(1.5, 0.35, 1.5), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_HealCrystal", Vector3(0.0, 0.0, -9.2), Vector3(2.2, 0.35, 2.2), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_SaveCrystal", Vector3(3.8, 0.0, -9.2), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_BossBrazierL", Vector3(-4.6, 0.0, -19.8), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_BossBrazierR", Vector3(4.6, 0.0, -19.8), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["Seal_ArenaMid", Vector3(0.0, 0.0, 1.8), Vector3(5.4, 0.35, 5.4), "res://assets/textures/decals/decal_arcane_seal.png", Vector3.ZERO],
		["Crack_BossW", Vector3(-3.6, 0.0, -14.8), Vector3(2.8, 0.35, 2.8), "res://assets/textures/decals/decal_battle_crack.png", Vector3.ZERO],
		["Crack_BossE", Vector3(3.8, 0.0, -15.4), Vector3(2.4, 0.35, 2.4), "res://assets/textures/decals/decal_battle_crack.png", Vector3.ZERO],
		["Damp_BossS", Vector3(0.8, 0.0, -13.0), Vector3(5.0, 0.35, 3.6), "res://assets/textures/decals/decal_damp_stain.png", Vector3.ZERO],
		["Moss_Div1L", Vector3(-5.0, 0.0, 10.6), Vector3(4.5, 0.35, 2.2), "res://assets/textures/decals/decal_moss_grime.png", Vector3.ZERO],
		["Moss_Div1R", Vector3(5.0, 0.0, 10.6), Vector3(4.5, 0.35, 2.2), "res://assets/textures/decals/decal_moss_grime.png", Vector3.ZERO],
		["AO_RuinsWallW", Vector3(-7.4, 0.0, 8.0), Vector3(16.0, 0.35, 1.1), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3(0, 90, 0)],
		["AO_RuinsWallE", Vector3(7.4, 0.0, 8.0), Vector3(16.0, 0.35, 1.1), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3(0, -90, 0)],
		["AO_RuinsWallBack", Vector3(0.0, 0.0, -23.4), Vector3(15.5, 0.35, 1.2), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3.ZERO],
	]:
		var rd_tex: String = str(dcfg[3])
		if ResourceLoader.exists(rd_tex):
			var rd: Decal = Decal.new()
			rd.name = str(dcfg[0])
			rd.position = dcfg[1] as Vector3
			rd.size = dcfg[2] as Vector3
			rd.rotation_degrees = dcfg[4] as Vector3
			rd.texture_albedo = load(rd_tex) as Texture2D
			rd.albedo_mix = 0.88
			rd.distance_fade_enabled = true
			rd.distance_fade_begin = 20.0
			rd.distance_fade_length = 5.0
			geo.add_child(rd)
			rd.owner = root

	# Rising Steam / Magitek Dust Motes (soft radial texture, zero square artifacts!)
	var dust: GPUParticles3D = GPUParticles3D.new()
	dust.name = "RuinsSteamMotes"
	dust.position = Vector3(0.0, 1.5, -2.0)
	dust.amount = 65
	dust.lifetime = 5.5
	dust.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pmat: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(6.8, 1.4, 18.0)
	pmat.gravity = Vector3(0.0, 0.14, 0.0)
	pmat.direction = Vector3(0.0, 1.0, 0.0)
	pmat.spread = 180.0
	pmat.initial_velocity_min = 0.04
	pmat.initial_velocity_max = 0.14
	var d_grad: Gradient = Gradient.new()
	d_grad.set_color(0, Color(0.56, 0.90, 1.0, 0.0))
	d_grad.add_point(0.28, Color(0.56, 0.90, 1.0, 0.45))
	d_grad.add_point(0.72, Color(0.95, 0.80, 0.56, 0.28))
	d_grad.set_color(d_grad.get_point_count() - 1, Color(0.56, 0.90, 1.0, 0.0))
	var d_gtex: GradientTexture1D = GradientTexture1D.new()
	d_gtex.gradient = d_grad
	pmat.color_ramp = d_gtex
	dust.process_material = pmat
	var qm: QuadMesh = QuadMesh.new()
	qm.size = Vector2(0.11, 0.11)
	var dmat: StandardMaterial3D = StandardMaterial3D.new()
	dmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dmat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	dmat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	dmat.vertex_color_use_as_albedo = true
	if ResourceLoader.exists("res://assets/textures/vfx/soft_mote.png"):
		dmat.albedo_texture = load("res://assets/textures/vfx/soft_mote.png") as Texture2D
	qm.material = dmat
	dust.draw_pass_1 = qm
	root.add_child(dust)
	dust.owner = root

	# Lighting (Strictly <= 3 shadowed lights total: Sun + GalleryKeyLight + ReactorBossLight!)
	_add_omni(geo, root, "EntranceLight", Vector3(0.0, 3.0, 14.0), Color("#7ac4ff"), 1.65, 12.0, false)
	_add_omni(geo, root, "GalleryKeyLight", Vector3(0.0, 3.8, 2.5), Color("#8ec8ff"), 1.95, 16.0, true)
	_add_omni(geo, root, "ChestAlcoveLight", Vector3(-4.8, 2.4, -14.8), Color("#ffd278"), 1.8, 8.5, false)
	_add_omni(geo, root, "CrystalGlowLight", Vector3(0.0, 2.4, -9.2), Color("#46d4ff"), 1.6, 8.5, false)
	_add_omni(geo, root, "ReactorBossLight", Vector3(0.0, 4.2, -16.5), Color("#62c4ff"), 1.85, 15.0, true)

	# Conduits connecting Levers -> Seal Door
	var conduits_w: Array[NodePath] = []
	for idx: int in range(3):
		var c1: Node3D = _spawn_glb(geo, root, "res://assets/models/ruins/energy_conduit_pipe.glb", "ConduitW_%d" % idx, Vector3(-4.2 + float(idx) * 1.4, 0.0, 1.5 - float(idx) * 1.6), Vector3(0, -35, 0))
		conduits_w.append(NodePath("../../WorldGeometry/%s" % c1.name))
	var conduits_e: Array[NodePath] = []
	for idx: int in range(3):
		var c2: Node3D = _spawn_glb(geo, root, "res://assets/models/ruins/energy_conduit_pipe.glb", "ConduitE_%d" % idx, Vector3(4.2 - float(idx) * 1.4, 0.0, 1.5 - float(idx) * 1.6), Vector3(0, 35, 0))
		conduits_e.append(NodePath("../../WorldGeometry/%s" % c2.name))
	var conduits_c: Array[NodePath] = []
	for idx: int in range(4):
		var c3: Node3D = _spawn_glb(geo, root, "res://assets/models/ruins/energy_conduit_pipe.glb", "ConduitC_%d" % idx, Vector3(0.0, 0.0, 3.6 - float(idx) * 1.9))
		conduits_c.append(NodePath("../../WorldGeometry/%s" % c3.name))

	# SpawnPoints
	var spawns: Node3D = Node3D.new()
	spawns.name = "SpawnPoints"
	root.add_child(spawns)
	spawns.owner = root
	var m_ent: Marker3D = Marker3D.new()
	m_ent.name = "spawn_entrance"
	m_ent.position = Vector3(0.0, 0.06, 15.2)
	spawns.add_child(m_ent)
	m_ent.owner = root

	# Interactables
	var inter: Node3D = Node3D.new()
	inter.name = "Interactables"
	root.add_child(inter)
	inter.owner = root

	# West exit doorway back to Outskirts / Valenfort
	_spawn_glb(geo, root, "res://assets/models/interiors/exit_doorway.glb", "ExitDoorModel", Vector3(-7.65, 0.0, 15.2), Vector3(0, 90, 0))
	var dp: Area3D = (load("res://scenes/world/DoorPortal.tscn") as PackedScene).instantiate() as Area3D
	dp.name = "PortalToOutskirts"
	dp.position = Vector3(-7.15, 0.0, 15.2)
	dp.set("target_scene", "res://scenes/world/OutskirtsRoad.tscn")
	dp.set("target_spawn_id", "spawn_from_village")
	dp.set("prompt_text", "[Enter / Clique] Sair para Estrada do Crepúsculo")
	inter.add_child(dp)
	dp.owner = root
	_add_omni(geo, root, "ExitMoonLight", Vector3(-6.8, 1.5, 15.2), Color("#7eb4ff"), 1.3, 4.5, false)

	var tablet: Area3D = (load("res://scenes/dungeon/StoneTablet.tscn") as PackedScene).instantiate() as Area3D
	tablet.name = "StoneTablet"
	tablet.position = Vector3(2.4, 0.0, 13.6)
	inter.add_child(tablet)
	tablet.owner = root

	# 3 Levers (Order: West=1 -> East=2 -> Center=3)
	var lev_w: Area3D = (load("res://scenes/dungeon/LeverSwitch.tscn") as PackedScene).instantiate() as Area3D
	lev_w.name = "LeverWest"
	lev_w.position = Vector3(-5.2, 0.0, 3.0)
	lev_w.set("lever_id", "west")
	lev_w.set("lever_label", "Alavanca do Fogo (Oeste)")
	lev_w.set("order_index", 1)
	lev_w.set("conduit_paths", conduits_w)
	inter.add_child(lev_w)
	lev_w.owner = root

	var lev_e: Area3D = (load("res://scenes/dungeon/LeverSwitch.tscn") as PackedScene).instantiate() as Area3D
	lev_e.name = "LeverEast"
	lev_e.position = Vector3(5.2, 0.0, 3.0)
	lev_e.set("lever_id", "east")
	lev_e.set("lever_label", "Alavanca do Raio (Leste)")
	lev_e.set("order_index", 2)
	lev_e.set("conduit_paths", conduits_e)
	inter.add_child(lev_e)
	lev_e.owner = root

	var lev_c: Area3D = (load("res://scenes/dungeon/LeverSwitch.tscn") as PackedScene).instantiate() as Area3D
	lev_c.name = "LeverCenter"
	lev_c.position = Vector3(0.0, 0.0, 4.8)
	lev_c.set("lever_id", "center")
	lev_c.set("lever_label", "Alavanca do Éter (Centro)")
	lev_c.set("order_index", 3)
	lev_c.set("conduit_paths", conduits_c)
	inter.add_child(lev_c)
	lev_c.owner = root

	# Legendary Chest using legendary_chest.glb + TreasureChest.gd
	var l_chest: Area3D = Area3D.new()
	l_chest.name = "Chest_LegendaryEclipse"
	l_chest.position = Vector3(-5.2, 0.0, -15.2)
	l_chest.rotation_degrees = Vector3(0.0, 35.0, 0.0)
	l_chest.set_script(load("res://scenes/world/TreasureChest.gd"))
	l_chest.set("chest_id", "ruins_legendary_eclipse")
	l_chest.set("region_id", "magitek_ruins")
	l_chest.set("item_id", "lamina_eclipse")
	l_chest.set("gold_reward", 0)
	inter.add_child(l_chest)
	l_chest.owner = root
	var lc_cs: CollisionShape3D = CollisionShape3D.new()
	lc_cs.name = "CollisionShape3D"
	var lc_sph: SphereShape3D = SphereShape3D.new()
	lc_sph.radius = 1.65
	lc_cs.shape = lc_sph
	lc_cs.position = Vector3(0.0, 0.45, 0.0)
	l_chest.add_child(lc_cs)
	lc_cs.owner = root
	_spawn_glb(l_chest, root, "res://assets/models/ruins/legendary_chest.glb", "ChestModel", Vector3.ZERO)
	var lc_lbl: Label3D = _make_prompt_label("[Enter] Abrir Baú Lendário", 1.5)
	l_chest.add_child(lc_lbl)
	lc_lbl.owner = root

	# Healing Crystal
	var crystal: Area3D = (load("res://scenes/dungeon/HealingCrystal.tscn") as PackedScene).instantiate() as Area3D
	crystal.name = "HealingCrystal"
	crystal.position = Vector3(0.0, 0.0, -9.2)
	inter.add_child(crystal)
	crystal.owner = root

	# Save Crystal beside Healing Crystal in Chamber 3
	var save_crys_r: Area3D = (load("res://scenes/world/SaveCrystal.tscn") as PackedScene).instantiate() as Area3D
	save_crys_r.name = "SaveCrystal"
	save_crys_r.position = Vector3(2.8, 0.0, -9.2)
	inter.add_child(save_crys_r)
	save_crys_r.owner = root

	# Boss Encounter Trigger on Reactor Dais
	var boss_trig: Area3D = Area3D.new()
	boss_trig.name = "BossTrigger"
	boss_trig.position = Vector3(0.0, 0.0, -17.5)
	boss_trig.set_script(load("res://scenes/dungeon/BossEncounterTrigger.gd"))
	boss_trig.set("boss_id", "colosso_magitek")
	boss_trig.set("battle_manager_path", NodePath("../../BattleManager"))
	var bt_cs: CollisionShape3D = CollisionShape3D.new()
	bt_cs.name = "CollisionShape3D"
	var bt_sph: SphereShape3D = SphereShape3D.new()
	bt_sph.radius = 2.8
	bt_cs.shape = bt_sph
	bt_cs.position = Vector3(0.0, 1.2, 0.0)
	boss_trig.add_child(bt_cs)
	var bt_mi: MeshInstance3D = MeshInstance3D.new()
	bt_mi.name = "SpriteMesh"
	boss_trig.add_child(bt_mi)
	var bt_lbl: Label3D = _make_prompt_label("[Enter] Enfrentar Colosso Magitek", 4.6)
	boss_trig.add_child(bt_lbl)
	inter.add_child(boss_trig)
	_set_owner_recursive(boss_trig, root)

	# Puzzle Controller
	var pctrl: Node = Node.new()
	pctrl.name = "RuinsPuzzleController"
	pctrl.set_script(load("res://scenes/dungeon/RuinsPuzzleController.gd"))
	pctrl.set("puzzle_id", "ruins_lever_seal")
	var lp_arr: Array[NodePath] = [
		NodePath("../Interactables/LeverWest"),
		NodePath("../Interactables/LeverEast"),
		NodePath("../Interactables/LeverCenter"),
	]
	pctrl.set("lever_paths", lp_arr)
	pctrl.set("seal_door_path", NodePath("../WorldGeometry/%s" % seal_door.name))
	pctrl.set("door_blocker_path", NodePath("../WorldGeometry/%s" % door_blocker.name))
	pctrl.set("camera_path", NodePath("../HD2DCamera"))
	root.add_child(pctrl)
	pctrl.owner = root

	# Arenas + BattleManager
	_add_arena(root, root, "BattleArena", Vector3(0.0, 0.0, 1.8), false)
	_add_arena(root, root, "BossArena", Vector3(0.0, 0.0, -17.5), true)

	var bm: Node = Node.new()
	bm.name = "BattleManager"
	bm.set_script(load("res://scenes/battle/BattleManager.gd"))
	root.add_child(bm)
	bm.owner = root

	# Player
	var player: Node3D = (load("res://scenes/characters/Player.tscn") as PackedScene).instantiate() as Node3D
	player.name = "Player"
	player.position = m_ent.position
	root.add_child(player)
	player.owner = root

	var p_fill: OmniLight3D = OmniLight3D.new()
	p_fill.name = "PlayerFillLight"
	p_fill.position = Vector3(0.0, 1.5, 1.2)
	p_fill.light_color = Color("#d8ecff")
	p_fill.light_energy = 0.55
	p_fill.omni_range = 4.2
	player.add_child(p_fill)
	p_fill.owner = root

	var cam: Camera3D = Camera3D.new()
	cam.name = "HD2DCamera"
	cam.set_script(load("res://scenes/characters/HD2DCamera.gd"))
	cam.set("base_fov", 34.0)
	cam.set("base_rotation_deg", Vector3(-24.0, 0.0, 0.0))
	cam.set("follow_offset", Vector3(0.0, 5.2, 10.2))
	cam.set("dof_near_dist", 6.5)
	cam.set("dof_far_dist", 22.0)
	cam.set("dof_amount", 0.09)
	cam.set("target_path", NodePath("../Player"))
	cam.current = true
	root.add_child(cam)
	cam.owner = root

	var ui_layer: CanvasLayer = CanvasLayer.new()
	ui_layer.name = "UILayer"
	ui_layer.layer = 1
	root.add_child(ui_layer)
	ui_layer.owner = root
	for p: String in [
		"res://ui/BattleHUD.tscn",
		"res://ui/EquipmentMenu.tscn",
		"res://ui/ShopMenu.tscn",
		"res://ui/WorldMap.tscn",
		"res://ui/NotificationPopup.tscn",
		"res://ui/DebugOverlay.tscn",
	]:
		var ui_inst: Control = (load(p) as PackedScene).instantiate() as Control
		ui_layer.add_child(ui_inst)
		ui_inst.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/world/MagitekRuins.tscn")
	root.free()
