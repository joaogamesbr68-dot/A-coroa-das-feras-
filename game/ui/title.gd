extends Control
## Tela de título: Novo jogo, Continuar, Opções, Sair.

signal start_game(mode: String)

var menu: MenuList
var t: int = 0
var art: Texture2D = null
var page: String = "main"

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	if ResourceLoader.exists("res://assets/ui/title_bg.png"):
		art = load("res://assets/ui/title_bg.png")
	menu = MenuList.new()
	menu.origin = Vector2(960, 600)
	menu.width = 560
	add_child(menu)
	menu.cancelled.connect(func() -> void: if page != "main": Settings.save_settings(); _main())
	_main()
	Sfx.music("title")

func _main() -> void:
	page = "main"
	menu.title = ""
	menu.subtitle = ""
	menu.sel = 1 if GameState.has_save() else 0
	var its: Array = [{"label": "Novo jogo", "action": func() -> void: start_game.emit("new")}]
	if GameState.has_save():
		its.append({"label": "Continuar", "action": func() -> void: start_game.emit("continue")})
	its.append({"label": "Opções", "action": _options})
	its.append({"label": "Sair", "action": func() -> void: get_tree().quit()})
	menu.items = its

func _options() -> void:
	page = "options"
	menu.title = "Opções"
	menu.sel = 0
	menu.items = OptionsItems.build()

func _process(_d: float) -> void:
	t += 1
	queue_redraw()

func _draw() -> void:
	if art:
		draw_texture_rect(art, Rect2(0, 0, 1920, 1080), false)
	else:
		draw_rect(Rect2(0, 0, 1920, 1080), Color("#293D55"))
	var f := UiTheme.font()
	var title := "A Coroa das Feras"
	var w := f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 110).x
	draw_string(f, Vector2(960 - w / 2 + 5, 305), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 110, Color("#302A32", 0.8))
	draw_string(f, Vector2(960 - w / 2, 300), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 110, Color("#FFF0CB"))
	var sub := "Demonstração VS01 — O Bosque da Raiz Alta"
	var sw := f.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 32).x
	draw_string(f, Vector2(960 - sw / 2, 370), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 32, Color("#EFC15A"))
	var hint := "Mover: WASD/setas · Atacar: J · Esquivar: K · Interagir: E · Insígnia: L · Pausa: Esc"
	var hw := f.get_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
	draw_string(f, Vector2(960 - hw / 2, 1040), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("#FFF0CB", 0.85))
