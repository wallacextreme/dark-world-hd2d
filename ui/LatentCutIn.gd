extends CanvasLayer
class_name LatentCutIn

const PEAK_DELAY: float = 0.28

var _band: PanelContainer = null
var _accent_bar: ColorRect = null
var _portrait_rect: TextureRect = null
var _hero_label: Label = null
var _title_label: Label = null


func _ready() -> void:
	layer = 25
	var root: Control = Control.new()
	root.name = "CutInRoot"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	_band = PanelContainer.new()
	_band.name = "CutInBand"
	_band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_band.anchor_left = 0.0
	_band.anchor_right = 1.0
	_band.anchor_top = 0.5
	_band.anchor_bottom = 0.5
	_band.offset_top = -64.0
	_band.offset_bottom = 64.0
	_band.grow_horizontal = Control.GROW_DIRECTION_BOTH
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = Color(0.038, 0.048, 0.082, 0.94)
	sb.border_color = Color("#e2bd68")
	sb.border_width_top = 3
	sb.border_width_bottom = 3
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.62)
	sb.shadow_size = 12
	sb.content_margin_left = 48
	sb.content_margin_right = 48
	sb.content_margin_top = 12
	sb.content_margin_bottom = 12
	_band.add_theme_stylebox_override("panel", sb)
	_band.modulate.a = 0.0
	root.add_child(_band)

	var deco_layer: Control = Control.new()
	deco_layer.name = "DecoLayer"
	deco_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	deco_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	_band.add_child(deco_layer)

	_accent_bar = ColorRect.new()
	_accent_bar.name = "AccentStripe"
	_accent_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_accent_bar.color = Color(0.96, 0.82, 0.38, 0.20)
	_accent_bar.set_anchors_preset(Control.PRESET_FULL_RECT)
	deco_layer.add_child(_accent_bar)

	# Crisp inner double gold trim hairlines (safe inside plain Control!)
	for edge_cfg: Array in [["TopHairline", 0.0, 0.0, 4.0, 5.0], ["BotHairline", 1.0, 1.0, -5.0, -4.0]]:
		var hl: ColorRect = ColorRect.new()
		hl.name = str(edge_cfg[0])
		hl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hl.anchor_left = 0.0
		hl.anchor_right = 1.0
		hl.anchor_top = float(edge_cfg[1])
		hl.anchor_bottom = float(edge_cfg[2])
		hl.offset_top = float(edge_cfg[3])
		hl.offset_bottom = float(edge_cfg[4])
		hl.color = Color(0.92, 0.78, 0.44, 0.55)
		deco_layer.add_child(hl)

	var hbox: HBoxContainer = HBoxContainer.new()
	hbox.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hbox.alignment = BoxContainer.ALIGNMENT_CENTER
	hbox.add_theme_constant_override("separation", 22)
	_band.add_child(hbox)

	var portrait_frame: PanelContainer = PanelContainer.new()
	portrait_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var p_sb: StyleBoxFlat = StyleBoxFlat.new()
	p_sb.bg_color = Color(0.08, 0.10, 0.16, 0.95)
	p_sb.border_color = Color("#f5d061")
	p_sb.set_border_width_all(2)
	p_sb.set_corner_radius_all(3)
	p_sb.set_content_margin_all(3)
	portrait_frame.add_theme_stylebox_override("panel", p_sb)
	hbox.add_child(portrait_frame)

	_portrait_rect = TextureRect.new()
	_portrait_rect.name = "Portrait"
	_portrait_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_portrait_rect.custom_minimum_size = Vector2(96, 96)
	_portrait_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	portrait_frame.add_child(_portrait_rect)

	var text_col: VBoxContainer = VBoxContainer.new()
	text_col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	text_col.alignment = BoxContainer.ALIGNMENT_CENTER
	text_col.add_theme_constant_override("separation", 4)
	hbox.add_child(text_col)

	_hero_label = Label.new()
	_hero_label.name = "HeroSubLabel"
	_hero_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_label.add_theme_font_size_override("font_size", 13)
	_hero_label.add_theme_color_override("font_color", Color("#f5d061"))
	_hero_label.add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.92))
	_hero_label.add_theme_constant_override("shadow_offset_x", 2)
	_hero_label.add_theme_constant_override("shadow_offset_y", 2)
	text_col.add_child(_hero_label)

	_title_label = Label.new()
	_title_label.name = "PowerTitleLabel"
	_title_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_title_label.add_theme_font_size_override("font_size", 24)
	_title_label.add_theme_color_override("font_color", Color("#f5f2e8"))
	_title_label.add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.95))
	_title_label.add_theme_constant_override("shadow_offset_x", 2)
	_title_label.add_theme_constant_override("shadow_offset_y", 2)
	text_col.add_child(_title_label)


func play_cutin(hero_id: String, hero_name: String, power_title: String, accent_col: Color) -> void:
	if not is_inside_tree() or _band == null:
		queue_free()
		return
	var p_path: String = "res://assets/ui/portraits/portrait_%s.png" % hero_id.to_lower()
	if not ResourceLoader.exists(p_path):
		p_path = "res://assets/ui/portraits/portrait_vael.png"
	_portrait_rect.texture = load(p_path) as Texture2D
	_hero_label.text = "PODER LATENTE — %s" % hero_name.to_upper()
	_title_label.text = power_title.to_upper()
	_accent_bar.color = Color(accent_col.r, accent_col.g, accent_col.b, 0.16)

	var sb: StyleBoxFlat = _band.get_theme_stylebox("panel") as StyleBoxFlat
	if sb != null:
		sb.border_color = Color("#e2bd68").lerp(accent_col, 0.32)
		sb.shadow_color = Color(accent_col.r * 0.25, accent_col.g * 0.22, accent_col.b * 0.28, 0.65)

	_band.position.x = -340.0
	_band.modulate.a = 0.0

	var tw: Tween = create_tween()
	tw.set_parallel(true)
	tw.tween_property(_band, "position:x", 0.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(_band, "modulate:a", 1.0, 0.12)
	tw.set_parallel(false)
	tw.tween_interval(0.66)
	tw.set_parallel(true)
	tw.tween_property(_band, "position:x", 340.0, 0.22).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_property(_band, "modulate:a", 0.0, 0.20)
	tw.chain().tween_callback(queue_free)
