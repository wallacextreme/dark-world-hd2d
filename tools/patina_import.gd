extends SceneTree
func _initialize() -> void:
	for name in ["Shadow","Noise"]:
		var shade: bool = name=="Shadow"
		var data := FileAccess.get_file_as_bytes("res://tools/patina_shadow.rgb" if shade else "res://tools/patina_noise.rgba")
		var image := Image.create_from_data(512,864 if shade else 512,false,Image.FORMAT_RGB8 if shade else Image.FORMAT_RGBA8,data)
		if not shade: image.generate_mipmaps()
		var asset := ImageTexture.create_from_image(image)
		var err := ResourceSaver.save(asset,"res://assets/models/patina/"+name+".res",ResourceSaver.FLAG_COMPRESS)
		print(name," ",image.get_size()," ",err)
		if err!=OK:
			quit(1)
			return
	quit()
