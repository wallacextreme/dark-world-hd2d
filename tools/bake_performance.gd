extends SceneTree

# Separate field atlases so the normal and emission maps for combat keep their original layout.
func _initialize() -> void:
	var contact := Image.create(768,320,false,Image.FORMAT_RGBA8)
	var keys := ["vael","lyra","kael","sera","wallace"]
	for k in keys.size():
		var key: String = keys[k]
		var texture := load("res://assets/sprites/poses/stride_%s.res" % key) as Texture2D
		var source := texture.get_image()
		var atlas := Image.create(256,256,false,Image.FORMAT_RGBA8)
		atlas.blit_rect(source,Rect2i(0,0,256,64),Vector2i.ZERO)
		for i in 12:
			var settle := i >= 8
			var index := i if not settle else (0 if i < 10 else 4)
			var pose := source.get_region(Rect2i(64*(index%4),64*(1+index/4),64,64))
			var frame := Image.create(64,64,false,Image.FORMAT_RGBA8)
			var waist := 53 if k in [1,3] else 52
			var lead := 1 if index < 4 else -1
			for y in 64:
				for x in 64:
					var sx := x
					var sy := y
					var sheet := pose
					if y >= waist:
						var weight := smoothstep(waist,59,y)
						if settle:
							# Draw in the extended boot, then anchor both soles.
							if i%2 == 1:
								sheet = source
							elif x < 32 and x > 16:
								sx -= roundi(3*weight)
						elif index%4 in [1,2] and x < 32 and x > 16:
							sy += roundi(weight*(2 if index%4 == 2 else 1))
					else:
						var upper := 1.-smoothstep(37,waist,y)
						if settle:
							sheet = source
							sx -= roundi(upper) if i%2 == 0 else 0
							sy -= roundi(upper) if i%2 == 0 or x > 41 else 0
						else:
							sx -= roundi(upper)
							if x < 25 and y > 29:
								sx += roundi(lead*upper*smoothstep(25,17,x)) if index%4 in [1,2] else 0
					if sy < 64 and sy >= 0 and sx >= 0 and sx < 64:
						frame.set_pixel(x,y,sheet.get_pixel(sx,sy))
			atlas.blit_rect(frame,Rect2i(0,0,64,64),Vector2i(64*(i%4),64+64*(i/4)))
			contact.blit_rect(frame,Rect2i(0,0,64,64),Vector2i(64*i,64*k))
		var path := "res://assets/sprites/poses/performance_%s.res" % key
		print(key, " ", ResourceSaver.save(ImageTexture.create_from_image(atlas),path,ResourceSaver.FLAG_COMPRESS))
	contact.resize(1536,640,Image.INTERPOLATE_NEAREST)
	contact.save_png("res://tools/qa_screenshots/artisan/passos.png")
	quit()
