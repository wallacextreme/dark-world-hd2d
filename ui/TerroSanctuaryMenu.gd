class_name TerroSanctuaryMenu
extends Control

signal expedition_launch_requested(structure: int, start_floor: int, resume_active: bool)
signal equipment_requested
signal menu_closed

@onready var title_label: Label = $MainPanel/Margin/RootVBox/HeaderRow/TitleLabel
@onready var subtitle_label: Label = $MainPanel/Margin/RootVBox/HeaderRow/SubtitleLabel
@onready var overview_row: HBoxContainer = $MainPanel/Margin/RootVBox/OverviewRow
@onready var catalog_panel: PanelContainer = $MainPanel/Margin/RootVBox/CatalogPanel
@onready var catalog_list: RichTextLabel = $MainPanel/Margin/RootVBox/CatalogPanel/Margin/VBox/CatalogScroll/CatalogText

@onready var fosso_stats: RichTextLabel = $MainPanel/Margin/RootVBox/OverviewRow/FossoPanel/Margin/VBox/FossoStats
@onready var btn_fosso_continue: Button = $MainPanel/Margin/RootVBox/OverviewRow/FossoPanel/Margin/VBox/BtnFossoContinue
@onready var btn_fosso_checkpoint: Button = $MainPanel/Margin/RootVBox/OverviewRow/FossoPanel/Margin/VBox/BtnFossoCheckpoint
@onready var btn_fosso_new: Button = $MainPanel/Margin/RootVBox/OverviewRow/FossoPanel/Margin/VBox/BtnFossoNew

@onready var torre_stats: RichTextLabel = $MainPanel/Margin/RootVBox/OverviewRow/TorrePanel/Margin/VBox/TorreStats
@onready var btn_torre_continue: Button = $MainPanel/Margin/RootVBox/OverviewRow/TorrePanel/Margin/VBox/BtnTorreContinue
@onready var btn_torre_checkpoint: Button = $MainPanel/Margin/RootVBox/OverviewRow/TorrePanel/Margin/VBox/BtnTorreCheckpoint
@onready var btn_torre_new: Button = $MainPanel/Margin/RootVBox/OverviewRow/TorrePanel/Margin/VBox/BtnTorreNew

@onready var btn_toggle_catalog: Button = $MainPanel/Margin/RootVBox/FooterRow/BtnToggleCatalog
@onready var btn_equip: Button = $MainPanel/Margin/RootVBox/FooterRow/BtnEquip
@onready var btn_close: Button = $MainPanel/Margin/RootVBox/FooterRow/BtnClose

var _catalog_mode: bool = false
var _focus_target_structure: String = "overview"


func _ready() -> void:
	visible = false
	if catalog_panel != null:
		catalog_panel.visible = false
	for b: Button in [
		btn_fosso_continue, btn_fosso_checkpoint, btn_fosso_new,
		btn_torre_continue, btn_torre_checkpoint, btn_torre_new,
		btn_toggle_catalog, btn_equip, btn_close,
	]:
		if b != null:
			b.mouse_entered.connect(func() -> void:
				if not b.disabled and b.visible:
					b.grab_focus()
			)

	if btn_fosso_continue != null:
		btn_fosso_continue.pressed.connect(_on_launch.bind(TerroTypes.Structure.FOSSO, true, false))
	if btn_fosso_checkpoint != null:
		btn_fosso_checkpoint.pressed.connect(_on_launch.bind(TerroTypes.Structure.FOSSO, false, true))
	if btn_fosso_new != null:
		btn_fosso_new.pressed.connect(_on_launch.bind(TerroTypes.Structure.FOSSO, false, false))

	if btn_torre_continue != null:
		btn_torre_continue.pressed.connect(_on_launch.bind(TerroTypes.Structure.TORRE, true, false))
	if btn_torre_checkpoint != null:
		btn_torre_checkpoint.pressed.connect(_on_launch.bind(TerroTypes.Structure.TORRE, false, true))
	if btn_torre_new != null:
		btn_torre_new.pressed.connect(_on_launch.bind(TerroTypes.Structure.TORRE, false, false))

	if btn_toggle_catalog != null:
		btn_toggle_catalog.pressed.connect(_on_toggle_catalog)
	if btn_equip != null:
		btn_equip.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			close_menu()
			equipment_requested.emit()
		)
	if btn_close != null:
		btn_close.pressed.connect(close_menu)


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_cancel"):
		if _catalog_mode:
			_on_toggle_catalog()
		else:
			close_menu()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			if _catalog_mode:
				_on_toggle_catalog()
			else:
				close_menu()
			get_viewport().set_input_as_handled()


func open_menu(focus_structure: String = "overview") -> void:
	_focus_target_structure = focus_structure.to_lower()
	_catalog_mode = false
	if overview_row != null:
		overview_row.visible = true
	if catalog_panel != null:
		catalog_panel.visible = false
	if btn_toggle_catalog != null:
		btn_toggle_catalog.text = "Catálogo das 30 Regiões"

	GameManager.set_state(GameManager.GameState.MENU)
	refresh_ui()
	visible = true
	await get_tree().process_frame
	_grab_initial_focus()


func close_menu() -> void:
	if not visible:
		return
	AudioManager.play_sfx("ui_cancel")
	visible = false
	if GameManager.current_state == GameManager.GameState.MENU:
		GameManager.set_state(GameManager.GameState.EXPLORATION)
	menu_closed.emit()


func refresh_ui() -> void:
	var f_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.FOSSO)
	var t_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.TORRE)

	if subtitle_label != null:
		subtitle_label.text = "Ouro: %d G   |   Party: %d Heróis" % [GameManager.gold, GameManager.party.size()]

	if fosso_stats != null:
		var f_cur_txt: String = ("Andar %d" % int(f_sum["current_floor"])) if bool(f_sum["has_active_expedition"]) else "Nenhuma ativa"
		fosso_stats.text = (
			"[color=#ff7a7a][b]150 NÍVEIS DE DESCIDA[/b][/color]\n\n"
			+ "[color=#c8bfa8]Maior Nível Alcançado:[/color] %d / 150\n" % int(f_sum["highest_floor"])
			+ "[color=#c8bfa8]Nível Atual da Expedição:[/color] %s\n" % f_cur_txt
			+ "[color=#c8bfa8]Chefes Derrotados:[/color] %d / 15\n" % int(f_sum["bosses_defeated_count"])
			+ "[color=#c8bfa8]Regiões Desbloqueadas:[/color] %d / 15\n" % int(f_sum["unlocked_regions_count"])
			+ "[color=#c8bfa8]Último Checkpoint:[/color] Andar %d\n" % int(f_sum["last_checkpoint"])
			+ "[color=#c8bfa8]Recompensas Obtidas:[/color] %d" % int(f_sum["claimed_rewards_count"])
		)

	if torre_stats != null:
		var t_cur_txt: String = ("Andar %d" % int(t_sum["current_floor"])) if bool(t_sum["has_active_expedition"]) else "Nenhuma ativa"
		torre_stats.text = (
			"[color=#7ce8ff][b]150 NÍVEIS DE ASCENSÃO[/b][/color]\n\n"
			+ "[color=#c8bfa8]Maior Nível Alcançado:[/color] %d / 150\n" % int(t_sum["highest_floor"])
			+ "[color=#c8bfa8]Nível Atual da Expedição:[/color] %s\n" % t_cur_txt
			+ "[color=#c8bfa8]Chefes Derrotados:[/color] %d / 15\n" % int(t_sum["bosses_defeated_count"])
			+ "[color=#c8bfa8]Regiões Desbloqueadas:[/color] %d / 15\n" % int(t_sum["unlocked_regions_count"])
			+ "[color=#c8bfa8]Último Checkpoint:[/color] Andar %d\n" % int(t_sum["last_checkpoint"])
			+ "[color=#c8bfa8]Recompensas Obtidas:[/color] %d" % int(t_sum["claimed_rewards_count"])
		)

	var f_active: bool = bool(f_sum["has_active_expedition"])
	var f_ckpt: int = int(f_sum["last_checkpoint"])
	if btn_fosso_continue != null:
		btn_fosso_continue.disabled = not f_active
		btn_fosso_continue.text = ("Continuar Expedição (Andar %d)" % int(f_sum["current_floor"])) if f_active else "Continuar (Sem Expedição Ativa)"
	if btn_fosso_checkpoint != null:
		btn_fosso_checkpoint.text = "Iniciar do Checkpoint (Andar %d)" % f_ckpt
	if btn_fosso_new != null:
		btn_fosso_new.text = "Nova Expedição no Fosso (Nível 1)"

	var t_active: bool = bool(t_sum["has_active_expedition"])
	var t_ckpt: int = int(t_sum["last_checkpoint"])
	if btn_torre_continue != null:
		btn_torre_continue.disabled = not t_active
		btn_torre_continue.text = ("Continuar Expedição (Andar %d)" % int(t_sum["current_floor"])) if t_active else "Continuar (Sem Expedição Ativa)"
	if btn_torre_checkpoint != null:
		btn_torre_checkpoint.text = "Iniciar do Checkpoint (Andar %d)" % t_ckpt
	if btn_torre_new != null:
		btn_torre_new.text = "Nova Expedição na Torre (Nível 1)"

	_refresh_catalog_text()


func _refresh_catalog_text() -> void:
	if catalog_list == null:
		return
	var f_tr: Dictionary = GameManager.terro_progress.get_track(TerroTypes.Structure.FOSSO)
	var t_tr: Dictionary = GameManager.terro_progress.get_track(TerroTypes.Structure.TORRE)
	var f_un: Dictionary = f_tr.get("unlocked_regions", {}) as Dictionary
	var f_bs: Dictionary = f_tr.get("defeated_bosses", {}) as Dictionary
	var t_un: Dictionary = t_tr.get("unlocked_regions", {}) as Dictionary
	var t_bs: Dictionary = t_tr.get("defeated_bosses", {}) as Dictionary

	var lines: Array[String] = []
	lines.append("[color=#ff7a7a][b]═══ O FOSSO (15 REGIÕES • 1–150) ═══[/b][/color]")
	for r: TerroRegionData in TerroCatalog.get_regions_for_structure(TerroTypes.Structure.FOSSO):
		var un: bool = bool(f_un.get(r.id, false))
		var b_dead: bool = bool(f_bs.get(r.boss_id, false))
		var st_tag: String = "[color=#6ee68a]Desbloqueada[/color]" if un else "[color=#8a8f9b]Bloqueada[/color]"
		var b_tag: String = "[color=#ffdf5a]★ %s (Derrotado)[/color]" % r.boss_name if b_dead else "%s" % r.boss_name
		lines.append("R%02d (%d–%d) [b]%s[/b] — %s | Chefe: %s" % [r.region_index, r.floor_start, r.floor_end, r.nome, st_tag, b_tag])

	lines.append("\n[color=#7ce8ff][b]═══ A TORRE (15 REGIÕES • 1–150) ═══[/b][/color]")
	for r: TerroRegionData in TerroCatalog.get_regions_for_structure(TerroTypes.Structure.TORRE):
		var un: bool = bool(t_un.get(r.id, false))
		var b_dead: bool = bool(t_bs.get(r.boss_id, false))
		var st_tag: String = "[color=#6ee68a]Desbloqueada[/color]" if un else "[color=#8a8f9b]Bloqueada[/color]"
		var b_tag: String = "[color=#ffdf5a]★ %s (Derrotado)[/color]" % r.boss_name if b_dead else "%s" % r.boss_name
		lines.append("R%02d (%d–%d) [b]%s[/b] — %s | Guardião: %s" % [r.region_index, r.floor_start, r.floor_end, r.nome, st_tag, b_tag])

	catalog_list.text = "\n".join(lines)


func _on_toggle_catalog() -> void:
	_catalog_mode = not _catalog_mode
	AudioManager.play_sfx("ui_move")
	if overview_row != null:
		overview_row.visible = not _catalog_mode
	if catalog_panel != null:
		catalog_panel.visible = _catalog_mode
	if btn_toggle_catalog != null:
		btn_toggle_catalog.text = "Voltar ao Resumo" if _catalog_mode else "Catálogo das 30 Regiões"
	if _catalog_mode and btn_toggle_catalog != null:
		btn_toggle_catalog.grab_focus()
	else:
		_grab_initial_focus()


func _grab_initial_focus() -> void:
	if _focus_target_structure == "torre":
		if btn_torre_continue != null and not btn_torre_continue.disabled:
			btn_torre_continue.grab_focus()
		elif btn_torre_checkpoint != null:
			btn_torre_checkpoint.grab_focus()
		return
	if btn_fosso_continue != null and not btn_fosso_continue.disabled:
		btn_fosso_continue.grab_focus()
	elif btn_fosso_checkpoint != null:
		btn_fosso_checkpoint.grab_focus()


func _on_launch(structure: TerroTypes.Structure, resume_active: bool, from_checkpoint: bool) -> void:
	var summary: Dictionary = GameManager.terro_progress.get_summary(structure)
	var target_floor: int = 1
	if resume_active and bool(summary["has_active_expedition"]):
		target_floor = int(summary["current_floor"])
	elif from_checkpoint:
		target_floor = int(summary["last_checkpoint"])
	AudioManager.play_sfx("ui_confirm")
	visible = false
	if GameManager.current_state == GameManager.GameState.MENU:
		GameManager.set_state(GameManager.GameState.EXPLORATION)
	expedition_launch_requested.emit(int(structure), clampi(target_floor, 1, 150), resume_active)
