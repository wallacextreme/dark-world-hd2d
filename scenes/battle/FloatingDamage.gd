class_name FloatingDamage
extends Label


func setup(amount: int, screen_pos: Vector2, is_weak: bool = false, is_heal: bool = false, is_break: bool = false) -> void:
	position = screen_pos + Vector2(randf_range(-18.0, 18.0), -20.0)
	z_index = 40
	add_theme_font_size_override("font_size", 24 if (is_weak or is_break) else 20)
	add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.95))
	add_theme_constant_override("shadow_offset_x", 2)
	add_theme_constant_override("shadow_offset_y", 2)

	if is_break:
		text = "BREAK! %d" % amount
		add_theme_color_override("font_color", Color("#ffdf5a"))
	elif is_heal:
		text = "+%d" % amount
		add_theme_color_override("font_color", Color("#6ee88c"))
	elif is_weak:
		text = "WEAK! %d" % amount
		add_theme_color_override("font_color", Color("#f5d45e"))
	else:
		text = "%d" % amount
		add_theme_color_override("font_color", Color("#f5f2ea"))

	var tw: Tween = create_tween().set_parallel(true)
	tw.tween_property(self, "position:y", position.y - 46.0, 0.85).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "modulate:a", 0.0, 0.85).set_delay(0.25)
	tw.chain().tween_callback(queue_free)


func setup_text(msg: String, screen_pos: Vector2, col: Color = Color("#ff5038"), font_sz: int = 22) -> void:
	position = screen_pos + Vector2(-42.0 + randf_range(-10.0, 10.0), -26.0)
	z_index = 42
	text = msg
	add_theme_font_size_override("font_size", font_sz)
	add_theme_color_override("font_color", col)
	add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.95))
	add_theme_constant_override("shadow_offset_x", 2)
	add_theme_constant_override("shadow_offset_y", 2)

	var tw: Tween = create_tween().set_parallel(true)
	tw.tween_property(self, "position:y", position.y - 52.0, 1.05).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "modulate:a", 0.0, 1.05).set_delay(0.35)
	tw.chain().tween_callback(queue_free)
