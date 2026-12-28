extends RefCounted

const MODELS := {
	"Arcade": preload("res://assets/models/districts/Arcade.res"),
	"Oculus": preload("res://assets/models/districts/Oculus.res"),
	"Guild": preload("res://assets/models/districts/Guild.res"),
	"Relay": preload("res://assets/models/districts/Relay.res"),
	"Geode": preload("res://assets/models/districts/Geode.res"),
	"Spire": preload("res://assets/models/districts/Spire.res"),
	"Vintner": preload("res://assets/models/districts/Vintner.res"),
	"Fence": preload("res://assets/models/districts/Fence.res"),
	"Wayside": preload("res://assets/models/districts/Wayside.res"),
	"Seal": preload("res://assets/models/districts/Seal.res"),
	"Herbs": preload("res://assets/models/valenfort/Herbs.res"),
	"Urn": preload("res://assets/models/valenfort/Urn.res"),
	"Linden": preload("res://assets/models/valenfort/Linden.res"),
}
const GROVE := {
	"ChapelBrace": preload("res://assets/models/lumen/ChapelBrace.res"),
	"CopperBrace": preload("res://assets/models/lumen/CopperBrace.res"),
	"DawnWindow": preload("res://assets/models/lumen/DawnWindow.res"),
	"IceBrace": preload("res://assets/models/lumen/IceBrace.res"),
	"OakBrace": preload("res://assets/models/lumen/OakBrace.res"),
	"PearlBrace": preload("res://assets/models/lumen/PearlBrace.res"),
	"SpireRow": preload("res://assets/models/lumen/SpireRow.res"),
	"TideWindow": preload("res://assets/models/lumen/TideWindow.res"),
	"Willow": preload("res://assets/models/understory/Willow.res"),
	"Barley": preload("res://assets/models/understory/Barley.res"),
	"ClayUrn": preload("res://assets/models/understory/ClayUrn.res"),
	"Foxglove": preload("res://assets/models/understory/Foxglove.res"),
	"Ghostbell": preload("res://assets/models/understory/Ghostbell.res"),
	"JadeUrn": preload("res://assets/models/understory/JadeUrn.res"),
	"MoonCage": preload("res://assets/models/understory/MoonCage.res"),
	"SunCage": preload("res://assets/models/understory/SunCage.res"),
	"Tendril": preload("res://assets/models/understory/Tendril.res"),
	"Enamel": preload("res://assets/models/patina/Enamel.res"),
	"Casement": preload("res://assets/models/patina/Casement.res"),
	"MakerSign": preload("res://assets/models/patina/MakerSign.res"),
	"Pediment": preload("res://assets/models/patina/Pediment.res"),
	"SeaWall": preload("res://assets/models/patina/SeaWall.res"),
	"Hawser": preload("res://assets/models/vesper/Hawser.res"),
	"Counter": preload("res://assets/models/vesper/Counter.res"),
	"Viaduct": preload("res://assets/models/vesper/Viaduct.res"),
	"ApothecaryBay": preload("res://assets/models/vesper/ApothecaryBay.res"),
	"Climber": preload("res://assets/models/vesper/Climber.res"),
	"GuildPortal": preload("res://assets/models/vesper/GuildPortal.res"),
	"OldQuay": preload("res://assets/models/vesper/OldQuay.res"),
	"QuayVault": preload("res://assets/models/vesper/QuayVault.res"),
	"ReedBank": preload("res://assets/models/vesper/ReedBank.res"),
	"Skylight": preload("res://assets/models/vesper/Skylight.res"),
	"Wisteria": preload("res://assets/models/vesper/Wisteria.res"),
	"Boss": preload("res://assets/models/gilded/Boss.res"),
	"LampStandard": preload("res://assets/models/gilded/LampStandard.res"),
	"ClaySlate": preload("res://assets/models/gilded/ClaySlate.res"),
	"IndigoSlate": preload("res://assets/models/gilded/IndigoSlate.res"),
	"BorderFlowers": preload("res://assets/models/gilded/BorderFlowers.res"),
	"Catch": preload("res://assets/models/gilded/Catch.res"),
	"Damascene": preload("res://assets/models/gilded/Damascene.res"),
	"EmberCrown": preload("res://assets/models/gilded/EmberCrown.res"),
	"Fanlights": preload("res://assets/models/gilded/Fanlights.res"),
	"GasLamp": preload("res://assets/models/gilded/GasLamp.res"),
	"LimeCrown": preload("res://assets/models/gilded/LimeCrown.res"),
	"ScarletDoor": preload("res://assets/models/gilded/ScarletDoor.res"),
	"Tackle": preload("res://assets/models/gilded/Tackle.res"),
	"Brocade": preload("res://assets/models/filigree/Brocade.res"),
	"Coil": preload("res://assets/models/filigree/Coil.res"),
	"Festoon": preload("res://assets/models/filigree/Festoon.res"),
	"Lilies": preload("res://assets/models/filigree/Lilies.res"),
	"Rigging": preload("res://assets/models/filigree/Rigging.res"),
	"RoseArch": preload("res://assets/models/filigree/RoseArch.res"),
	"Seine": preload("res://assets/models/filigree/Seine.res"),
	"Valance": preload("res://assets/models/filigree/Valance.res"),
	"Aster": preload("res://assets/models/arcades/Aster.res"),
	"Dyers": preload("res://assets/models/arcades/Dyers.res"),
	"DyeVats": preload("res://assets/models/arcades/DyeVats.res"),
	"MoonGate": preload("res://assets/models/arcades/MoonGate.res"),
	"SilkHall": preload("res://assets/models/arcades/SilkHall.res"),
	"BlueEntry": preload("res://assets/models/loft/BlueEntry.res"),
	"Boiler": preload("res://assets/models/loft/Boiler.res"),
	"Hopper": preload("res://assets/models/loft/Hopper.res"),
	"LeafEntry": preload("res://assets/models/loft/LeafEntry.res"),
	"RedEntry": preload("res://assets/models/loft/RedEntry.res"),
	"Spur": preload("res://assets/models/loft/Spur.res"),
	"Trellis": preload("res://assets/models/loft/Trellis.res"),
	"FernFan": preload("res://assets/models/thaw/FernFan.res"),
	"GlassArcade": preload("res://assets/models/thaw/GlassArcade.res"),
	"Holly": preload("res://assets/models/thaw/Holly.res"),
	"Mill": preload("res://assets/models/thaw/Mill.res"),
	"Rowan": preload("res://assets/models/thaw/Rowan.res"),
	"Sails": preload("res://assets/models/thaw/Sails.res"),
	"WildAsh": preload("res://assets/models/thaw/WildAsh.res"),
	"Dome": preload("res://assets/models/alpine/Dome.res"),
	"Refractor": preload("res://assets/models/alpine/Refractor.res"),
	"Bunks": preload("res://assets/models/alpine/Bunks.res"),
	"Carillon": preload("res://assets/models/alpine/Carillon.res"),
	"Drift": preload("res://assets/models/alpine/Drift.res"),
	"Frost": preload("res://assets/models/alpine/Frost.res"),
	"Lodge": preload("res://assets/models/alpine/Lodge.res"),
	"LogHouse": preload("res://assets/models/alpine/LogHouse.res"),
	"SnowFir": preload("res://assets/models/alpine/SnowFir.res"),
	"Summits": preload("res://assets/models/alpine/Summits.res"),
	"Chimes": preload("res://assets/models/deep/Chimes.res"),
	"FloodArch": preload("res://assets/models/deep/FloodArch.res"),
	"SeaBloom": preload("res://assets/models/deep/SeaBloom.res"),
	"Sluice": preload("res://assets/models/deep/Sluice.res"),
	"TideRose": preload("res://assets/models/deep/TideRose.res"),
	"Turbine": preload("res://assets/models/deep/Turbine.res"),
	"Chart": preload("res://assets/models/lanes/Chart.res"),
	"ClockHouse": preload("res://assets/models/lanes/ClockHouse.res"),
	"Clocks": preload("res://assets/models/lanes/Clocks.res"),
	"GreenHouse": preload("res://assets/models/lanes/GreenHouse.res"),
	"Loom": preload("res://assets/models/lanes/Loom.res"),
	"PilotHouse": preload("res://assets/models/lanes/PilotHouse.res"),
	"Remedies": preload("res://assets/models/lanes/Remedies.res"),
	"WeaverHouse": preload("res://assets/models/lanes/WeaverHouse.res"),
	"Beacon": preload("res://assets/models/harbor/Beacon.res"),
	"Cutter": preload("res://assets/models/harbor/Cutter.res"),
	"Derrick": preload("res://assets/models/harbor/Derrick.res"),
	"Freight": preload("res://assets/models/harbor/Freight.res"),
	"Jetty": preload("res://assets/models/harbor/Jetty.res"),
	"Pennants": preload("res://assets/models/harbor/Pennants.res"),
	"Aqueduct": preload("res://assets/models/vista/Aqueduct.res"),
	"Basalt": preload("res://assets/models/vista/Basalt.res"),
	"Belfry": preload("res://assets/models/vista/Belfry.res"),
	"Cellar": preload("res://assets/models/vista/Cellar.res"),
	"FirRidge": preload("res://assets/models/vista/FirRidge.res"),
	"Folio": preload("res://assets/models/vista/Folio.res"),
	"Gable": preload("res://assets/models/vista/Gable.res"),
	"Hood": preload("res://assets/models/vista/Hood.res"),
	"Lancet": preload("res://assets/models/vista/Lancet.res"),
	"Tribune": preload("res://assets/models/vista/Tribune.res"),
	"Candles": preload("res://assets/models/artisan/Candles.res"),
	"Compass": preload("res://assets/models/artisan/Compass.res"),
	"Flax": preload("res://assets/models/artisan/Flax.res"),
	"Laurel": preload("res://assets/models/artisan/Laurel.res"),
	"LeafFall": preload("res://assets/models/artisan/LeafFall.res"),
	"Market": preload("res://assets/models/artisan/Market.res"),
	"Mycelium": preload("res://assets/models/artisan/Mycelium.res"),
	"Orrery": preload("res://assets/models/artisan/Orrery.res"),
	"Outcrop": preload("res://assets/models/artisan/Outcrop.res"),
	"Plinth": preload("res://assets/models/artisan/Plinth.res"),
	"Roofline": preload("res://assets/models/artisan/Roofline.res"),
	"Tools": preload("res://assets/models/artisan/Tools.res"),
	"Beam": preload("res://assets/models/grove/Beam.res"),
	"Bracken": preload("res://assets/models/grove/Bracken.res"),
	"Dormer": preload("res://assets/models/grove/Dormer.res"),
	"Elm": preload("res://assets/models/grove/Elm.res"),
	"Ivy": preload("res://assets/models/grove/Ivy.res"),
	"Lantern": preload("res://assets/models/grove/Lantern.res"),
	"Parapet": preload("res://assets/models/grove/Parapet.res"),
	"Pier": preload("res://assets/models/grove/Pier.res"),
	"Sedge": preload("res://assets/models/grove/Sedge.res"),
	"Vault": preload("res://assets/models/grove/Vault.res"),
}
static var grove_material: ShaderMaterial
static var tiles: ShaderMaterial
static var paint: ShaderMaterial
static var velvet: ShaderMaterial
var shelter := 1.0
var root: Node3D
var accent := Color("#57eaff")


func _init(parent: Node3D) -> void:
	root = parent
	if paint == null:
		grove_material = ShaderMaterial.new()
		grove_material.shader = preload("res://shaders/grove.gdshader")
		paint = ShaderMaterial.new()
		paint.shader = preload("res://shaders/districts.gdshader")
		velvet = ShaderMaterial.new()
		velvet.shader = preload("res://shaders/valenfort.gdshader")
		velvet.set_shader_parameter("cloth", true)
		var weather := preload("res://assets/models/vista/Weather.res")
		grove_material.set_shader_parameter("weather",weather)
		paint.set_shader_parameter("weather",weather)
		tiles = ShaderMaterial.new()
		tiles.shader = preload("res://shaders/tessera.gdshader")
		tiles.set_shader_parameter("weather",weather)


func put(key: String, x: float, y: float, z: float, size := 1.0, yaw := 0.0) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.name = key
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visibility_range_end = 29.0
	m.position = Vector3(x,y,z)
	m.rotation.y = yaw
	m.scale = Vector3.ONE * size
	if GROVE.has(key):
		m.mesh = GROVE[key]
		m.material_override = grove_material
		m.extra_cull_margin = 0.16
		var tone := sin(x*5.78+z*1.74)
		m.set_instance_shader_parameter("hue", Vector3(1.0+tone*.39,1.0+tone*.09,1.0-tone*.34))
		m.set_instance_shader_parameter("shelter", shelter)
		if key in ["Pediment","Casement","MakerSign","SeaWall","ApothecaryBay","Climber","GuildPortal","Skylight","Wisteria","QuayVault","Fanlights","ScarletDoor","Tackle","Catch","LimeCrown","EmberCrown","Festoon","RoseArch","Brocade","Valance","Dyers","DyeVats","SilkHall","MoonGate","Aster","Mill","Sails","GlassArcade","Hopper","Boiler","Trellis","Spur","RedEntry","BlueEntry","LeafEntry"]:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if key == "Sails":
			m.set_instance_shader_parameter("wheel",.46)
			m.extra_cull_margin = 1.25
		if key == "Turbine":
			m.set_instance_shader_parameter("wheel",0.32 if x > 0 else -0.32)
			m.extra_cull_margin = .48
		if key == "Orrery":
			m.set_instance_shader_parameter("spin", 0.32)
		if key == "Compass":
			m.set_instance_shader_parameter("paving", true)
	elif key == "Banner":
		m.mesh = preload("res://assets/models/valenfort/Banner.res")
		m.material_override = velvet
	else:
		m.mesh = MODELS[key]
		m.material_override = paint
		m.set_instance_shader_parameter("accent",accent)
		m.set_instance_shader_parameter("inlay",key == "Seal")
		m.set_instance_shader_parameter("foliage", key in ["Linden","Fence","Herbs","Urn"])
	root.add_child(m,true)
	return m


func lamp(x: float,y: float,z: float,hue: Color,energy: float,reach: float) -> void:
	var l := OmniLight3D.new()
	l.position = Vector3(x,y,z)
	l.light_color = hue
	l.light_energy = energy
	l.light_specular = 0.22
	l.light_volumetric_fog_energy = 0.23
	l.omni_range = reach
	l.distance_fade_enabled = true
	l.distance_fade_begin = 16.0
	l.distance_fade_length = 6.0
	root.add_child(l)


func village() -> void:
	for side in [-1,1]:
		border(-.8+side*3.25,.017,4.63,4.46,.39,Color("#305478"),0.0,.38)
		put("Sedge",-.8+side*4.78,0,5.38,1.11,side)
	lamp(-6.8,1.37,-2.78,Color("#ffae66"),1.18,3.48)
	for data in [[-8.2,-8.7,.98,.27],[6.54,-8.26,1.12,-.42],[10.25,-10.85,.98,.08],[20.52,-8.64,1.21,-.32]]:
		put("Gable",data[0],0,data[1],data[2],data[3])
	put("Belfry",-5.65,0,-12.07,.93,.26)
	put("Belfry",14.19,0,-14.65,1.11,-.18)
	for x in [-14,0,14]:
		put("FirRidge",x,1.25,-21.3,1.38).visibility_range_end = 56.0
	for side in [-1,1]:
		put("Roofline",side*8,-.42,-17.3+side,1.04).visibility_range_end = 55.0
		put("LeafFall",side*2.87,.026,1.32,.89,side*.67)
	put("Market",4.38,0,-3.42,1.0,-.23)
	put("Market",-7.17,0,-3.71,.88,.31)
	lamp(4.18,1.42,-2.62,Color("#ffc486"),1.8,3.62)
	for spec in [["House_Inn","Vintner"],["House_Blacksmith","Guild"],["House_Library","Oculus"],["House_CentralNorth","Guild"]]:
		var house := root.get_node_or_null(NodePath(spec[0])) as Node3D
		if house == null:
			continue
		var large: bool = spec[0] in ["House_Inn","House_Library"]
		var at := house.transform * Vector3(0,3.46 if large else 3.06,2.29 if large else 2.12)
		put(spec[1],at.x,at.y,at.z,0.46,house.rotation.y)
		var facade := house.transform
		var offset := -0.92 if large else 0.65
		if house.name != "House_CentralNorth":
			var dormer := facade * Vector3(offset,4.02 if large else 3.73,1.97)
			put("Dormer",dormer.x,dormer.y,dormer.z,0.84 if large else 0.69,house.rotation.y)
		for s in [-1,1]:
			var v := facade * Vector3(s*1.64,2.34 if large else 2.1,2.96 if large else 2.85)
			put("Ivy",v.x,v.y,v.z,0.61 if s < 0 else 0.43,house.rotation.y)
			put("Lantern",v.x-s*.76,v.y-.12,v.z-.12,.62)
			put("Bracken",v.x+s*.93,0,v.z,.76,v.x)
	for x in [-8.7, 6.22, 11.87]:
		put("Wayside",x,0,-4.37,1.15,0.17)
		put("Herbs",x+0.68,0,-4.0)
	for x in [-6.9,4.94,12.22]:
		put("Fence",x,0,-4.5,0.83)
	put("Arcade",-0.8,0,-5.29,0.63)
	put("Dormer",-0.8,3.74,-5.55,0.94)
	for x in [-6.84,4.8,13.36,23.2]:
		put("Sedge",x,0,-3.63,.91,x*0.04)
	for x in [-5.7,4.85,14.2,22.9]:
		put("Bracken",x,0,4.76,1.08,x)
		put("Sedge",x+.47,0,4.84,.69,x)
	put("Bracken",5.41,0,1.43,0.64,0.38)
	put("Bracken",-2.51,0,-.68,.74)
	put("Bracken",.71,0,-1.33,.62)
	lamp(-0.8,3,-3.88,Color("#ffbf78"),1.1,5.1)


func interior(kind: String) -> void:
	shelter = 0.14
	var dye := Color("#743031") if kind == "InteriorInn" else (Color("#223e67") if kind == "InteriorLibrary" else Color("#453531"))
	for side in [-1,1]:
		border(side*3.78,.014,0,6.54,.34,dye,PI*.5,.3)
	border(0,.014,3.47,7.89,.39,dye,0,.28)
	for s in [-1,1]:
		if kind in ["GreenHouse","WinterGarden","InteriorInn","SnowInn","InteriorLibrary"]:
			put("Wisteria",s*4.28,3.12,-3.37,.61,s*.34)
			put("Herbs",s*4.39,0,3.36,.68,s)
		else:
			put("MakerSign",s*4.96,2.28,2.47,.68,-s*1.23)
		put("Lantern",s*4.66,3.12,-2.87,.81)
		put("Beam",s*4.98,0,2.39,1.09,-s*1.57)
		put("Bracken",s*4.65,0,3.64,.64)
	match kind:
		"InteriorInn":
			put("Cellar",-4.39,0,-1.54,.81,1.24)
			put("Cellar",4.52,0,-1.25,.86,-1.49)
			put("Cellar",-1.06,0,-3.1,.73,.11)
			put("Candles",1.4,1.1,-2.35)
			put("Candles",-2.3,.81,2.25,.71,-.32)
			lamp(-2.3,1.46,2.25,Color("#ffaa54"),.88,2.2)
			for x in [0.04,3.15]:
				put("Beam",x,0,-3.43)
				put("Ivy",x+.46,2.78,-3.18,.67)
			put("Lantern",.47,2.84,-3.09,.68)
			put("Vintner",1.83,0.49,-3.92,1.38)
			for x in [-1.84,1.84,4.05]:
				put("Banner",x,3.35,-3.61,0.91)
			put("Guild",-3.15,2.71,-3.44,0.63)
			put("Arcade",-3.13,0,-3.43,0.86)
			put("Urn",3.43,0,-1.18,0.76)
			lamp(2.36,1.72,-2.95,Color("#ffb161"),1.36,4.4)
		"InteriorLibrary":
			for side in [-1,1]:
				put("Folio",side*4.68,0,-1.27,.97,-side*1.52)
				put("Folio",side*4.68,0,.55,.96,-side*1.52)
			put("Folio",-2.51,0,-3.03,.66)
			put("Candles",-.76,.83,-1.35,.87)
			instrument(2.48,-2.33,.95)
			shaft(.32,-1.72,Color("#85bfff"),.28)
			put("Compass",0,.033,1.28,1.26)
			for s in [-1,1]:
				put("Ivy",s*1.63,3.32,-3.12,.84)
				put("Ivy",s*4.53,2.76,-3.13,.54)
				put("Lantern",s*2.43,2.39,-3.11,.56)
				put("Bracken",s*3.56,0,-2.9,.58)
			for x in [-3.26,0.0,3.26]:
				put("Arcade",x,0,-3.48,1.06)
			put("Oculus",0,2.38,-3.4,0.86)
			for x in [-3.26,3.26]:
				put("Oculus",x,2.67,-3.39,0.47)
			lamp(0,2.65,-2.91,Color("#77caff"),1.14,4.9)
			lamp(-3.8,2.2,-2.47,Color("#84aeff"),0.85,3.6)
		"InteriorBlacksmith":
			put("Hood",-3.11,1.81,-2.96,.86)
			put("Tools",-4.73,.41,-.76,1.03,1.54)
			put("Tools",4.71,.31,-.61,1.1,-1.54)
			put("Tools",0,.25,-3.01)
			put("Tools",3.25,.35,-2.98,.84)
			shaft(-3.22,-2.48,Color("#ff8039"),-.19)
			accent = Color("#ff7a31")
			put("Vault",3.26,0,-3.35,1.02)
			put("Beam",0,0,-3.26,1.06)
			for x in [-1.0,1.0]:
				put("Lantern",x,2.78,-3.01,.69)
			put("Ivy",4.86,3.43,-2.56,.57,-1.57)
			for x in [-1.88,1.84,4.8]:
				put("Relay",x,0,-3.92,0.91)
			put("Guild",0,2.13,-3.51,1.09)
			put("Guild",3.21,2.49,-3.63,0.7)
			put("Arcade",-3.26,0,-2.96,0.78)
			lamp(2.9,2.1,-2.48,Color("#ff9f63"),1.16,4.4)


func road() -> void:
	for i in range(4):
		put("FirRidge",-18+i*12.18,-.45,-9.44+sin(i),1.12+i*.041)
		put("FirRidge",-18+i*13.13,.2,-15.21,1.62,-.11).visibility_range_end = 46.0
	for i in range(9):
		put("Aqueduct",(i-4)*4.24,-3.24,-7.25,1.0)
		var px := (i-4)*4.24
		put("Bracken",px-.71,0,4.06,1.17,px)
		put("Flax",px+.5,0,4.18,1.24,px*.26)
		put("Ivy",px+1.91,2.03,-6.47,.78)
		put("Sedge",px-.36,0,-5.62,1.32,px)
	for side in [-1,1]:
		border(0,.046,side*2.02,34.4,.28,Color("#414736"),0.0,.9)
	for x in [-15.4,-6.4,2.8,11.2]:
		lamp(x,1.74,-6.07,Color("#8fbadd"),2.32,5.8)
	for i in range(12):
		var px := i*2.88-15.8
		var side := 1 if i%3==0 else -1
		put("LeafFall",px,.058,side*(1.55+.31*sin(i*7.3)),.76+.19*cos(i),i*.37)
		put("Flax",px,0,side*(2.8+.24*cos(i)),.92+.24*sin(i),i*.78)
		if i%3!=2:
			put("Outcrop",px+.72,0,-side*(3.67+.41*sin(i)),.82+.24*cos(i),i*.83)
		if i%3==1:
			shaft(px,-1.51,Color("#ffe1a0"),.42)
	# Gaps, variations in the verge and nonuniform tree spacing leave the road readable.
	for i in 11:
		var x := -14.9 + i * 2.91
		var shift := 0.45 * sin(i*4.7)
		if i not in [2,5,9]:
			put("Parapet" if i%3==0 else "Fence",x,0,-4.1+shift*.35,.95,0.09*sin(i))
		put("Sedge",x,0,-3.46+shift,.84+shift*.32,.18*sin(i))
		put("Bracken",x+shift,0,-3.01,.86+shift*.37,x)
		put("Sedge",x+0.45,0,2.91+shift,.78+shift*.43,0.32*i)
		if i%3 != 1:
			put("Bracken",x-.53,0,3.14-shift,.95+shift*.5,-x)
		if i%4 == 1:
			put("Herbs",x+.9,0,3.64,.52,x)
		if i in [0,2,4,7,9]:
			put("Elm",x+shift,0,-5.36,1.0+shift*.32,x)
			put("Ivy",x+.65,1.05,-3.74,.51)
	for x in [-7.03,4.03,14.2]:
		put("Wisteria",x-.78,2.96,-4.41,.59,-.36)
		put("BorderFlowers",x+.82,0,-3.24,.68,x)
		put("Vault",x,0,-4.88,1.12)
		put("Ivy",x+.65,3.14,-4.48,.94)
		put("Lantern",x,3.53,-4.72,.85)
	for x in [-11.35, -1.76, 7.55]:
		put("Wayside",x,0,-3.15,1.04)
		lamp(x,1.83,-2.16,Color("#ffc477"),1.65,5.6)
	for x in [-14.4,-6.2,3.9,13.1]:
		lamp(x,2.6,-1.7,Color("#8abfff"),2.2,7.6)
	for x in [-11.7,-3.8,5.4,12.66]:
		lamp(x,1.53,3.63,Color("#99debb"),0.85,4.4)


func ruins() -> void:
	for side in [-1,1]:
		put("Chimes",side*4.69,.36,-22.69,.87)
		put("Turbine",side*4.73,2.15,10.59,.79)
		put("SeaBloom",side*5.72,0,13.81,.74)
		lamp(side*4.87,2.62,12.04,Color("#58cadb"),1.41,4.91)
	for side in [-1,1]:
		for z in [14.59,2.63,-10.8,-20.31]:
			border(side*2.16,.022,z,6.91,.46,Color("#18525f"),PI*.5,.71)
	for side in [-1,1]:
		for z in [10.83,1.43,-4.6,-13.21,-24.23]:
			put("Basalt",side*5.44,-.13,z,1.24,-side*.71)
			put("Lancet",side*6.51,0,z+2.54,1.15,-side*1.38)
		put("Aqueduct",side*4.82,-.51,5.18,1.09,-side*.29)
	for side in [-1,1]:
		instrument(side*4.28,11.65,.91)
		put("Mycelium",side*3.54,0,12.38,.55,side)
		put("Mycelium",side*4.14,0,-1.62,.83,side)
	for s in [-1,1]:
		for z in [10.36,-3.14,-23.39]:
			put("Vault",s*4.64,0,z,1.16)
			put("Ivy",s*4.17,3.17,z+.44,.93)
			put("Bracken",s*3.83,0,z+1.23,1.04,s)
			put("Sedge",s*5.12,0,z+1.21,.85)
			put("Ivy",s*2.55,3.47,z+.29,.59)
			put("Relay",s*2.74,0,z,1.06)
			put("Geode",s*3.4,0,z+0.51,0.87)
			lamp(s*2.67,1.51,z+0.86,Color("#5bd8ff"),0.84,4.72)
		for z in [16.91,7.31,-7.48,-19.84]:
			put("Spire",s*6.94,0,z,0.97,-s*1.57)
		put("Bracken",s*4.48,0,17.29,1.14,s)
		put("Sedge",s*4.85,0,17.56,.74)
		put("Geode",s*4.83,0,17.27,1.17)
	lamp(-4.6,2.3,14.1,Color("#5595ce"),1.18,5.4)
	for side in [-1,1]:
		put("SeaBloom",side*3.3,0,13.59,.71,side)
		put("Geode",side*3.68,0,13.28,.67,side)
	put("Seal",0,0.034,14.71,2.21)
	put("Oculus",0,2.94,-23.43,1.52)


func arena() -> void:
	for i in range(-3,4):
		var angle := i*.52
		put("Tribune",sin(angle)*7.38,0,.42-cos(angle)*7.38,1.0,-angle)
		put("Tribune",sin(angle)*10.97,2.29,.42-cos(angle)*10.97,1.34,-angle)
	for side in [-1,1]:
		border(side*5.35,.042,.42,4.72,.39,Color("#91452a"),PI*.5,.71)
		put("MakerSign",side*6.94,2.18,4.16,1.12)
	put("Compass",0,.032,.42,3.86)
	put("LeafFall",-4.1,.026,6.35,.74)
	put("LeafFall",4.1,.026,6.28,.87,.47)
	put("Seal",0,0.016,0.42,5.56)
	for s in [-1,1]:
		put("Parapet",s*4.92,0,7.9,.95,s*.44)
		put("Bracken",s*4.33,0,8.17,.83,s)
		put("Ivy",s*4.41,.72,8.44,.46)
		put("Pier",s*6.93,0,3.74,1.1)
		put("Lantern",s*6.53,3.13,4.08,.85)
		put("Arcade",s*5.04,0,-3.96,1.28)
		put("Banner",s*5.04,3.82,-3.54,1.82)
		put("Laurel",s*5.04,2.48,-3.29,.87)
		put("Laurel",s*4.92,.54,8.19,.44,s*.44)
		put("Urn",s*5.19,0,7.2,.81)
		put("Sedge",s*5.18,0,8.54,.66)
		for i in range(3):
			put("Arcade",s*(2.16+i*4.06),0,-9.72,1.44)
			put("Banner",s*(2.16+i*4.06),4.2,-9.41,1.45)


func sanctuary() -> void:
	for side in [-1,1]:
		border(side*3.17,.059,5.76,6.25,.58,Color("#643354") if side < 0 else Color("#245575"))
		border(side*1.09,.059,3.59,3.76,.32,Color("#273452"),PI*.5)
	for side in [-1,1]:
		put("Lancet",side*2.63,0,-4.18,1.15,-side*.28)
		put("Aqueduct",side*5.52,-.14,-6.5,1.13)
		put("Belfry",side*8.55,0,-8.48,1.08)
		put("FirRidge",side*5.88,0,-12.58,1.34)
	put("Enamel",0,.091,0,2.22)
	for side in [-1,1]:
		put("Climber",side*2.33,0,-5.14,.67,side*.11)
	put("Compass",0,.068,0,2.23)
	shaft(0,-3.41,Color("#91dcff"),0.0)
	put("Orrery",0,2.27,-3.69,1.18)
	put("Arcade",0,0,-5.41,1.41)
	put("Oculus",0,3.31,-5.18,1.03)
	for s in [-1,1]:
		accent = Color("#ff6087") if s < 0 else Color("#5bdcff")
		put("Pier",s*7.67,0,-.64,1.29)
		put("Ivy",s*3.74,3.19,-1.86,.82)
		put("Bracken",s*3.58,0,-.74,.91,s)
		put("Sedge",s*5.21,0,4.91,.62)
		put("Parapet",s*5.94,0,4.94,.83,-s*.36)
		put("Ivy",s*5.67,.65,5.22,.48)
		put("Relay",s*3.42,0,-2.23,0.93)
		put("Urn",s*5.59,0,4.37,0.83)
		put("Herbs",s*5.87,0,4.41)
		put("Seal",s*5.6,0.05,-1.4,1.81)
		put("Banner",s*1.68,3.23,-4.85,0.95)


func room(region: TerroRegionData, kind: int, grid: Vector2i, north_open: bool) -> void:
	shelter = 0.28
	accent = region.palette_accent
	var tower := region.structure == TerroTypes.Structure.TORRE
	var variant := posmod(region.region_index + kind + grid.x * 7 + grid.y * 3, 3)
	for s in [-1,1]:
		var x: float = s * 3.31
		border(s*3.07,.012,0,5.61,.38,Color("#6b3029") if tower else Color("#294968"),PI*.5,.19 if tower else .68)
		if tower:
			put("Lancet",s*4.83,0,-2.83,.91,-s*1.57)
			put("Folio" if variant == 2 else "Lancet",s*4.85,0,2.72,.81,-s*1.57)
		else:
			put("Basalt",s*4.55,-.14,-3.94,.93+.05*variant,-s*.77)
			lamp(s*2.97,1.7,.6,Color("#6fa4ed"),.84,4.12)
			put("Basalt",s*4.68,-.09,2.83,.69,-s*1.55)
		if tower:
			if variant == 1:
				instrument(x,-3.51,.73)
			else:
				put("Laurel",x,2.83,-4.18,.62)
			put("Candles",s*4.58,.59,3.24,.59,s)
			put("Ivy",s*3.91,2.82,-4.41,.61)
			put("Lantern",s*2.36,2.41,-4.35,.63)
			put("Parapet",s*4.62,0,3.35,.73,s*1.57)
			put("Bracken",s*4.22,0,3.33,.56,s)
			put("Arcade",x,0,-4.71,0.87)
			put("Guild" if variant == 1 else "Oculus",x,1.78,-4.5,0.61)
			put("Urn" if variant != 2 else "Herbs",s*4.47,0,3.29,0.77)
		else:
			put("Pier",s*2.41,0,-4.77,.95)
			put("Mycelium",s*3.43,0,-2.89,.81+.12*s+.07*variant,s*.67)
			lamp(s*3.52,1.15,2.47,Color("#61ccff"),.92,3.65)
			put("Mycelium",s*3.84,0,2.78,.51+.08*variant,s)
			put("Ivy",s*2.5,2.77,-4.44,.71)
			put("Bracken",s*3.64,0,3.17,.76,s)
			put("Sedge",s*3.54,0,-2.88,.71,s)
			put("Bracken",s*2.92,0,-3.57,.73,s)
			put("Spire",x,0,-4.81,0.96 + 0.083*s*variant)
			put("Geode",s*4.36,0,3.08,0.91)
			put("Geode",s*4.34,0,-2.71,0.75)
			put("Geode" if variant == 0 else "Herbs",s*2.72,0,-4.14,0.61)
	# The side aisles remain free. Wall features only occupy closed north walls.
	if not north_open:
		if tower:
			put("Chimes",0,.12,-4.89,.94)
			put("Banner",0,3.46,-4.49,.93)
		elif variant == 1:
			put("Turbine",0,1.91,-4.53,.87)
		else:
			put("Relay",0,0,-4.83,.89)
		lamp(0,1.47,-3.64,accent,1.21,4.52)
	for side in [-1,1]:
		if tower:
			put("Wisteria",side*4.26,3.06,-4.08,.6,side*.46)
			put("Chimes",side*3.32,.26,-4.06,.56)
		else:
			put("SeaBloom",side*2.81,0,3.28,.62+.07*variant,side*.6)
			put("SeaBloom",side*2.43,0,-2.97,.61,side)
	if kind in [TerroTypes.RoomKind.REST,TerroTypes.RoomKind.MECHANISM,TerroTypes.RoomKind.ENTRANCE,TerroTypes.RoomKind.TREASURE]:
		put("Compass" if tower else "TideRose",0,.047,0,1.65+.12*variant)
		if tower:
			shaft(1.24,-3.29,Color("#ffd090"),.29)
		else:
			shaft(-1.79,-3.68,Color("#55dace"),-.24)
	if kind in [TerroTypes.RoomKind.ENTRANCE,TerroTypes.RoomKind.BOSS_CHAMBER,TerroTypes.RoomKind.EXIT]:
		put("Seal",0,0.034,0,2.83 if tower else 2.22)
		lamp(0,2.32,-2.93,accent.lerp(Color.WHITE,0.3),1.43,6.24)
		if not tower:
			lamp(-2.48,1.78,1.82,Color("#6da9ff"),1.3,5.3)

func instrument(x: float, z: float, size: float) -> void:
	put("Plinth",x,0,z,size)
	put("Orrery",x,1.65*size,z,size,x)


func shaft(x: float, z: float, tint: Color, tilt: float) -> void:
	var ray := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(3.6,6.1)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/shaft.gdshader")
	mat.set_shader_parameter("tint", tint)
	quad.material = mat
	ray.mesh = quad
	ray.position = Vector3(x,2.81,z)
	ray.rotation.z = tilt
	ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(ray)

# One draw per inset strip. All instances share the pigment and shader.
func border(x: float, y: float, z: float, length: float, width: float, dye: Color, yaw := 0.0, aged := 0.0) -> void:
	var edge := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(length,width)
	edge.mesh = plane
	edge.material_override = tiles
	edge.position = Vector3(x,y,z)
	edge.rotation.y = yaw
	edge.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	edge.visibility_range_end = 26.0
	edge.set_instance_shader_parameter("dye",dye)
	edge.set_instance_shader_parameter("repeats",roundf(length/(width*1.28)))
	edge.set_instance_shader_parameter("aged",aged)
	root.add_child(edge)
