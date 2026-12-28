extends SceneTree

# Seamless pigment masks for masonry, wood fibres and mineral deposits.
func _initialize() -> void:
	var noise := FastNoiseLite.new()
	noise.seed = 441
	noise.frequency = .019
	noise.fractal_octaves = 5
	var rock := noise.get_seamless_image(512,512,false,false,.31)
	noise.frequency = .061
	noise.seed = 764
	var detail := noise.get_seamless_image(512,512,false,false,.31)
	var packed := Image.create(512,512,false,Image.FORMAT_RGB8)
	for y in 512:
		for x in 512:
			var n := rock.get_pixel(x,y).r
			var grit := detail.get_pixel(x,y).r
			var fibre := .5+.5*sin(TAU*(y/8.0+2.7*n+grit*.32))
			var mineral := 1.0-smoothstep(.0,.063,absf(n+.14*grit-.54))
			packed.set_pixel(x,y,Color(.74*n+.26*grit,.5*fibre+.5*grit,mineral))
	packed.generate_mipmaps()
	print(ResourceSaver.save(ImageTexture.create_from_image(packed),"res://assets/models/vista/Weather.res",ResourceSaver.FLAG_COMPRESS))
	quit()
