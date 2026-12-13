extends Enemy
## Cerva Guardiã (data/enemies/cerva.json): chefe do templo. Três padrões (investida, pisão, linhas de raízes),
## duas fases (fase 2 em hp <= 12, pausas menores). Não morre: ao zerar a vida é LIBERTADA (cena "liberation",
## que concede a Insígnia) e permanece na sala, curada da corrupção.

var phase: int = 1
var pattern: String = ""
var dir: Vector2 = Vector2.DOWN
var lines: Array = []       ## faixas de raízes: [{"vertical":bool, "at":float}]
var pause_t: int = 0
var started: bool = false
var shifting: int = 0
var liberated: bool = false
var corruption: float = 1.0
var charge_px: float = 0.0
var stunned: bool = false
var last_pattern: String = ""

func configure() -> void:
	max_hp = int(params.get("hp", 24))
	contact_dmg = 0
	hx = 40.0
	hy = 30.0
	hurt_r = 48.0
	body_h = 70.0
	color = Color("#F4E4BB")

func knock_resist() -> float:
	return 0.0

func is_boss() -> bool:
	return true

func root(_frames: int) -> void:
	pass

func take_hit(dmg: int, from: Vector2, src: String) -> bool:
	if not started or liberated or shifting > 0:
		return false
	if not alive or invuln > 0:
		return false
	hp -= dmg
	flash = 8
	invuln = 6
	world._log("boss_hit", {"id": eid, "hp": hp})
	if hp <= 0:
		_liberate()
	elif phase == 1 and hp <= 12:
		phase = 2
		shifting = 90
		lines = []
		set_state(E.IDLE)
		world.shake(10.0, 30)
		world.screen_flash(10)
		world.toast.emit("A corrupção se agita na Cerva!")
	return true

func _liberate() -> void:
	liberated = true
	release_token()
	alive = false
	est = E.DEAD
	lines = []
	room.set_flag("room_clear")
	world._log("enemy_down", {"id": eid, "kind": "cerva", "liberated": true})
	world.start_cutscene("liberation", {"length": 210})

func cutscene_tick(cs: Dictionary) -> void:
	if str(cs.get("name", "")) == "liberation":
		var t := int(cs.get("t", 0))
		corruption = maxf(0.0, 1.0 - float(t) / 150.0)
		if t == 1:
			Sfx.play("seal")
			world.screen_flash(16)
		if t % 20 == 0:
			world.spawn_vfx("sparkle", Vector2(px, py - body_h - 30), {})

func think() -> void:
	if not started:
		if dist_player() < 8.0 * 64.0 or engaged:
			started = true
			engaged = true
			pause_t = 80
			world.toast.emit("Cerva Guardiã — liberte-a da corrupção")
		return
	if shifting > 0:
		shifting -= 1
		if shifting == 0:
			pause_t = 30
		return
	match est:
		E.IDLE, E.CHASE:
			pause_t -= 1
			aim = to_player().normalized()
			if pause_t <= 0 and request_token():
				var opts := ["charge", "stomp", "root_lines"]
				opts.erase(last_pattern)
				if dist_player() < 200.0 and last_pattern != "stomp":
					pattern = "stomp"
				else:
					pattern = opts[rng.randi_n(opts.size())]
				last_pattern = pattern
				if pattern == "root_lines":
					var vertical := rng.randi_n(2) == 0
					var c := player().px if vertical else player().py
					lines = []
					for k in [-1, 0, 1]:
						lines.append({"vertical": vertical, "at": c + k * 192.0})
				set_state(E.TELEGRAPH)
		E.TELEGRAPH:
			var tel: int = {"charge": 45, "stomp": 40, "root_lines": 50}[pattern]
			if pattern == "charge" and et < tel - 6:
				dir = to_player().normalized() if to_player().length() > 1.0 else dir
				aim = dir
			if et >= tel:
				charge_px = 0.0
				Sfx.play("swing3" if pattern == "charge" else "clank")
				if pattern == "stomp":
					world.shake(8.0, 12)
					world.spawn_vfx("dust", Vector2(px, py), {})
				set_state(E.ATTACK)
		E.ATTACK:
			match pattern:
				"charge":
					var step := 640.0 / 60.0
					var rr := move(dir.x * step, dir.y * step)
					charge_px += step
					hit_body(1)
					if bool(rr[2]) or bool(rr[3]) or et >= 48 or charge_px >= 960.0:
						stunned = bool(rr[2]) or bool(rr[3])
						if stunned:
							world.shake(6.0, 10)
							Sfx.play("clank")
						set_state(E.RECOVER)
				"stomp":
					hit_circle(Vector2(px, py), 192.0, 1)
					if et >= 6:
						set_state(E.RECOVER)
				"root_lines":
					var p := player()
					for l: Dictionary in lines:
						var d := absf((p.px if l["vertical"] else p.py) - float(l["at"]))
						if d < 32.0 + (p.hx if l["vertical"] else p.hy):
							world.hit_player(1, Vector2(p.px, p.py) + Vector2(0, -1), "root_lines")
					if et >= 20:
						lines = []
						set_state(E.RECOVER)
		E.RECOVER:
			var dur := 36 + (40 if stunned else 0)
			if pattern != "charge":
				dur = 30
			if et >= dur:
				stunned = false
				pause_t = (70 + rng.randi_n(21)) if phase == 1 else 50
				release_token()
				set_state(E.IDLE)

func _draw() -> void:
	var o := Vector2(px, py)
	for l: Dictionary in lines:
		var a := 0.12 + 0.3 * float(et) / 50.0 if est == E.TELEGRAPH else 0.85
		var col := Color("#E53C9D", a) if est == E.TELEGRAPH else Color("#79335F", a)
		var r := Rect2()
		if l["vertical"]:
			r = Rect2(Vector2(float(l["at"]) - 32.0, 0) - o, Vector2(64, room.h * Room.TILE))
		else:
			r = Rect2(Vector2(0, float(l["at"]) - 32.0) - o, Vector2(room.w * Room.TILE, 64))
		draw_rect(r, col)
	if est == E.TELEGRAPH and pattern == "stomp":
		draw_ground_ring(o, 192.0, Color("#E53C9D"), 0.06 + 0.25 * float(et) / 40.0)
	if est == E.ATTACK and pattern == "stomp":
		draw_ground_ring(o, 192.0, Color("#FFF0CB"), 0.35)
	if est == E.TELEGRAPH and pattern == "charge":
		draw_line(Vector2.ZERO, dir * 960.0, Color("#E53C9D", 0.3 + 0.4 * float(et) / 45.0), 14)
	# corpo
	var c := Vector2(0, -body_h)
	var body := Color("#F4E4BB")
	if flash > 0:
		body = Color("#FFFFFF")
	draw_circle(Vector2(0, 6), 56, Color(0, 0, 0, 0.22))
	# patas
	for sx in [-24, 24]:
		draw_line(Vector2(sx, -30), Vector2(sx, 0), Color("#985D38"), 9)
	draw_circle(c + Vector2(0, 22), 46, body)
	draw_arc(c + Vector2(0, 22), 46, 0, TAU, 32, Color("#302A32"), 4)
	# musgo no dorso
	draw_circle(c + Vector2(-14, 4), 18, Color("#8DB65B"))
	draw_circle(c + Vector2(16, 8), 14, Color("#8DB65B"))
	# cabeça
	var f := aim.normalized() if aim.length() > 0.1 else Vector2.DOWN
	var head := c + Vector2(f.x * 30, -18 + f.y * 10)
	draw_circle(head, 24, body)
	draw_arc(head, 24, 0, TAU, 24, Color("#302A32"), 4)
	# galhada (madeira) com brilho mágico quando libertada
	var ant := Color("#985D38")
	for s in [-1, 1]:
		var b := head + Vector2(s * 10, -18)
		draw_line(b, b + Vector2(s * 26, -40), ant, 7)
		draw_line(b + Vector2(s * 14, -22), b + Vector2(s * 40, -30), ant, 5)
		draw_line(b + Vector2(s * 22, -34), b + Vector2(s * 20, -62), ant, 5)
		if liberated:
			draw_circle(b + Vector2(s * 20, -62), 6, Color("#70E4D8", 1.0 - corruption * 0.8))
	# corrupção magenta (manchas e espinhos), some na libertação
	if corruption > 0.01:
		var mc := Color("#E53C9D", corruption)
		draw_circle(c + Vector2(10, 30), 14, mc)
		draw_circle(c + Vector2(-22, 34), 10, mc)
		for i in range(5):
			var ang := -PI * 0.15 - i * PI * 0.17
			var base := c + Vector2(0, 22) + Vector2.from_angle(ang) * 44
			draw_colored_polygon(PackedVector2Array([base + Vector2.from_angle(ang + 1.5) * 6, base + Vector2.from_angle(ang) * 18, base + Vector2.from_angle(ang - 1.5) * 6]), Color("#79335F", corruption))
	if shifting > 0:
		draw_arc(c + Vector2(0, 22), 60 + (90 - shifting) * 0.5, 0, TAU, 32, Color("#E53C9D", float(shifting) / 90.0), 4)
	if est == E.RECOVER and stunned:
		for i in range(3):
			var ang2 := float(et) * 0.15 + i * TAU / 3.0
			draw_circle(head + Vector2(0, -50) + Vector2.from_angle(ang2) * 18, 5, Color("#EFC15A"))
	# barra de vida do chefe (sobre a cabeça) enquanto em combate
	if started and not liberated:
		var w := 160.0
		draw_rect(Rect2(Vector2(-w / 2, -body_h - 110), Vector2(w, 10)), Color("#302A32"))
		draw_rect(Rect2(Vector2(-w / 2, -body_h - 110), Vector2(w * float(hp) / float(max_hp), 10)), Color("#E53C9D"))
