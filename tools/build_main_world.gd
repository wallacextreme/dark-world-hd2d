extends RefCounted


func run() -> void:
	var root: Node3D = Node3D.new()
	root.name = "MainWorld"
	root.set_script(load("res://scenes/world/MainWorld.gd"))

	# 1. WorldEnvironment (ACES, Glow, SSAO, SSR, SDFGI, VolFog)
	var we: WorldEnvironment = WorldEnvironment.new()
	we.name = "WorldEnvironment"
	var env: Environment = Environment.new()
	var sky: Sky = Sky.new()
	var sky_mat: ProceduralSkyMaterial = ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.04, 0.06, 0.14)
	sky_mat.sky_horizon_color = Color(0.13, 0.18, 0.30)
	sky_mat.ground_bottom_color = Color(0.02, 0.03, 0.06)
	sky_mat.ground_horizon_color = Color(0.08, 0.11, 0.19)
	sky.sky_material = sky_mat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.30
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.96
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.26
	env.glow_intensity = 0.36
	env.glow_bloom = 0.09
	env.ssao_enabled = true
	env.ssao_radius = 0.90
	env.ssao_intensity = 1.55
	env.ssr_enabled = true
	env.ssr_max_steps = 24
	env.sdfgi_enabled = true
	env.sdfgi_cascades = 2
	env.sdfgi_min_cell_size = 0.35
	env.sdfgi_use_occlusion = false
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.015
	env.volumetric_fog_albedo = Color(0.35, 0.46, 0.68)
	we.environment = env
	root.add_child(we)
	we.owner = root

	# 2. Cool Moonlight DirectionalLight3D
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.name = "DirectionalLight3D"
	sun.light_color = Color("#6b8bbd")
	sun.light_energy = 0.58
	sun.shadow_enabled = true
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.2
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 32.0
	sun.directional_shadow_split_1 = 0.38
	sun.directional_shadow_fade_start = 0.82
	sun.rotation_degrees = Vector3(-42.0, -28.0, 0.0)
	root.add_child(sun)
	sun.owner = root

	# 3. VillageGeometry (~56m x 36m expanded Valenfort Village)
	var vg: Node3D = Node3D.new()
	vg.name = "VillageGeometry"
	root.add_child(vg)
	vg.owner = root

	var wet_shader: Shader = load("res://shaders/wet_cobblestone.gdshader") as Shader
	var wet_mat: ShaderMaterial = ShaderMaterial.new()
	wet_mat.shader = wet_shader
	wet_mat.set_shader_parameter("albedo_tex", load("res://assets/textures/cobblestone.png"))
	wet_mat.set_shader_parameter("normal_tex", load("res://assets/textures/cobblestone_normal.png"))
	wet_mat.set_shader_parameter("roughness_tex", load("res://assets/textures/cobblestone_roughness.png"))
	if ResourceLoader.exists("res://assets/textures/noise_cobble_lut.png"):
		wet_mat.set_shader_parameter("noise_lut", load("res://assets/textures/noise_cobble_lut.png"))
		wet_mat.set_shader_parameter("use_noise_lut", true)
	wet_mat.set_shader_parameter("use_world_space", true)
	wet_mat.set_shader_parameter("world_tile_scale", 0.34)
	wet_mat.set_shader_parameter("normal_strength", 0.40)
	wet_mat.set_shader_parameter("puddle_threshold", 0.64)
	wet_mat.set_shader_parameter("puddle_softness", 0.12)

	# West + Central Plaza ground (X = -26..+7.0, Z = -10..+14)
	_add_ground_slab(vg, root, "CobblestoneWestPlaza", Vector3(-9.5, -0.25, 2.0), Vector3(33.0, 0.5, 24.0), wet_mat)
	# East Canal District + Terrace (X = +12.2..+28, Z = -10..+14)
	_add_ground_slab(vg, root, "CobblestoneEastCanal", Vector3(20.1, -0.25, 2.0), Vector3(15.8, 0.5, 24.0), wet_mat)
	# Backdrop ground strip behind buildings
	_add_ground_slab(vg, root, "BackdropGround", Vector3(0.0, -0.35, -14.0), Vector3(64.0, 0.5, 16.0), _make_stone_mat(), false)

	# Canal centered at X = +9.6 (X = +7.0..+12.2)
	_add_ground_slab(vg, root, "CanalBed", Vector3(9.6, -1.85, 1.0), Vector3(6.2, 0.5, 36.0), _make_stone_mat(), false)
	_add_ground_slab(vg, root, "CanalWallWest", Vector3(6.92, -0.85, 1.0), Vector3(0.45, 1.7, 34.0), _make_stone_mat(), false)
	_add_ground_slab(vg, root, "CanalWallEast", Vector3(12.28, -0.85, 1.0), Vector3(0.45, 1.7, 34.0), _make_stone_mat(), false)

	var water_mi: MeshInstance3D = MeshInstance3D.new()
	water_mi.name = "CanalWater"
	water_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var water_plane: PlaneMesh = PlaneMesh.new()
	water_plane.size = Vector2(5.2, 34.0)
	water_plane.subdivide_width = 16
	water_plane.subdivide_depth = 52
	water_mi.mesh = water_plane
	water_mi.position = Vector3(9.6, -0.52, 1.0)
	var water_mat: ShaderMaterial = ShaderMaterial.new()
	water_mat.shader = load("res://shaders/realistic_water.gdshader") as Shader
	water_mat.set_shader_parameter("normal_map_a", load("res://assets/textures/water_normal_a.png"))
	water_mat.set_shader_parameter("normal_map_b", load("res://assets/textures/water_normal_b.png"))
	water_mi.material_override = water_mat
	vg.add_child(water_mi)
	water_mi.owner = root

	# Walkable boundaries + perimeter walls
	_add_invisible_wall(vg, root, "WallNorth", Vector3(1.0, 1.5, -5.6), Vector3(56.0, 3.5, 0.5))
	_add_invisible_wall(vg, root, "WallSouth", Vector3(1.0, 1.5, 13.0), Vector3(56.0, 3.5, 0.5))
	_add_invisible_wall(vg, root, "WallWest", Vector3(-25.2, 1.5, 2.0), Vector3(0.5, 3.5, 24.0))
	_add_invisible_wall(vg, root, "WallEast", Vector3(26.5, 1.5, 2.0), Vector3(0.5, 3.5, 24.0))
	_add_invisible_wall(vg, root, "CanalGuardN", Vector3(9.6, 1.0, -3.9), Vector3(5.2, 2.5, 4.0))
	_add_invisible_wall(vg, root, "CanalGuardS", Vector3(9.6, 1.0, 7.6), Vector3(5.2, 2.5, 11.4))

	# Stone Bridge spanning canal at X = +9.6, Z = 0.0
	_spawn_glb(vg, root, "res://assets/models/stone_bridge.glb", "StoneBridge", Vector3(9.6, -0.34, 0.0), Vector3.ZERO)

	# Central Plaza Fountain + South Village Gate
	_spawn_glb(vg, root, "res://assets/models/interiors/stone_fountain.glb", "PlazaFountain", Vector3(-0.8, 0.0, -0.6), Vector3.ZERO)
	_spawn_glb(vg, root, "res://assets/models/interiors/village_gate.glb", "SouthGateArch", Vector3(-0.8, 0.0, 11.8), Vector3.ZERO)

	# 4 Zone Buildings:
	# Commercial West: Blacksmith (house_a at -20.5) & Tavern/Inn (house_b at -12.5)
	_spawn_glb(vg, root, "res://assets/models/house_a.glb", "House_Blacksmith", Vector3(-20.5, 0.0, -7.2), Vector3(0, 4, 0))
	_spawn_glb(vg, root, "res://assets/models/house_b.glb", "House_Inn", Vector3(-12.5, 0.0, -7.4), Vector3(0, -2, 0))
	# Central North: Watchhouse / Guild Hall
	_spawn_glb(vg, root, "res://assets/models/house_a.glb", "House_CentralNorth", Vector3(-0.8, 0.0, -7.6), Vector3(0, 0, 0))
	# East Canal District: Library (house_b at +17.8) & East Villa
	_spawn_glb(vg, root, "res://assets/models/house_b.glb", "House_Library", Vector3(17.8, 0.0, -7.4), Vector3(0, 3, 0))
	_spawn_glb(vg, root, "res://assets/models/house_a.glb", "House_EastEnd", Vector3(23.8, 0.0, -6.8), Vector3(0, -7, 0))

	# Distant silhouette houses for Far DOF (shadow casting off — off-frustum/backdrop)
	_set_shadow_recursive(_spawn_glb(vg, root, "res://assets/models/house_b.glb", "DistantHouse1", Vector3(-16.0, 0.3, -13.6), Vector3(0, 8, 0)), false)
	_set_shadow_recursive(_spawn_glb(vg, root, "res://assets/models/house_b.glb", "DistantHouse2", Vector3(-4.2, 0.4, -14.0), Vector3(0, -4, 0)), false)
	_set_shadow_recursive(_spawn_glb(vg, root, "res://assets/models/house_a.glb", "DistantHouse3", Vector3(14.5, 0.3, -13.4), Vector3(0, -9, 0)), false)

	# Subtle blurred foreground eaves along far south corners
	_set_shadow_recursive(_spawn_glb(vg, root, "res://assets/models/house_a.glb", "ForegroundRoofLeft", Vector3(-7.4, -4.1, 13.5), Vector3(0, 7, 0)), false)
	_set_shadow_recursive(_spawn_glb(vg, root, "res://assets/models/house_b.glb", "ForegroundRoofRight", Vector3(5.6, -4.5, 13.5), Vector3(0, -6, 0)), false)

	# Props, Anvil outside Blacksmith, Signs, Trees
	_spawn_glb(vg, root, "res://assets/models/interiors/anvil.glb", "OutdoorSmithAnvil", Vector3(-17.4, 0.0, -3.9), Vector3(0, 20, 0))
	_spawn_glb(vg, root, "res://assets/models/props_barrel_crate.glb", "Props_PlazaW", Vector3(-5.8, 0.0, -3.5), Vector3(0, 18, 0))
	_spawn_glb(vg, root, "res://assets/models/props_barrel_crate.glb", "Props_Smith", Vector3(-22.8, 0.0, -3.8), Vector3(0, -14, 0))
	_spawn_glb(vg, root, "res://assets/models/props_barrel_crate.glb", "Props_EastTerrace", Vector3(22.4, 0.0, -3.6), Vector3(0, -22, 0))
	_spawn_glb(vg, root, "res://assets/models/shop_sign.glb", "ShopSign_Inn", Vector3(-14.6, 0.0, -4.4), Vector3(0, 6, 0))
	_spawn_glb(vg, root, "res://assets/models/shop_sign.glb", "ShopSign_Smith", Vector3(-18.2, 0.0, -4.4), Vector3(0, -8, 0))
	_spawn_glb(vg, root, "res://assets/models/shop_sign.glb", "ShopSign_Lib", Vector3(15.2, 0.0, -4.4), Vector3(0, -6, 0))
	_spawn_glb(vg, root, "res://assets/models/tree_stylized.glb", "Tree_West", Vector3(-24.0, 0.0, 2.2), Vector3(0, 15, 0))
	_spawn_glb(vg, root, "res://assets/models/tree_stylized.glb", "Tree_PlazaSW", Vector3(-6.2, 0.0, 7.6), Vector3(0, -25, 0))
	_spawn_glb(vg, root, "res://assets/models/tree_stylized.glb", "Tree_CanalN", Vector3(4.5, 0.0, -4.6), Vector3(0, -40, 0))
	_spawn_glb(vg, root, "res://assets/models/tree_stylized.glb", "Tree_East", Vector3(24.5, 0.0, 4.5), Vector3(0, 65, 0))

	# Contact AO & Moss Decals grounding plaza landmarks, trees & building facades
	for ao_item: Array in [
		["AO_Fountain", Vector3(-0.8, 0.0, -0.6), Vector3(4.6, 0.35, 4.6), "res://assets/textures/decals/decal_ao_round.png"],
		["Moss_Fountain", Vector3(-0.8, 0.0, -0.6), Vector3(4.9, 0.35, 4.9), "res://assets/textures/decals/decal_moss_grime.png"],
		["AO_SaveCrystal", Vector3(2.2, 0.0, -0.2), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_Anvil", Vector3(-17.4, 0.0, -3.9), Vector3(1.5, 0.35, 1.5), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_PropsPlazaW", Vector3(-5.8, 0.0, -3.5), Vector3(2.0, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_PropsSmith", Vector3(-22.8, 0.0, -3.8), Vector3(2.0, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_PropsEast", Vector3(22.4, 0.0, -3.6), Vector3(2.0, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_TreeW", Vector3(-24.0, 0.0, 2.2), Vector3(3.2, 0.35, 3.2), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_TreeSW", Vector3(-6.2, 0.0, 7.6), Vector3(3.2, 0.35, 3.2), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_TreeCN", Vector3(4.5, 0.0, -4.6), Vector3(3.2, 0.35, 3.2), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_TreeE", Vector3(24.5, 0.0, 4.5), Vector3(3.2, 0.35, 3.2), "res://assets/textures/decals/decal_ao_round.png"],
		["AO_FacadeSmith", Vector3(-20.5, 0.0, -5.2), Vector3(5.2, 0.35, 1.3), "res://assets/textures/decals/decal_ao_wall_seam.png"],
		["AO_FacadeInn", Vector3(-12.5, 0.0, -5.2), Vector3(5.6, 0.35, 1.3), "res://assets/textures/decals/decal_ao_wall_seam.png"],
		["AO_FacadeNorth", Vector3(-0.8, 0.0, -5.3), Vector3(5.2, 0.35, 1.3), "res://assets/textures/decals/decal_ao_wall_seam.png"],
		["AO_FacadeLib", Vector3(17.8, 0.0, -5.2), Vector3(5.6, 0.35, 1.3), "res://assets/textures/decals/decal_ao_wall_seam.png"],
		["AO_FacadeEast", Vector3(23.8, 0.0, -4.8), Vector3(5.0, 0.35, 1.3), "res://assets/textures/decals/decal_ao_wall_seam.png"],
	]:
		_add_decal(vg, root, str(ao_item[0]), ao_item[1] as Vector3, ao_item[2] as Vector3, str(ao_item[3]))

	# 4. Street Lamps + FlickerLight (max 3 shadowed OmniLights for Intel UHD 630 performance)
	var lights_node: Node3D = Node3D.new()
	lights_node.name = "StreetLights"
	root.add_child(lights_node)
	lights_node.owner = root

	var lamp_positions: Array[Dictionary] = [
		{"pos": Vector3(-19.5, 0.0, -3.4), "shadow": false},
		{"pos": Vector3(-11.5, 0.0, -3.4), "shadow": true},
		{"pos": Vector3(-3.8, 0.0, -3.2), "shadow": true},
		{"pos": Vector3(2.8, 0.0, 2.8), "shadow": false},
		{"pos": Vector3(6.2, 0.0, -2.2), "shadow": false},
		{"pos": Vector3(13.2, 0.0, -2.2), "shadow": true},
		{"pos": Vector3(19.5, 0.0, -3.4), "shadow": false},
		{"pos": Vector3(-4.2, 0.0, 9.8), "shadow": false},
		{"pos": Vector3(2.6, 0.0, 9.8), "shadow": false},
	]
	var lamp_transforms: Array[Transform3D] = []
	for idx: int in range(lamp_positions.size()):
		var cfg: Dictionary = lamp_positions[idx]
		var p: Vector3 = cfg["pos"] as Vector3
		lamp_transforms.append(Transform3D(Basis.IDENTITY, p))
		var omni: OmniLight3D = OmniLight3D.new()
		omni.name = "FlickerLamp_%d" % idx
		omni.set_script(load("res://scripts/world/FlickerLight.gd"))
		omni.position = p + Vector3(0.55, 2.75, 0.0)
		omni.light_color = Color("#ff9e44")
		omni.omni_range = 7.2
		omni.omni_attenuation = 1.55
		omni.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
		omni.shadow_enabled = bool(cfg["shadow"])
		omni.shadow_bias = 0.04
		omni.distance_fade_enabled = true
		omni.distance_fade_begin = 18.0
		omni.distance_fade_shadow = 14.0
		omni.distance_fade_length = 6.0
		lights_node.add_child(omni)
		omni.owner = root
	# Batch all 9 identical static street lamps into MultiMeshInstance3D (18 -> 2 draw calls)
	_spawn_multimesh_glb(vg, root, "res://assets/models/street_lamp.glb", "StreetLampsMM", lamp_transforms, true)

	# 5. Rain & Dust Particles
	var rain: GPUParticles3D = _make_rain_particles()
	root.add_child(rain)
	rain.owner = root
	var dust: GPUParticles3D = _make_dust_particles()
	root.add_child(dust)
	dust.owner = root

	# 6. SpawnPoints (exact door returns & gates)
	var spawns: Node3D = Node3D.new()
	spawns.name = "SpawnPoints"
	root.add_child(spawns)
	spawns.owner = root
	for sp_pair: Array in [
		["spawn_default", Vector3(-0.8, 0.06, 2.8)],
		["spawn_from_inn", Vector3(-12.5, 0.06, -3.0)],
		["spawn_from_blacksmith", Vector3(-20.5, 0.06, -2.8)],
		["spawn_from_library", Vector3(17.8, 0.06, -3.0)],
		["spawn_south_gate", Vector3(-0.8, 0.06, 9.4)],
	]:
		_add_marker(spawns, root, str(sp_pair[0]), sp_pair[1] as Vector3)

	# 7. Interactables (3 DoorPortals + South Gate Portal + 2 Village Chests)
	var inter: Node3D = Node3D.new()
	inter.name = "Interactables"
	root.add_child(inter)
	inter.owner = root

	var portal_scene: PackedScene = load("res://scenes/world/DoorPortal.tscn") as PackedScene
	for d_cfg: Array in [
		["Portal_Inn", Vector3(-12.5, 0.0, -4.6), "res://scenes/interiors/InteriorInn.tscn", "spawn_door", "[Enter] Entrar — Taverna da Bruma", false],
		["Portal_Blacksmith", Vector3(-20.5, 0.0, -4.4), "res://scenes/interiors/InteriorBlacksmith.tscn", "spawn_door", "[Enter] Entrar — Forja Magitek", false],
		["Portal_Library", Vector3(17.8, 0.0, -4.6), "res://scenes/interiors/InteriorLibrary.tscn", "spawn_door", "[Enter] Entrar — Biblioteca Rúnica", false],
		["Portal_Colosseum", Vector3(5.6, 0.0, 8.6), "res://scenes/world/ColosseumArena.tscn", "spawn_entrance", "[Enter] Coliseu dos Campeões", false],
		["Portal_SouthGate", Vector3(-0.8, 0.0, 11.2), "", "", "[Enter] Portão Sul — Mapa-Múndi", true],
	]:
		var dp: Area3D = portal_scene.instantiate() as Area3D
		dp.name = str(d_cfg[0])
		dp.position = d_cfg[1] as Vector3
		dp.set("target_scene", str(d_cfg[2]))
		dp.set("target_spawn_id", str(d_cfg[3]))
		dp.set("prompt_text", str(d_cfg[4]))
		dp.set("opens_world_map", bool(d_cfg[5]))
		inter.add_child(dp)
		dp.owner = root

	var chest_scene: PackedScene = load("res://scenes/world/TreasureChest.tscn") as PackedScene
	for c_cfg: Array in [
		["Chest_Plaza", Vector3(-5.2, 0.0, -2.5), 25.0, "village_plaza_chest", "valenfort_village", "", 180],
		["Chest_Canal", Vector3(13.6, 0.0, 3.8), -30.0, "village_canal_chest", "valenfort_village", "", 220],
	]:
		var ch: Area3D = chest_scene.instantiate() as Area3D
		ch.name = str(c_cfg[0])
		ch.position = c_cfg[1] as Vector3
		ch.rotation_degrees = Vector3(0.0, float(c_cfg[2]), 0.0)
		ch.set("chest_id", str(c_cfg[3]))
		ch.set("region_id", str(c_cfg[4]))
		ch.set("item_id", str(c_cfg[5]))
		ch.set("gold_reward", int(c_cfg[6]))
		inter.add_child(ch)
		ch.owner = root

	var save_crys: Area3D = (load("res://scenes/world/SaveCrystal.tscn") as PackedScene).instantiate() as Area3D
	save_crys.name = "SaveCrystal"
	save_crys.position = Vector3(2.2, 0.0, -0.2)
	inter.add_child(save_crys)
	save_crys.owner = root

	# 8. BattleArena on East Terrace (centered at 18.5, 0.0, 1.0)
	var arena: Node3D = Node3D.new()
	arena.name = "BattleArena"
	arena.position = Vector3(18.5, 0.0, 1.0)
	root.add_child(arena)
	arena.owner = root
	_add_marker(arena, root, "HeroSlot0", Vector3(1.85, 0.0, -1.75))
	_add_marker(arena, root, "HeroSlot1", Vector3(2.65, 0.0, -0.55))
	_add_marker(arena, root, "HeroSlot2", Vector3(3.45, 0.0, 0.65))
	_add_marker(arena, root, "HeroSlot3", Vector3(4.25, 0.0, 1.85))
	_add_marker(arena, root, "EnemySlot0", Vector3(-2.35, 0.0, -0.95))
	_add_marker(arena, root, "EnemySlot1", Vector3(-2.85, 0.0, 0.95))
	_add_marker(arena, root, "BattleCameraAnchor", Vector3(0.2, 4.3, 10.4))

	# Battle Kit Modular Staging around East Terrace Arena (non-blocking perimeter!)
	_spawn_glb(vg, root, "res://assets/models/battle_kit/battle_brazier_magitek.glb", "ArenaBrazier_W", Vector3(14.0, 0.0, -2.5), Vector3(0, 15, 0))
	_spawn_glb(vg, root, "res://assets/models/battle_kit/battle_brazier_magitek.glb", "ArenaBrazier_E", Vector3(23.2, 0.0, -2.1), Vector3(0, -18, 0))
	_spawn_glb(vg, root, "res://assets/models/battle_kit/battle_pillar_ruined.glb", "ArenaPillar_W", Vector3(13.8, 0.0, -3.5), Vector3(0, 22, 0))
	_spawn_glb(vg, root, "res://assets/models/battle_kit/battle_pillar_ruined.glb", "ArenaPillar_E", Vector3(23.5, 0.0, -3.4), Vector3(0, -14, 0))
	_spawn_glb(vg, root, "res://assets/models/battle_kit/battle_low_wall_bevel.glb", "ArenaWall_N", Vector3(17.8, 0.0, -3.8), Vector3(0, 0, 0))
	_set_shadow_recursive(_spawn_glb(vg, root, "res://assets/models/battle_kit/battle_stone_debris.glb", "ArenaDebris_SW", Vector3(14.0, 0.0, 4.2), Vector3(0, 38, 0)), false)
	_set_shadow_recursive(_spawn_glb(vg, root, "res://assets/models/battle_kit/battle_stone_debris.glb", "ArenaDebris_SE", Vector3(22.8, 0.0, 4.4), Vector3(0, -25, 0)), false)
	_spawn_glb(vg, root, "res://assets/models/battle_kit/battle_crystal_cluster.glb", "ArenaCrystal_NW", Vector3(13.4, 0.0, -2.2), Vector3(0, 30, 0))

	# Warm non-shadowed brazier glow pools framing the battle stage (warm-vs-cool chiaroscuro!)
	for b_pair: Array in [
		["ArenaBrazierLight_W", Vector3(14.3, 1.85, -2.4)],
		["ArenaBrazierLight_E", Vector3(22.6, 1.85, -2.2)],
	]:
		var bl: OmniLight3D = OmniLight3D.new()
		bl.name = str(b_pair[0])
		bl.set_script(load("res://scripts/world/FlickerLight.gd"))
		bl.position = b_pair[1] as Vector3
		bl.light_color = Color("#ff9c42")
		bl.light_energy = 1.65
		bl.omni_range = 8.2
		bl.omni_attenuation = 1.45
		bl.shadow_enabled = false
		lights_node.add_child(bl)
		bl.owner = root

	# Floor Decals on East Terrace BattleArena to break stone repetition
	for ad: Array in [
		["ArenaScuff_Center", Vector3(18.5, 0.0, 1.0), Vector3(6.8, 0.35, 4.8), "res://assets/textures/decals/decal_arena_scuff.png", 0.72],
		["ArenaCrack_W", Vector3(16.2, 0.0, 0.8), Vector3(2.8, 0.35, 2.8), "res://assets/textures/decals/decal_battle_crack.png", 0.68],
		["ArenaCrack_E", Vector3(20.6, 0.0, 1.9), Vector3(2.4, 0.35, 2.4), "res://assets/textures/decals/decal_battle_crack.png", 0.62],
		["ArenaDamp_Mid", Vector3(18.0, 0.0, 2.6), Vector3(4.5, 0.35, 3.4), "res://assets/textures/decals/decal_damp_stain.png", 0.65],
		["ArenaMoss_N", Vector3(17.6, 0.0, -2.9), Vector3(5.2, 0.35, 2.0), "res://assets/textures/decals/decal_moss_grime.png", 0.75],
		["ArenaAO_BrazierW", Vector3(14.3, 0.0, -2.5), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", 0.88],
		["ArenaAO_BrazierE", Vector3(22.6, 0.0, -2.3), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", 0.88],
		["ArenaAO_PillarW", Vector3(13.8, 0.0, -3.5), Vector3(2.0, 0.35, 2.0), "res://assets/textures/decals/decal_ao_round.png", 0.88],
		["ArenaAO_PillarE", Vector3(23.5, 0.0, -3.4), Vector3(2.0, 0.35, 2.0), "res://assets/textures/decals/decal_ao_round.png", 0.88],
	]:
		_add_decal(vg, root, str(ad[0]), ad[1] as Vector3, ad[2] as Vector3, str(ad[3]), float(ad[4]))

	# Subtle volumetric god rays descending onto the battle stage (hidden in Leve F1!)
	_add_god_ray(arena, root, "BattleGodRay_0", Vector3(-1.8, 3.6, -1.2), Vector3(-18.0, 0.0, 14.0), Color(1.0, 0.82, 0.50), 0.075, 0.9, 2.2, 7.6)
	_add_god_ray(arena, root, "BattleGodRay_1", Vector3(2.1, 3.8, -0.8), Vector3(-14.0, 0.0, -10.0), Color(1.0, 0.84, 0.56), 0.065, 0.8, 2.0, 7.8)

	var arena_key: OmniLight3D = OmniLight3D.new()
	arena_key.name = "ArenaKeyLight"
	arena_key.position = Vector3(1.8, 3.0, 2.6)
	arena_key.light_color = Color("#ffd096")
	arena_key.light_energy = 1.48
	arena_key.omni_range = 12.5
	arena_key.shadow_enabled = false
	arena.add_child(arena_key)
	arena_key.owner = root

	var enemy_fill: OmniLight3D = OmniLight3D.new()
	enemy_fill.name = "ArenaEnemyFillLight"
	enemy_fill.position = Vector3(-1.4, 2.4, 2.5)
	enemy_fill.light_color = Color("#ffd9a8")
	enemy_fill.light_energy = 1.90
	enemy_fill.omni_range = 9.5
	enemy_fill.shadow_enabled = false
	arena.add_child(enemy_fill)
	enemy_fill.owner = root

	var arena_rim: OmniLight3D = OmniLight3D.new()
	arena_rim.name = "ArenaRimLight"
	arena_rim.position = Vector3(0.0, 3.6, -3.2)
	arena_rim.light_color = Color("#7caeff")
	arena_rim.light_energy = 1.05
	arena_rim.omni_range = 14.0
	arena_rim.shadow_enabled = false
	arena.add_child(arena_rim)
	arena_rim.owner = root

	var bm: Node = Node.new()
	bm.name = "BattleManager"
	bm.set_script(load("res://scenes/battle/BattleManager.gd"))
	root.add_child(bm)
	bm.owner = root

	# 9. Player + HD2DCamera
	var player: Node3D = (load("res://scenes/characters/Player.tscn") as PackedScene).instantiate() as Node3D
	player.name = "Player"
	player.position = Vector3(-0.8, 0.06, 2.8)
	root.add_child(player)
	player.owner = root

	var p_fill: OmniLight3D = OmniLight3D.new()
	p_fill.name = "PlayerFillLight"
	p_fill.position = Vector3(0.0, 1.4, 1.3)
	p_fill.light_color = Color("#ffe6c8")
	p_fill.light_energy = 0.50
	p_fill.omni_range = 3.8
	p_fill.shadow_enabled = false
	player.add_child(p_fill)
	p_fill.owner = root

	var cam: Camera3D = Camera3D.new()
	cam.name = "HD2DCamera"
	cam.set_script(load("res://scenes/characters/HD2DCamera.gd"))
	cam.set("target_path", NodePath("../Player"))
	cam.current = true
	root.add_child(cam)
	cam.owner = root

	# 10. NPCs
	var npcs_node: Node3D = Node3D.new()
	npcs_node.name = "NPCs"
	root.add_child(npcs_node)
	npcs_node.owner = root

	var npc_scene: PackedScene = load("res://scenes/characters/NPC.tscn") as PackedScene
	var npc1: Node3D = npc_scene.instantiate() as Node3D
	npc1.name = "NPC_Alden"
	npc1.position = Vector3(-3.8, 0.0, 1.8)
	npc1.set("npc_name", "Mercador Alden")
	npc1.set("dialogue_text", "Valenfort tem tudo: a Forja e a Taverna ficam a oeste; atravesse a ponte a leste para a Biblioteca.\nPressione [M] para abrir o Mapa-Múndi ou vá ao Portão Sul!")
	npc1.set("sprite_key", "npc_villager")
	npcs_node.add_child(npc1)
	npc1.owner = root

	var npc2: Node3D = npc_scene.instantiate() as Node3D
	npc2.name = "NPC_Mirelle"
	npc2.position = Vector3(13.8, 0.0, -0.8)
	npc2.set("npc_name", "Guarda Mirelle")
	npc2.set("dialogue_text", "As poças refletem magia elemental! Experimente novas armas compradas na Forja de Borin para quebrar escudos.")
	npc2.set("sprite_key", "npc_guard")
	npc2.set("flip_sprite", true)
	npcs_node.add_child(npc2)
	npc2.owner = root

	# 11. UILayer
	var ui_layer: CanvasLayer = CanvasLayer.new()
	ui_layer.name = "UILayer"
	ui_layer.layer = 1
	root.add_child(ui_layer)
	ui_layer.owner = root
	for ui_path: String in [
		"res://ui/BattleHUD.tscn",
		"res://ui/EquipmentMenu.tscn",
		"res://ui/ShopMenu.tscn",
		"res://ui/WorldMap.tscn",
		"res://ui/NotificationPopup.tscn",
		"res://ui/DebugOverlay.tscn"
	]:
		var ui_inst: Control = (load(ui_path) as PackedScene).instantiate() as Control
		ui_layer.add_child(ui_inst)
		ui_inst.owner = root

	var packed: PackedScene = PackedScene.new()
	var err: Error = packed.pack(root)
	if err != OK:
		push_error("Failed to pack MainWorld.tscn: %d" % err)
		return
	ResourceSaver.save(packed, "res://scenes/world/MainWorld.tscn")
	print("[OK] Built and saved expanded Valenfort res://scenes/world/MainWorld.tscn")
	root.free()


func _make_stone_mat() -> StandardMaterial3D:
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/textures/stone_wall.png") as Texture2D
	m.normal_enabled = true
	m.normal_texture = load("res://assets/textures/stone_wall_normal.png") as Texture2D
	m.normal_scale = 0.35
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	m.uv1_scale = Vector3(6.0, 6.0, 1.0)
	return m


func _add_ground_slab(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3, mat: Material, cast_sh: bool = true) -> void:
	var sb: StaticBody3D = StaticBody3D.new()
	sb.name = node_name
	sb.position = pos
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = "%sMesh" % node_name
	var box: BoxMesh = BoxMesh.new()
	box.size = sz
	mi.mesh = box
	mi.material_override = mat
	if not cast_sh:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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


func _add_invisible_wall(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3) -> void:
	var sb: StaticBody3D = StaticBody3D.new()
	sb.name = node_name
	sb.position = pos
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "Collision"
	var shape: BoxShape3D = BoxShape3D.new()
	shape.size = sz
	cs.shape = shape
	sb.add_child(cs)
	parent.add_child(sb)
	sb.owner = owner_node
	cs.owner = owner_node


func _spawn_glb(parent: Node3D, owner_node: Node, path: String, node_name: String, pos: Vector3, rot_deg: Vector3) -> Node3D:
	var scene: PackedScene = load(path) as PackedScene
	var inst: Node3D = scene.instantiate() as Node3D
	inst.name = node_name
	inst.position = pos
	inst.rotation_degrees = rot_deg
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
		if "lamp_glass" in nlow or "conduitcyan" in nlow or "glow" in nlow:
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


func _set_owner_recursive(node: Node, owner_node: Node) -> void:
	node.owner = owner_node
	for child: Node in node.get_children():
		_set_owner_recursive(child, owner_node)


func _add_marker(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3) -> void:
	var m: Marker3D = Marker3D.new()
	m.name = node_name
	m.position = pos
	parent.add_child(m)
	m.owner = owner_node


func _add_decal(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3, tex_path: String, mix_val: float = 0.85) -> void:
	if not ResourceLoader.exists(tex_path):
		return
	var d: Decal = Decal.new()
	d.name = node_name
	d.position = pos
	d.size = sz
	d.texture_albedo = load(tex_path) as Texture2D
	d.albedo_mix = mix_val
	d.distance_fade_enabled = true
	d.distance_fade_begin = 22.0
	d.distance_fade_length = 6.0
	parent.add_child(d)
	d.owner = owner_node


func _add_god_ray(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, rot_deg: Vector3, col: Color, alpha_val: float, r_top: float, r_bot: float, height: float) -> void:
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = node_name
	var cyl: CylinderMesh = CylinderMesh.new()
	cyl.top_radius = r_top
	cyl.bottom_radius = r_bot
	cyl.height = height
	cyl.radial_segments = 16
	cyl.rings = 1
	cyl.cap_top = false
	cyl.cap_bottom = false
	mi.mesh = cyl
	mi.position = pos
	mi.rotation_degrees = rot_deg
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var smat: ShaderMaterial = ShaderMaterial.new()
	smat.shader = load("res://shaders/god_ray.gdshader") as Shader
	smat.set_shader_parameter("ray_color", col)
	smat.set_shader_parameter("ray_alpha", alpha_val)
	smat.set_shader_parameter("edge_power", 2.6)
	mi.material_override = smat
	parent.add_child(mi)
	mi.owner = owner_node


func _make_rain_particles() -> GPUParticles3D:
	var gpu: GPUParticles3D = GPUParticles3D.new()
	gpu.name = "RainParticles"
	gpu.position = Vector3(0.0, 9.0, 2.0)
	gpu.amount = 480
	gpu.lifetime = 1.1
	gpu.preprocess = 1.0
	gpu.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	gpu.visibility_aabb = AABB(Vector3(-28, -12, -16), Vector3(56, 14, 32))

	var pmat: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(26.0, 0.5, 14.0)
	pmat.direction = Vector3(-0.14, -1.0, 0.05)
	pmat.spread = 3.0
	pmat.initial_velocity_min = 12.0
	pmat.initial_velocity_max = 15.0
	pmat.gravity = Vector3(0.0, -4.0, 0.0)
	gpu.process_material = pmat

	var mesh: QuadMesh = QuadMesh.new()
	mesh.size = Vector2(0.014, 0.36)
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(0.68, 0.80, 0.98, 0.28)
	mesh.material = mat
	gpu.draw_pass_1 = mesh
	return gpu


func _make_dust_particles() -> GPUParticles3D:
	var gpu: GPUParticles3D = GPUParticles3D.new()
	gpu.name = "DustParticles"
	gpu.position = Vector3(0.0, 1.8, 1.0)
	gpu.amount = 96
	gpu.lifetime = 4.8
	gpu.preprocess = 2.0
	gpu.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	gpu.visibility_aabb = AABB(Vector3(-28, -3, -14), Vector3(56, 7, 28))

	var pmat: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(24.0, 1.6, 10.0)
	pmat.direction = Vector3(0.2, 0.4, 0.0)
	pmat.spread = 45.0
	pmat.initial_velocity_min = 0.14
	pmat.initial_velocity_max = 0.38
	pmat.gravity = Vector3(0.0, 0.04, 0.0)
	var grad: Gradient = Gradient.new()
	grad.set_color(0, Color(1.0, 0.82, 0.50, 0.0))
	grad.add_point(0.28, Color(1.0, 0.84, 0.54, 0.46))
	grad.add_point(0.72, Color(1.0, 0.78, 0.46, 0.34))
	grad.set_color(grad.get_point_count() - 1, Color(1.0, 0.76, 0.44, 0.0))
	var gtex: GradientTexture1D = GradientTexture1D.new()
	gtex.gradient = grad
	pmat.color_ramp = gtex
	gpu.process_material = pmat

	var mesh: QuadMesh = QuadMesh.new()
	mesh.size = Vector2(0.11, 0.11)
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.vertex_color_use_as_albedo = true
	if ResourceLoader.exists("res://assets/textures/vfx/soft_mote.png"):
		mat.albedo_texture = load("res://assets/textures/vfx/soft_mote.png") as Texture2D
	else:
		mat.albedo_color = Color(1.0, 0.84, 0.52, 0.42)
	mesh.material = mat
	gpu.draw_pass_1 = mesh
	return gpu
