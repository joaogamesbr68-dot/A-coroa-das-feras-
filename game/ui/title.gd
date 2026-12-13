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

## fundo provisório por código (MP01): céu noturno, lua, três planos de copas e vaga-lumes
func _draw_backdrop() -> void:
	for i in range(12):
		var y0 := i * 90.0
		draw_rect(Rect2(0, y0, 1920, 90), Color("#293D55").lerp(Color("#355E55"), i / 11.0))
	draw_circle(Vector2(1540, 190), 70, Color("#FFF0CB", 0.9))
	draw_circle(Vector2(1515, 175), 70, Color("#293D55", 0.35))
	var layers := [[Color("#2B4A44"), 640.0, 150.0], [Color("#244038"), 760.0, 120.0], [Color("#1B2F2A"), 900.0, 100.0]]
	for li in range(layers.size()):
		var col: Color = layers[li][0]
		var base: float = layers[li][1]
		var r: float = layers[li][2]
		var x := -60.0 + li * 70.0
		var k := 0
		while x < 2000.0:
			var hh := sin(k * 1.7 + li) * 40.0
			draw_circle(Vector2(x, base + hh), r, col)
			x += r * 1.25
			k += 1
		draw_rect(Rect2(0, base + 40, 1920, 1080 - base), col)
	for j in range(28):
		var fx := fmod(j * 211.0 + t * (0.3 + 0.05 * (j % 5)), 1920.0)
		var fy := 520.0 + fmod(j * 97.0, 420.0) + sin(t * 0.03 + j) * 18.0
		var a := 0.4 + 0.4 * sin(t * 0.07 + j * 1.3)
		draw_circle(Vector2(fx, fy), 5, Color("#EFC15A", a * 0.35))
		draw_circle(Vector2(fx, fy), 2.5, Color("#FFF0CB", a))
	# coroa de galhada (motivo do título): galhos de madeira com pontas ciano
	var c := Vector2(960, 150)
	for s in [-1, 1]:
		draw_line(c + Vector2(s * 12, 30), c + Vector2(s * 70, -40), Color("#985D38"), 9)
		draw_line(c + Vector2(s * 40, -4), c + Vector2(s * 100, 0), Color("#985D38"), 7)
		draw_line(c + Vector2(s * 58, -24), c + Vector2(s * 54, -70), Color("#985D38"), 7)
		for tip: Vector2 in [Vector2(s * 70, -40), Vector2(s * 100, 0), Vector2(s * 54, -70)]:
			draw_circle(c + tip, 7 + 2 * sin(t * 0.08), Color("#70E4D8"))
	draw_circle(c + Vector2(0, 34), 16, Color("#EFC15A"))

func _process(_d: float) -> void:
	t += 1
	queue_redraw()

func _draw() -> void:
	if art:
		draw_texture_rect(art, Rect2(0, 0, 1920, 1080), false)
	else:
		_draw_backdrop()
	var f := UiTheme.font()
	var title := "A Coroa das Feras"
	var w := f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 110).x
	draw_string(f, Vector2(960 - w / 2 + 5, 305), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 110, Color("#302A32", 0.8))
	draw_string(f, Vector2(960 - w / 2, 300), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 110, Color("#FFF0CB"))
	var sub := "Protótipo jogável MP01 — O Bosque da Raiz Alta"
	var sw := f.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 32).x
	draw_string(f, Vector2(960 - sw / 2, 370), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 32, Color("#EFC15A"))
	var hint := "Mover: WASD/setas · Atacar: J · Esquivar: K · Interagir: E · Insígnia: L · Pausa: Esc"
	var hw := f.get_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
	draw_string(f, Vector2(960 - hw / 2, 1040), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("#FFF0CB", 0.85))
