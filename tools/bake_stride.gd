extends SceneTree

# Separate field atlases so the normal and emission maps for combat keep their original layout.
func _initialize() -> void:
	var contact := Image.create(512,320,false,Image.FORMAT_RGBA8)
	var keys := ["vael","lyra","kael","sera","wallace"]
	for k in keys.size():
		var key: String = keys[k]
		var texture := load("res://assets/sprites/poses/%s.res" % key) as Texture2D if k != 4 else load("res://assets/sprites/wallace_sheet.png") as Texture2D
		var source := texture.get_image()
		if source.is_compressed():
			source.decompress()
		source.convert(Image.FORMAT_RGBA8)
		var atlas := Image.create(256,192,false,Image.FORMAT_RGBA8)
		atlas.blit_rect(source,Rect2i(0,0,256,64),Vector2i.ZERO)
		for i in 8:
			var pose := source.get_region(Rect2i(64*(i/2),64,64,64))
			var rest := source.get_region(Rect2i(0,0,64,64))
			var frame := Image.create(64,64,false,Image.FORMAT_RGBA8)
			var lift: int = [0,-1,0,1,0,-1,0,1][i]
			var swing: int = [0,1,1,0,0,-1,-1,0][i]
			var waist: int = [52,53,52,53,52][k]
			# The resting grip keeps the blade and staff attached through each passing pose.
			for y in 64:
				for x in 64:
					var pixel: Color
					if y >= waist:
						var shift := 0
						if i%2 == 1:
							var leg := -1 if x < 32 else 1
							shift = leg * (-1 if i in [1,5] else 1) * roundi(smoothstep(waist,61,y)*2.0)
						var foot_x := x-shift
						pixel = pose.get_pixel(clampi(foot_x,0,63),y)
						if k != 4 and (foot_x < 19 or foot_x > (40 if k in [1,3] else 46)):
							pixel = Color(0,0,0,0)
					else:
						var sy := clampi(y+roundi(lift*(1.0-smoothstep(40,waist,y))),0,63)
						if k == 4:
							pixel = pose.get_pixel(x,sy)
						else:
							# Slight hand follow-through, plus delayed motion at the hair tips.
							var sx := x
							if x >= 40:
								sy = clampi(sy+roundi(swing*smoothstep(40,48,x)),0,63)
							elif x <= 24 and y < 36 and k in [1,3]:
								sx += roundi(swing*smoothstep(17,34,y))
							pixel = rest.get_pixel(clampi(sx,0,63),sy)
							if k in [1,3] and x >= 36 and sy >= 21:
								var staff := source.get_pixel(64+x,64+clampi(sy,0,63))
								if staff.a > 0.5:
									pixel = staff
							if x <= 27 and y > 34 and k != 2:
								var arm := pose.get_pixel(x,sy)
								if arm.a > 0.5 and (y < 48 or k == 0):
									pixel = arm
					frame.set_pixel(x,y,pixel)
			atlas.blit_rect(frame,Rect2i(0,0,64,64),Vector2i(64*(i%4),64+64*(i/4)))
			contact.blit_rect(frame,Rect2i(0,0,64,64),Vector2i(64*i,64*k))
		var path := "res://assets/sprites/poses/stride_%s.res" % key
		print(key, " ", ResourceSaver.save(ImageTexture.create_from_image(atlas),path,ResourceSaver.FLAG_COMPRESS))
	contact.resize(1024,640,Image.INTERPOLATE_NEAREST)
	contact.save_png("res://tools/qa_screenshots/grove/passos.png")
	quit()
