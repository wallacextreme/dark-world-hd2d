extends "res://scripts/world/DistrictDetails.gd"

# Plant, anchor, light colour, hanging fixture, canopy width and direction of light.
const ROOMS := {
	"InteriorInn":["ClayUrn",-2.93,2.68,"ffa84d",1.47,1.12],
	"InteriorLibrary":["JadeUrn",3.38,2.58,"ffcc83",-2.74,.74],
	"InteriorBlacksmith":["ClayUrn",-4.21,2.61,"ff742e",2.55,0.],
	"CopperMill":["JadeUrn",-3.51,2.84,"70d6ff",2.25,.54],
	"GrainMill":["Barley",3.36,2.35,"ffb550",-2.05,0.],
	"GreenHouse":["Foxglove",-2.81,2.45,"9bffc6",-1.54,1.55],
	"DyeHouse":["ClayUrn",3.34,2.77,"ff929b",-2.69,.76],
	"ClockHouse":["JadeUrn",3.26,2.81,"ffc064",2.47,.48],
	"PilotHouse":["JadeUrn",-3.21,2.62,"82dfff",-2.37,.58],
	"SnowInn":["ClayUrn",3.22,2.67,"ffa65c",-2.23,1.03],
	"StarHall":["Ghostbell",-3.27,2.84,"9dafff",2.49,.81],
	"WeaverHouse":["ClayUrn",-3.47,2.68,"ffd096",1.85,1.16],
	"WinterGarden":["Ghostbell",2.79,2.42,"65facc",1.94,1.35]
}

func plant(key:String,x:float,z:float,size:float,y:=0.) -> void:
	var basket := root.name=="RoomGeometry" and key in ["Barley","Foxglove","Ghostbell"]
	if basket: put("Willow",x,y,z,size,x)
	put(key,x,y+(.29*size if basket else 0.),z,size,x*.82+z)
	var patch := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size=Vector2(1.87,1.15)*size
	patch.mesh=plane
	patch.position=Vector3(x,y+.051,z)
	patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	patch.visibility_range_end=19.
	patch.material_override=shadow
	root.add_child(patch)

static var shadow: ShaderMaterial

func dress(key:String,tower:bool,accented:bool) -> void:
	if not shadow:
		shadow=ShaderMaterial.new()
		shadow.shader=preload("res://shaders/loft_shadow.gdshader")
	if ROOMS.has(key):
		shelter=.14
		var a:Array=ROOMS[key]
		var hue := Color(a[3])
		var x:float=a[1]
		var z:float=a[2]
		var source:float=a[4]
		plant(a[0],x,z,.87)
		if a[5]>0.:
			for s in [-1,1]:
				put("Tendril",s*2.93,3.39,-3.77,a[5]*(.88+s*.12),s*.19)
		if key in ["GreenHouse","WinterGarden","GrainMill","StarHall"]:
			plant(a[0],-x,2.73,1.02)
			plant(a[0],x+signf(x)*.64,z-.59,.69)
		put("SunCage" if hue.r>hue.b else "MoonCage",source,2.33,-2.97,.78)
		lamp(source,2.37,-2.47,hue,1.47,5.2)
		shaft(source*.81,-1.96,hue,signf(source)*-.32)
		lamp(x,1.19,z-.56,hue,.76,3.68)
		return
	match key:
		"OutskirtsRoad":
			for i in 17:
				var x:float=-16.+i*3.
				var z:float=2.61+.26*sin(i*1.7)
				plant("Barley" if i%3 else "Foxglove",x,z,.78+.21*cos(i))
				plant("Foxglove" if i%2 else "Barley",x+.6,-z,1.02)
				if i%4==1:
					shaft(x,-2.53,Color("#fff1ae"),.48)
					lamp(x,1.83,-2.47,Color("#ffca82"),1.32,5.4)
		"MagitekRuins":
			for i in 6:
				var z:=13.2-i*5.5
				for s in [-1,1]:
					plant("Ghostbell",s*(2.87+.3*cos(i)),z+.53*s,.93+.2*s)
					if i%2==0: put("Tendril",s*4.44,2.82,z-.64,.91,s*.23)
				shaft(2.54 if i%2 else -2.54,z-.6,Color("#84fcff"),-.31)
		"ColosseumArena":
			for s in [-1,1]:
				for j in 4:
					plant("Barley",s*(5.83+j*.67),4.78-.76*j,.88+.12*sin(j))
				put("SunCage",s*4.95,2.56,-3.31,1.08)
				shaft(s*4.24,-2.75,Color("#ffcf82"),s*.4)
				lamp(s*4.81,2.43,-2.67,Color("#ff963d"),2.08,6.7)
		"TerroSanctuary":
			for s in [-1,1]:
				var hue:=Color("#ff8f84") if s<0 else Color("#77faff")
				plant("ClayUrn" if s<0 else "JadeUrn",s*4.48,3.18,1.17)
				plant("Foxglove" if s<0 else "Ghostbell",s*4.98,3.71,.75)
				shaft(s*3.24,-2.11,hue,s*.26)
				lamp(s*4.15,1.96,3.28,hue,1.51,5.7)
				put("Tendril",s*2.11,3.77,-4.6,1.2)
		"Cistern","BellGrotto":
			var cave:=key=="BellGrotto"
			var sites: Array=[[-30,1],[-12,12],[12,12],[-12,-12],[12,-12],[0,12],[0,-12]] if cave else [[0,0],[-18,0],[18,0],[0,-18],[0,18]]
			for site in sites:
				var x:float=site[0]
				var z:float=site[1]
				for s in [-1,1]:
					plant("Ghostbell",x+s*3.35,z+2.38,1.06+.19*s)
					plant("Mycelium" if cave else "SeaBloom",x+s*3.93,z+1.74,.69)
					lamp(x+s*3.31,1.16,z+2.14,Color("#60dfcd" if cave else "#649eff"),1.23,4.42)
				shaft(x-2.41,z-2.2,Color("#87dfff"),.32)
		"GlacialPeak":
			for z in [0.,25.]:
				for i in range(-4,5):
					if i==0: continue
					var x:=i*4.42
					plant("Foxglove" if z>0 else "Ghostbell",x,z+2.17+.56*sin(i),1.14)
					plant("Barley" if z>0 else "FernFan",x+.51,z+2.64,.82)
					if abs(i)%2:
						lamp(x,1.46,z+1.72,Color("#ffbd65" if z>0 else "#7ed7ff"),1.34,5.2)
			plant("Foxglove",-30.1,28.3,1.,1.5)
		"room":
			for s in [-1,1]:
				plant("ClayUrn" if tower else "Ghostbell",s*3.42,2.92,.84+.12*s)
				if accented:
					put("Tendril",s*3.27,3.26,-4.19,.91,s*.22)
			if accented: shaft(2.31,-2.17,Color("#ffc779" if tower else "#61edff"),-.36)

