extends SceneTree

func _initialize() -> void:
	var dir := "res://assets/models/relief/"
	DirAccess.make_dir_recursive_absolute(dir)
	var maps: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://tools/relief_data/maps.json"))
	var code := "extends RefCounted\nconst MAPS := {\n"
	for key in maps:
		var a: Array=maps[key]
		var data := FileAccess.get_file_as_bytes("res://tools/relief_data/"+key+".rgb")
		var im := Image.create_from_data(int(a[4]),int(a[5]),false,Image.FORMAT_RGB8,data)
		im.generate_mipmaps()
		var path: String=dir+key+".res"
		var err := ResourceSaver.save(ImageTexture.create_from_image(im),path,ResourceSaver.FLAG_COMPRESS)
		if err!=OK:
			quit(1)
			return
		code+='	"%s": [Vector4(%d,%d,%d,%d),preload("%s")],\n'%[key,a[0],a[1],a[2],a[3],path]
	var file := FileAccess.open("res://scripts/world/ReliefMaps.gd",FileAccess.WRITE)
	file.store_string(code+"}\n")
	file.close()
	print("Imported ",maps.size())
	quit()

