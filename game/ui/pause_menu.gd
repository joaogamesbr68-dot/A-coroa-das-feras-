class_name PauseMenu
extends Control
## Pausa: continuar, opções de acessibilidade, controles (remapear), voltar ao título.

var hud: Hud
var menu: MenuList
var page: String = "main"

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_preset(Control.PRESET_FULL_RECT)
	menu = MenuList.new()
	add_child(menu)
	menu.cancelled.connect(_back)
	_show_main()

func _draw() -> void:
	draw_rect(Rect2(0, 0, 1920, 1080), Color("#1B2330", 0.72))

func _back() -> void:
	if page == "main":
		hud.toggle_pause()
	else:
		Settings.save_settings()
		_show_main()

func _show_main() -> void:
	page = "main"
	menu.title = "Pausa"
	menu.subtitle = ""
	menu.sel = 0
	menu.items = [
		{"label": "Continuar", "action": func() -> void: hud.toggle_pause()},
		{"label": "Opções e acessibilidade", "action": _show_options},
		{"label": "Controles", "action": _show_controls},
		{"label": "Salvar e voltar ao título", "action": _to_title},
	]

func _show_options() -> void:
	page = "options"
	menu.title = "Opções"
	menu.subtitle = "← → ajusta · Esc volta"
	menu.sel = 0
	menu.items = OptionsItems.build()

func _show_controls() -> void:
	page = "controls"
	menu.title = "Controles"
	menu.subtitle = "Enter remapeia (teclado) · gamepad: A interagir, X atacar, B esquivar, Y poder"
	menu.sel = 0
	var its: Array = []
	var names := {"move_up": "Cima", "move_down": "Baixo", "move_left": "Esquerda", "move_right": "Direita",
		"attack": "Atacar", "dodge": "Esquivar", "interact": "Interagir", "power": "Insígnia", "pause": "Pausa"}
	for a: String in names:
		var act := a
		its.append({"label": names[a], "value": func() -> String: return Settings.key_name(act),
			"action": func() -> void: menu.rebinding = act})
	its.append({"label": "Restaurar padrão", "action": func() -> void: Settings.reset_bindings()})
	menu.items = its

func _to_title() -> void:
	GameState.save_game()
	get_tree().paused = false
	get_tree().reload_current_scene()
