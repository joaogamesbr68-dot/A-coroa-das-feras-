class_name Vfx
extends Node2D
## Efeitos curtos desenhados por código (sem partículas da engine) — avançam por tick de simulação.

var vname: String = ""
var t: int = 0
var life: int = 20
var opts: Dictionary = {}
var seed_: int = 0

func setup(n: String, at: Vector2, o: Dictionary) -> void:
	vname = n
	position = at
	opts = o
	seed_ = int(at.x * 13.0 + at.y * 7.0)
	match n:
		"hit": life = 12
		"clank": life = 10
		"dust": life = 18
		"root_burst": life = 40
		"sparkle": life = 36
		"stomp": life = 24
		"liberation": life = 120
		_: life = 20
	z_index = 10

func step() -> void:
	t += 1
	if t >= life:
		queue_free()
	else:
		queue_redraw()

func _draw() -> void:
	var k := float(t) / life
	var reduce: bool = Settings.reduce_flash
	match vname:
		"hit":
			var c := Color("#FFF0CB", 1.0 - k)
			for i in range(6):
				var a := i * TAU / 6.0 + seed_ * 0.1
				draw_line(Vector2.from_angle(a) * (6 + 24 * k), Vector2.from_angle(a) * (14 + 34 * k), c, 4.0 * (1.0 - k) + 1.0)
			if not reduce:
				draw_circle(Vector2.ZERO, 16 * (1.0 - k), Color("#EFC15A", 0.6 * (1.0 - k)))
		"clank":
			draw_arc(Vector2.ZERO, 10 + 20 * k, 0, TAU, 16, Color("#C8C4AB", 1.0 - k), 3)
		"dust":
			for i in range(4):
				var off := Vector2(-18 + i * 12, -4 - 10 * k)
				draw_circle(off, 8 * (1.0 - k) + 2, Color("#D9C7B4", 0.6 * (1.0 - k)))
		"root_burst":
			var r := 120.0 * minf(1.0, k * 3.0)
			draw_arc(Vector2.ZERO, r, 0, TAU, 40, Color("#70E4D8", 0.8 * (1.0 - k)), 5)
			for i in range(8):
				var a2 := i * TAU / 8.0 + 0.3
				var p := Vector2.from_angle(a2) * r * 0.8
				draw_line(p * 0.4, p, Color("#7A4E3A", 1.0 - k), 7)
				draw_circle(p, 6, Color("#A9A83A", 1.0 - k))
		"sparkle":
			for i in range(5):
				var a3 := i * TAU / 5.0 + k * 2.0
				var p2 := Vector2.from_angle(a3) * (10 + 30 * k) + Vector2(0, -20 * k)
				draw_circle(p2, 4 * (1.0 - k) + 1, Color("#EFC15A", 1.0 - k))
		"stomp":
			draw_arc(Vector2.ZERO, float(opts.get("radius", 160)) * k, 0, TAU, 48, Color("#E53C9D", 0.9 * (1.0 - k)), 6)
		"liberation":
			var rr := 400.0 * k
			draw_arc(Vector2.ZERO, rr, 0, TAU, 64, Color("#70E4D8", 0.7 * (1.0 - k)), 8)
			if not reduce:
				draw_circle(Vector2.ZERO, 200 * (1.0 - k), Color("#FFF0CB", 0.25 * (1.0 - k)))
