extends SceneTree

# Work on copies of the original RGBA sheets. Keep the atlas size, action rows
# and the ground contact of every foot unchanged.
func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute("res://assets/sprites/poses")
	for key in ["vael","lyra","kael","sera","npc_villager","npc_guard"]:
		var atlas := Image.load_from_file("res://assets/sprites/%s_sheet.png" % key)
		atlas.convert(Image.FORMAT_RGBA8)
		var original := atlas.get_region(Rect2i(0,0,64,64))
		for pose in [1,2,3]:
			var frame := original.duplicate() as Image
			if pose == 3:
				# The hood covers two more columns of Kael's face.
				for y in range(29,32):
					for x in range(34 if key=="kael" else 32,36):
						var tint := original.get_pixel(36,32)
						if y == 30:
							tint = original.get_pixel(34,29)
						frame.set_pixel(x,y,tint)
			else:
				var lift := 1 if pose == 1 else 2
				frame.blit_rect(original,Rect2i(0,lift,64,46-lift),Vector2i.ZERO)
				# Extend the tunic down to the fixed waistband with pixel rows.
				for i in lift:
					frame.blit_rect(original,Rect2i(0,46,64,1),Vector2i(0,46-lift+i))
				if key in ["lyra","sera"] and pose == 2:
					frame.blit_rect(original,Rect2i(19,26,7,12),Vector2i(18,24))
				if key == "vael":
					for i in 4:
						if frame.get_pixel(51-i,18+2*i-lift).a > 0.5:
							frame.set_pixel(51-i,18+2*i-lift,Color("#ffeab4"))
			atlas.blit_rect(frame,Rect2i(0,0,64,64),Vector2i(64*pose,0))
		var texture := ImageTexture.create_from_image(atlas)
		var err := ResourceSaver.save(texture,"res://assets/sprites/poses/%s.res" % key, ResourceSaver.FLAG_COMPRESS)
		print(key, " ", err)
		if err != OK:
			quit(1)
			return
	quit()
