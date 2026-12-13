class_name HeroSlashFX
extends Node2D
## Rastro do golpe (camada independente do corpo do herói). Desenhado por código no ângulo exato do
## golpe (8 direções), varrendo durante a janela ativa do ataque e sumindo no começo da recuperação.

var active := false
var ang0 := 0.0
var ang1 := 0.0
var prog := 0.0
var fade := 1.0
var radius := 60.0
var center := Vector2.ZERO

func update_from(p: Player, view: String, flip: bool) -> void:
	active = false
	if p.state != Player.S.ATTACK:
		queue_redraw()
		return
	var a := p.attack_spec()
	var su := int(a["startup"])
	var ac := int(a["active"])
	var f := p.st_t - 1
	var linger := 4
	if f < su or f >= su + ac + linger:
		queue_redraw()
		return
	active = true
	var fv := p.facing_vec()
	var face := atan2(fv.y, fv.x)
	## sentido da varredura igual ao da lâmina no sprite: horário; espelhado à esquerda; o revés inverte
	var cw := not (view == "side" and flip)
	if p.attack_idx == 1:
		cw = not cw
	var half := deg_to_rad(78.0)
	ang0 = face - half if cw else face + half
	ang1 = face + half if cw else face - half
	prog = clampf(float(f - su + 1) / float(ac), 0.0, 1.0)
	fade = 1.0 if f < su + ac else 1.0 - float(f - su - ac + 1) / float(linger + 1)
	radius = float(a.get("reach_px", 100)) * 0.62
	center = Vector2(0, -46) + fv * 10.0
	queue_redraw()

func _draw() -> void:
	if not active:
		return
	var e := 1.0 - pow(1.0 - prog, 2.0)
	var head := lerpf(ang0, ang1, e)
	## a cauda alcança a ponta enquanto some
	var tail := lerpf(ang0, head, clampf((1.0 - fade) * 1.2, 0.0, 0.95))
	var n := 18
	var outer := PackedVector2Array()
	var inner := PackedVector2Array()
	for i in n + 1:
		var t := float(i) / float(n)
		var ang := lerpf(tail, head, t)
		var w := (4.0 + 18.0 * pow(t, 1.6)) * (0.55 + 0.45 * fade)
		outer.append(center + Vector2(cos(ang), sin(ang)) * (radius + w * 0.5))
		inner.append(center + Vector2(cos(ang), sin(ang)) * (radius - w * 0.5))
	inner.reverse()
	var poly := outer + inner
	var a := clampf(fade, 0.0, 1.0)
	var edge := poly.duplicate()
	edge.append(poly[0])
	draw_colored_polygon(poly, Color(1.0, 0.98, 0.9, 0.88 * a))
	draw_polyline(edge, Color(0.14, 0.11, 0.13, 0.55 * a), 2.0, true)
	## brilho interno junto à ponta
	var core := PackedVector2Array()
	var core_in := PackedVector2Array()
	for i in n + 1:
		var t := float(i) / float(n)
		if t < 0.45:
			continue
		var ang := lerpf(tail, head, t)
		var w := (2.0 + 7.0 * pow(t, 1.6)) * a
		core.append(center + Vector2(cos(ang), sin(ang)) * (radius + w * 0.5))
		core_in.append(center + Vector2(cos(ang), sin(ang)) * (radius - w * 0.5))
	core_in.reverse()
	if core.size() >= 2:
		draw_colored_polygon(core + core_in, Color(1, 1, 1, a))
