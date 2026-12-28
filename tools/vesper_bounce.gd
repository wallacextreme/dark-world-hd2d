extends SceneTree
# Diffuse bounce from proxy patches on stone, wood, shop fronts and water.
# Local coordinates around each focal point, in metres. RGB = irradiance, A = accessibility.
const W := 160
const H := 96
var sources: Array[Dictionary]=[]
var occluders: Array[Vector3]=[]

func patch(pos: Vector3, normal: Vector3, flux: Vector3) -> void:
	sources.append({"pos":pos,"normal":normal,"flux":flux})

func furniture(x: float,z: float,r: float) -> void:
	occluders.append(Vector3(x,z,r))

func layout(area: int) -> void:
	sources.clear()
	occluders.clear()
	var gold := Vector3(1.,.42,.146)
	var blue := Vector3(.13,.4,1.)
	match area:
		0:
			for x in [-7.23,0.,7.23]:
				for side in [-1.,1.]:
					patch(Vector3(x+side*1.52,1.24,-4.17),Vector3.BACK,gold*2.8)
					patch(Vector3(x+side*1.15,3.47,-4.01),Vector3.BACK,gold*2.22)
					patch(Vector3(x+side*1.4,0.,-2.73),Vector3.UP,gold*1.57)
					furniture(x+side*2.45,-4.21,.89)
			for s in [-1.,1.]:
				patch(Vector3(3.4*s,0.,3.43),Vector3.UP,gold*3.82)
				furniture(3.4*s,3.43,.57)
				furniture(3.69*s,-4.61,1.78)
				furniture(5.81*s,-4.06,1.22)
		1:
			patch(Vector3(0,.63,0),Vector3.UP,blue*3.9)
			furniture(0,0,2.41)
			furniture(3.,.4,.98)
			for s in [-1.,1.]:
				var x := 5.18 if s>0 else -6.37
				patch(Vector3(x,.86,-2.06),Vector3.BACK,gold*3.14)
				patch(Vector3(x,0.,-1.42),Vector3.UP,gold*2.56)
				patch(Vector3(s*1.51,1.42,-4.71),Vector3.BACK,gold*2.64)
				patch(Vector3(s*2.62,0.,-3.),Vector3.UP,gold*2.02)
				furniture(x,-2.91,1.61)
				furniture(3.12*s,-4.,1.22)
		2:
			for j in range(-5,6):
				patch(Vector3(j*2.6,-.61,5.64),Vector3.UP,blue*1.43)
				patch(Vector3(j*2.6,-.61,-5.67),Vector3.UP,blue*1.16)
			for s in [-1.,1.]:
				for x in [4.21,9.15]:
					patch(Vector3(x*s,1.14,-2.96),Vector3.BACK,gold*2.93)
					patch(Vector3(x*s,0.,-2.21),Vector3.UP,gold*2.82)
					furniture(x*s,-3.61,1.73)
				for x in [1.29,9.03]:
					patch(Vector3(s*x,.39,4.85),Vector3.FORWARD,gold*1.74)
				furniture(s*2.57,-3.49,.66)

func _initialize() -> void:
	# Two height slices per area. Store single-bounce diffuse flux with a soft distance kernel.
	var image := Image.create(W,H*6,false,Image.FORMAT_RGBA8)
	for area in 3:
		layout(area)
		for j in H:
			for i in W:
				var xy := (Vector2(i+.5,j+.5)-Vector2(W,H)*.5)*.2
				var access := 1.
				for o in occluders:
					var r := xy.distance_squared_to(Vector2(o.x,o.y))/(o.z*o.z)
					access *= 1.-.79*exp(-1.9*r)
				for layer in 2:
					var at := Vector3(xy.x,.11+layer*2.4,xy.y)
					var energy := Vector3.ZERO
					for source in sources:
						var ray: Vector3=at-source.pos
						var cosine: float=maxf(0.,ray.normalized().dot(source.normal))
						var incident := maxf(0.,-ray.normalized().y) if layer==0 else .65
						energy+=source.flux*(cosine*incident/(1.36+ray.length_squared()))
					image.set_pixel(i,j+(area*2+layer)*H,Color(energy.x,energy.y,energy.z,access))
	var texture := ImageTexture.create_from_image(image)
	var err := ResourceSaver.save(texture,"res://assets/models/vesper/Bounce.res",ResourceSaver.FLAG_COMPRESS)
	print("Baked ",image.get_size()," error ",err)
	quit(err)
