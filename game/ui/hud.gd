class_name Hud
extends Control
## HUD: corações, Insígnia (recarga), prompt de interação, diálogo, avisos, faixa de área, fade, pausa, final.

var world: World
var font: Font
var toast_text: String = ""
var toast_t: int = 0
var banner_text: String = ""
var banner_t: int = 0
var paused: bool = false
var pause_menu: Control = null
var ending: bool = false
var ending_t: int = 0
var icons: Dictionary = {}

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	font = UiTheme.font()
	world.toast.connect(func(t: String) -> void: toast_text = t; toast_t = 240)
	world.area_entered.connect(func(_id: String, title: String) -> void: banner_text = title; banner_t = 150)
	for n: String in ["heart_full", "heart_empty", "insignia", "panel"]:
		var p := "res://assets/ui/%s.png" % n
		if ResourceLoader.exists(p):
			icons[n] = load(p)

func _process(_d: float) -> void:
	if toast_t > 0: toast_t -= 1
	if banner_t > 0: banner_t -= 1
	if ending: ending_t += 1
	if world.input.mode == InputSource.Mode.LIVE and not paused:
		if world.defeated and world.defeat_t > 50:
			if Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("attack") or Input.is_action_just_pressed("ui_accept"):
				Sfx.play("ui_tick")
				world.respawn_at_checkpoint()
				return
			if Input.is_action_just_pressed("pause"):
				_to_title()
				return
		elif ending and ending_t > 180:
			if Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("ui_accept") or Input.is_action_just_pressed("pause"):
				_to_title()
				return
		elif Input.is_action_just_pressed("pause") and not ending and not world.defeated:
			toggle_pause()
	queue_redraw()

func toggle_pause() -> void:
	paused = not paused
	get_tree().paused = paused
	if paused:
		pause_menu = PauseMenu.new()
		pause_menu.hud = self
		add_child(pause_menu)
		Sfx.play("ui_open")
	elif pause_menu:
		pause_menu.queue_free()
		pause_menu = null

func _to_title() -> void:
	GameState.save_game()
	get_tree().paused = false
	get_tree().reload_current_scene()

func show_ending() -> void:
	ending = true
	ending_t = 0

func _draw() -> void:
	if world == null or world.player == null:
		return
	var p := world.player
	# corações
	for i in range(p.max_hp):
		var pos := Vector2(48 + i * 58, 44)
		var full := i < p.hp
		if icons.has("heart_full"):
			draw_texture(icons["heart_full"] if full else icons["heart_empty"], pos - Vector2(26, 26))
		else:
			_heart(pos, full)
	# Insígnia
	if GameState.has_insignia():
		var c := Vector2(70, 130)
		var k := 1.0 - float(p.power_cd) / float(world.controller_params.get("root_cooldown_frames", 360))
		draw_circle(c, 30, Color("#302A32", 0.8))
		if icons.has("insignia"):
			draw_texture(icons["insignia"], c - Vector2(24, 24), Color(1, 1, 1, 1.0 if k >= 1.0 else 0.45))
		else:
			draw_circle(c, 22, Color("#70E4D8", 1.0 if k >= 1.0 else 0.35))
		if k < 1.0:
			draw_arc(c, 30, -PI / 2, -PI / 2 + TAU * k, 32, Color("#70E4D8"), 5)
		draw_string(font, c + Vector2(40, 8), "[%s]" % Settings.key_name("power"), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("#FFF0CB"))
	# prompt de interação (acima do alvo)
	var t := world.interact_target
	if t != null and world.dialog.is_empty() and world.cutscene.is_empty():
		var sp := world.get_viewport().get_canvas_transform() * Vector2(t.px, t.py - 110)
		var txt := "[%s] %s" % [Settings.key_name("interact"), t.interact_prompt()]
		var w := font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		_panel(Rect2(sp.x - w / 2 - 14, sp.y - 30, w + 28, 42), 0.85)
		draw_string(font, Vector2(sp.x - w / 2, sp.y), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color("#FFF0CB"))
	# diálogo
	if not world.dialog.is_empty():
		var r := Rect2(260, 800, 1400, 220)
		_panel(r, 0.95)
		var sp_name := str(world.dialog.get("speaker", ""))
		if sp_name != "":
			draw_string(font, r.position + Vector2(36, 52), sp_name, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color("#EFC15A"))
		var line: String = (world.dialog["lines"] as Array)[int(world.dialog["i"])]
		draw_multiline_string(font, r.position + Vector2(36, 100 if sp_name != "" else 70), line, HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 72, 30, -1, Color("#FFF0CB"))
		draw_string(font, r.position + r.size - Vector2(220, 24), "[%s] continuar" % Settings.key_name("interact"), HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color("#C8C4AB"))
	# faixa de área
	if banner_t > 0:
		var a := minf(1.0, banner_t / 30.0)
		var bw := font.get_string_size(banner_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 44).x
		_panel(Rect2(960 - bw / 2 - 40, 120, bw + 80, 76), 0.8 * a)
		draw_string(font, Vector2(960 - bw / 2, 174), banner_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 44, Color("#FFF0CB", a))
	# aviso
	if toast_t > 0:
		var a2 := minf(1.0, toast_t / 30.0)
		var tw := font.get_string_size(toast_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 28).x
		_panel(Rect2(960 - tw / 2 - 30, 230, tw + 60, 56), 0.85 * a2)
		draw_string(font, Vector2(960 - tw / 2, 268), toast_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color("#FFF0CB", a2))
	# flash de tela (respeita redução)
	if world.flash_t > 0:
		draw_rect(Rect2(0, 0, 1920, 1080), Color("#FFF0CB", 0.25 * world.flash_t / 8.0))
	# fade
	var fa := world.fade_alpha()
	if fa > 0.0:
		draw_rect(Rect2(0, 0, 1920, 1080), Color("#1B2330", fa))
	if world.defeated:
		_draw_defeat()
	if ending:
		_draw_ending()

func _draw_ending() -> void:
	var a := minf(1.0, ending_t / 90.0)
	draw_rect(Rect2(0, 0, 1920, 1080), Color("#1B2330", 0.85 * a))
	var lines := ["A Cerva de Musgo está livre.", "O portão de raízes se abriu para as Gargantas de Pedra Velha...",
		"", "Fim do protótipo jogável MP01 — A Coroa das Feras", "",
		"Tempo: %s   Quedas: %d" % [_fmt_time(GameState.play_ticks), GameState.deaths], "", "Obrigado por jogar!",
		"" if ending_t <= 180 else "[%s] voltar ao título" % Settings.key_name("interact")]
	for i in range(lines.size()):
		var s: String = lines[i]
		var w := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 36).x
		draw_string(font, Vector2(960 - w / 2, 330 + i * 56), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 36, Color("#FFF0CB", a))

func _draw_defeat() -> void:
	var a := minf(1.0, world.defeat_t / 40.0)
	draw_rect(Rect2(0, 0, 1920, 1080), Color("#1B2330", 0.78 * a))
	var title := "Você caiu"
	var w := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 72).x
	draw_string(font, Vector2(960 - w / 2, 430), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 72, Color("#E53C9D", a))
	var sub := "Quedas: %d" % GameState.deaths
	var w2 := font.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
	draw_string(font, Vector2(960 - w2 / 2, 490), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color("#C8C4AB", a))
	if world.defeat_t > 50:
		var opts := ["[%s] Levantar na última pedra de descanso" % Settings.key_name("interact"),
			"[%s] Voltar ao título (Novo jogo reinicia a partida)" % Settings.key_name("pause")]
		for i in range(opts.size()):
			var s: String = opts[i]
			var w3 := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
			draw_string(font, Vector2(960 - w3 / 2, 600 + i * 52), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color("#FFF0CB", a))

static func _fmt_time(ticks: int) -> String:
	var s := ticks / 60
	return "%02d:%02d" % [s / 60, s % 60]

func _panel(r: Rect2, a: float) -> void:
	draw_rect(r, Color("#2B2430", 0.88 * a))
	draw_rect(r.grow(-4), Color("#985D38", 0.9 * a), false, 3.0)
	draw_rect(r, Color("#302A32", a), false, 2.0)

func _heart(c: Vector2, full: bool) -> void:
	var col := Color("#E9503F") if full else Color("#4C5860")
	var pts := PackedVector2Array()
	for i in range(24):
		var t := i / 24.0 * TAU
		var x := 16 * pow(sin(t), 3)
		var y := -(13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t))
		pts.append(c + Vector2(x, y) * 1.3)
	draw_colored_polygon(pts, col)
	pts.append(pts[0])
	draw_polyline(pts, Color("#302A32"), 3.0)
