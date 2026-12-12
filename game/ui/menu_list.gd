class_name MenuList
extends Control
## Lista de menu navegável por teclado/gamepad (ui_up/down/left/right/accept/cancel), foco visível.
## items: [{label, action:Callable, value:Callable(opcional), adjust:Callable(dir)}]

signal cancelled

var items: Array = []
var sel: int = 0
var title: String = ""
var font: Font
var origin: Vector2 = Vector2(960, 360)
var width: float = 760.0
var rebinding: String = ""
var subtitle: String = ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_preset(Control.PRESET_FULL_RECT)
	font = UiTheme.font()

func _process(_d: float) -> void:
	queue_redraw()

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if rebinding != "":
		if event is InputEventKey and event.pressed:
			var k := (event as InputEventKey).physical_keycode
			if k != KEY_ESCAPE:
				Settings.rebind(rebinding, k)
			rebinding = ""
			get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("ui_down"):
		sel = (sel + 1) % items.size()
		Sfx.play("ui_tick")
	elif event.is_action_pressed("ui_up"):
		sel = (sel - 1 + items.size()) % items.size()
		Sfx.play("ui_tick")
	elif event.is_action_pressed("ui_left") or event.is_action_pressed("ui_right"):
		var it: Dictionary = items[sel]
		if it.has("adjust"):
			(it["adjust"] as Callable).call(-1 if event.is_action_pressed("ui_left") else 1)
			Sfx.play("ui_tick")
	elif event.is_action_pressed("ui_accept"):
		var it2: Dictionary = items[sel]
		if it2.has("action"):
			Sfx.play("ui_confirm")
			(it2["action"] as Callable).call()
	elif event.is_action_pressed("ui_cancel"):
		cancelled.emit()
	else:
		return
	get_viewport().set_input_as_handled()

func _draw() -> void:
	var h := 64.0
	var top := origin.y
	if title != "":
		var tw := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 54).x
		draw_string(font, Vector2(origin.x - tw / 2, top - 40), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 54, Color("#FFF0CB"))
	if subtitle != "":
		var sw := font.get_string_size(subtitle, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		draw_string(font, Vector2(origin.x - sw / 2, top - 4), subtitle, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color("#C8C4AB"))
	for i in range(items.size()):
		var it: Dictionary = items[i]
		var r := Rect2(origin.x - width / 2, top + 20 + i * (h + 10), width, h)
		var focused := i == sel
		draw_rect(r, Color("#2B2430", 0.92))
		draw_rect(r.grow(-4), Color("#EFC15A") if focused else Color("#985D38"), false, 4.0 if focused else 2.0)
		var label: String = it["label"]
		if it.has("value"):
			label += "   ‹ %s ›" % str((it["value"] as Callable).call())
		if rebinding != "" and focused:
			label = "Pressione a nova tecla (Esc cancela)"
		draw_string(font, r.position + Vector2(28, 42), label, HORIZONTAL_ALIGNMENT_LEFT, width - 56, 28, Color("#FFF0CB") if focused else Color("#D9C7B4"))
		if focused:
			draw_colored_polygon(PackedVector2Array([r.position + Vector2(-26, 22), r.position + Vector2(-10, 32), r.position + Vector2(-26, 42)]), Color("#EFC15A"))
