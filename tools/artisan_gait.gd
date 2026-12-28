extends SceneTree

func _initialize() -> void:
	for fps: int in [20,30,60,120]:
		var dt := 1.0 / fps
		for key in ["vael","lyra","kael","sera","wallace"]:
			var motion := preload("res://scripts/world/ActorMotion.gd").new()
			var sprite := Sprite3D.new()
			motion.setup_field(sprite,key,{})
			assert(sprite.texture.get_height() == sprite.vframes*64)
			var seen := {}
			for i in fps*2:
				var frame := 4+motion.advance(dt,true,4.6*dt,4)
				assert(frame >= 4 and frame < 12)
				seen[frame] = true
			assert(seen.size()==8)
			var brake := motion.advance(dt,false,0.,4)
			assert(brake in [12,14])
			for i in fps:
				var frame := motion.advance(dt,false,0.,4)
				if i*dt > .18:
					assert(frame < 4)
			sprite.free()
	print("PASS walk and settle at four frame rates for five heroes")
	quit()
