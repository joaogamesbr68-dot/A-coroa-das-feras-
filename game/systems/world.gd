class_name World
extends Node2D
## Orquestrador da simulação determinística a 60 Hz (1 tick por _physics_process).

signal area_entered(level_id: String, title: String)
signal dialog_requested(speaker: String, lines: Array)
signal toast(text: String)
signal ending_reached()

const TRANSITION_FRAMES := 16

var input: InputSource = InputSource.new()
var tick_count: int = 0
var room: Room = null
var player: Player = null
var camera: Camera2D = null
var controller_params: Dictionary = {}
var hitstop: int = 0
## deslocamento total (px) do knockback do golpe em curso — lido por Enemy.take_hit
var hit_kb_px: float = 36.0
var shake_t: int = 0
var shake_amp: float = 0.0
var flash_t: int = 0
var transition: Dictionary = {}   ## {phase:"out"/"in", t, target}
var cutscene: Dictionary = {}     ## {name, t}
var dialog: Dictionary = {}       ## {lines, i, speaker}
var current_area: String = ""
var temple_room: String = ""      ## id da sala do templo ativa (ou "")
var arena_active: bool = false
var trace_enabled: bool = false
var trace_lines: PackedStringArray = PackedStringArray()
var events: Array = []            ## log de eventos (testes/replay)
var vfx_layer: Node2D = null
var interact_target: Entity = null
var ended: bool = false
var autopilot: Object = null
var headless_fast: bool = false

func _ready() -> void:
	controller_params = _read_json("res://data/controller_params.json")
	camera = Camera2D.new()
	camera.name = "Camera"
	camera.position_smoothing_enabled = false
	add_child(camera)
	camera.make_current()

static func _read_json(p: String) -> Dictionary:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(p))
	return d if typeof(d) == TYPE_DICTIONARY else {}

## ------------------------------------------------------------------ áreas
func start_at(level_id: String, entry: String) -> void:
	_load_area(level_id, entry)

func _clear_room() -> void:
	if room != null:
		if player != null and player.get_parent() == room.ysort:
			room.ysort.remove_child(player)
		room.queue_free()
		room = null
	if vfx_layer != null:
		vfx_layer.queue_free()
		vfx_layer = null

func _load_area(level_id: String, entry: String) -> void:
	_clear_room()
	temple_room = ""
	arena_active = false
	var data: Dictionary
	var opts: Dictionary = {}
	if level_id.begins_with("T0") and GameState.temple_layout.has("rooms") and GameState.temple_layout["rooms"].has(level_id):
		temple_room = level_id
		data = LevelLoader.read_level(level_id)
		var info: Dictionary = GameState.temple_layout["rooms"][level_id]
		var links: Dictionary = {}
		var entry_side := DungeonGen.entry_side(GameState.temple_layout, level_id)
		for side: String in info["doors"]:
			var tgt: String = info["doors"][side]
			var st := "open"
			if side != entry_side and tgt != "ENTRANCE":
				st = "locked"
			links[side] = {"to": tgt, "state": st}
		opts = {"flip": int(info.get("flip", 0)) == 1, "socket_links": links}
	else:
		data = LevelLoader.read_level(level_id)
	if data.is_empty():
		push_error("área inválida %s" % level_id)
		return
	room = LevelLoader.build(self, data, opts)
	add_child(room)
	move_child(room, 0)
	vfx_layer = Node2D.new()
	vfx_layer.name = "VFX"
	vfx_layer.z_index = 40
	room.add_child(vfx_layer)
	current_area = level_id
	# inimigos de salas do templo já limpas não reaparecem
	if temple_room != "" and room.is_clear():
		for e: Entity in room.entities.duplicate():
			if e.team == 1:
				room.remove_entity(e)
	if player == null:
		player = Player.new()
		player.configure(controller_params)
	player.world = self
	player.room = room
	room.ysort.add_child(player)
	player.place(_entry_position(entry))
	_apply_camera_limits()
	_snap_camera()
	room.set_flag("visited")
	GameState.set_flag("visited:" + level_id)
	_log("enter", {"area": level_id, "entry": entry})
	## MP01 (falha barata): retorno automático na entrada do templo e na clareira do mini-chefe,
	## para que uma queda ali não devolva o herói à vila. As pedras de descanso continuam valendo depois.
	if (temple_room != "" and entry == "socket:S" and GameState.temple_layout.get("order", []).size() > 0 \
			and level_id == str(GameState.temple_layout["order"][0])) or (level_id == "M01" and entry == "from_b01"):
		GameState.checkpoint = {"level": level_id, "entry": entry}
	area_entered.emit(level_id, str(data.get("title", level_id)))
	_on_area_ready()

func _entry_position(entry: String) -> Vector2:
	if entry.begins_with("socket:"):
		var side := entry.substr(7)
		if room.sockets.has(side):
			var c: Vector2i = room.sockets[side]
			var p := room.cell_center(c)
			match side:
				"N": return Vector2((c.x + 1.0) * Room.TILE, p.y + Room.TILE * 1.2)
				"S": return Vector2((c.x + 1.0) * Room.TILE, p.y - Room.TILE * 1.2)
				"W": return Vector2(p.x + Room.TILE * 1.3, p.y)
				"E": return Vector2(p.x - Room.TILE * 1.3, p.y)
	var e: Entity = room.by_id.get(entry, null)
	if e == null:
		e = room.by_id.get(str(room.data.get("spawn", "spawn")), null)
	if e == null:
		return Vector2(Room.TILE * 2, Room.TILE * 2)
	return Vector2(e.px, e.py)

func _apply_camera_limits() -> void:
	var sz := room.pixel_size()
	var vw := 1920.0
	var vh := 1080.0
	camera.limit_left = int(minf(0.0, (sz.x - vw) / 2.0)) if sz.x < vw else 0
	camera.limit_top = int(minf(0.0, (sz.y - vh) / 2.0)) if sz.y < vh else 0
	camera.limit_right = int(maxf(sz.x, camera.limit_left + vw))
	camera.limit_bottom = int(maxf(sz.y, camera.limit_top + vh))

func _snap_camera() -> void:
	camera.position = Vector2(player.px, player.py - 40)
	camera.reset_smoothing()

func _on_area_ready() -> void:
	if room.data.get("music", "") != "":
		Sfx.music(str(room.data["music"]))
	if current_area == "P01" and not GameState.has_flag("vs01_complete"):
		pass

func arena_locked() -> bool:
	return arena_active

## ------------------------------------------------------------------ tick
func _physics_process(_delta: float) -> void:
	if room == null or ended:
		return
	step()

func step() -> void:
	if defeated:
		defeat_t += 1
		return
	var ui_block := not dialog.is_empty()
	if autopilot != null:
		autopilot.call("drive", self)
	input.sample(tick_count, ui_block)
	tick_count += 1
	GameState.play_ticks += 1
	if not dialog.is_empty():
		_tick_dialog()
	elif not transition.is_empty():
		_tick_transition()
	elif not cutscene.is_empty():
		_tick_cutscene()
	elif hitstop > 0:
		hitstop -= 1
		input.latch_edges()
	else:
		player.tick()
		input.consume_latch()
		for e: Entity in room.entities.duplicate():
			if is_instance_valid(e) and e.alive:
				e.tick()
		_update_room_clear()
		_check_exits()
		_update_interact_target()
	for e2: Entity in room.entities:
		e2.sync_visual()
	player.sync_visual()
	_tick_vfx()
	_update_camera()
	if trace_enabled:
		trace_lines.append("%d,%s,%.4f,%.4f,%.4f,%.4f,%s,%d,%d,%d" % [tick_count, current_area, player.px, player.py,
			player.vx, player.vy, player.state_name(), player.facing8, player.hp, room.living_enemies().size()])

func _update_camera() -> void:
	var target := Vector2(player.px, player.py - 40)
	var cam := camera.position
	var dz := Vector2(120, 80)
	var d := target - cam
	if absf(d.x) > dz.x: cam.x += (d.x - signf(d.x) * dz.x) * 0.18
	if absf(d.y) > dz.y: cam.y += (d.y - signf(d.y) * dz.y) * 0.18
	camera.position = cam
	if shake_t > 0:
		shake_t -= 1
		var amp := shake_amp * (0.0 if Settings.reduce_shake else 1.0) * (float(shake_t) / 12.0)
		camera.offset = Vector2(sin(tick_count * 1.7) * amp, cos(tick_count * 2.3) * amp)
	else:
		camera.offset = Vector2.ZERO
	if flash_t > 0:
		flash_t -= 1

func _update_room_clear() -> void:
	## G1c (D2–D4): room_clear é uma flag TRAVADA para todos os tipos de clear, como no solver.
	## none: travada já no primeiro tick; flag: travada na primeira vez que a flag de clear vale
	## (mesmo que depois a placa sem trava solte); enemies/boss: como antes.
	if room.clear_type == "none" and not room.has_flag("room_clear"):
		room.set_flag("room_clear")
	elif room.clear_type == "flag" and not room.has_flag("room_clear"):
		if room.has_flag(room.clear_flag):
			room.set_flag("room_clear")
			_log("room_clear", {"area": current_area})
			Sfx.play("door_open")
			toast.emit("Passagem liberada")
	elif room.clear_type == "enemies" and not room.has_flag("room_clear"):
		if room.living_enemies().is_empty():
			room.set_flag("room_clear")
			_log("room_clear", {"area": current_area})
			Sfx.play("door_open")
			toast.emit("Passagem liberada")
	elif room.clear_type == "boss" and not room.has_flag("room_clear"):
		var boss_alive := false
		for e: Entity in room.entities:
			if e.team == 1 and e.alive and e.is_boss():
				boss_alive = true
		arena_active = boss_alive and _boss_engaged()
	if room.clear_type == "boss" and room.has_flag("room_clear"):
		arena_active = false

func _boss_engaged() -> bool:
	for e: Entity in room.entities:
		if e.is_boss() and e.alive and e.get("engaged") == true:
			return true
	return false

## ------------------------------------------------------------------ saídas
func _check_exits() -> void:
	if not player.alive or player.state == Player.S.DEAD:
		return
	var pc := room.cell_at(Vector2(player.px, player.py))
	# sockets do templo
	for side: String in room.sockets:
		if not room.socket_links.has(side):
			continue
		var link: Dictionary = room.socket_links[side]
		if link.get("state", "wall") == "wall":
			continue
		var border := (side == "N" and pc.y <= 0) or (side == "S" and pc.y >= room.h - 1) or \
			(side == "W" and pc.x <= 0) or (side == "E" and pc.x >= room.w - 1)
		if border and pc in LevelLoader.socket_cells(room, side, room.sockets[side]):
			var to := str(link.get("to", ""))
			if to == "ENTRANCE":
				_begin_transition(str(room.data.get("entrance_to", "M01")), str(room.data.get("entrance_entry", "temple_door")))
			else:
				_begin_transition(to, "socket:" + DungeonGen.OPP[side])
			return
	for e: Entity in room.entities:
		if e is WorldObject and (e.kind == "exit" or (e.kind == "portal" and room.is_clear())):
			var cells: Array = [[e.cell.x, e.cell.y]]
			cells.append_array(e.params.get("cells", []))
			for c: Array in cells:
				if pc == Vector2i(int(c[0]), int(c[1])):
					var req := str(e.params.get("requires", ""))
					if req != "" and not room.has_flag(req):
						if not GameState.session_flags.has("blocked:" + e.eid):
							GameState.session_flags["blocked:" + e.eid] = true
							show_text(str(e.params.get("locked_text", "O caminho está bloqueado.")))
						return
					_begin_transition(_exit_target(e), str(e.params.get("entry", "spawn")))
					return

## destino da saída: params.to da entidade; senão o "to" declarado em exits[] do nível (mesmo id)
func _exit_target(e: Entity) -> String:
	var to := str(e.params.get("to", ""))
	if to == "":
		for x: Dictionary in room.data.get("exits", []):
			if str(x.get("id", "")) == e.eid:
				to = str(x.get("to", ""))
	return to

func _begin_transition(to: String, entry: String) -> void:
	if to == "":
		return
	if to == "TEMPLE":
		to = str(GameState.temple_layout["order"][0])
		entry = "socket:S"
	transition = {"phase": "out", "t": 0, "to": to, "entry": entry}
	player.vx = 0.0
	player.vy = 0.0
	_log("transition", {"from": current_area, "to": to})

func _tick_transition() -> void:
	transition["t"] = int(transition["t"]) + 1
	if transition["phase"] == "out" and int(transition["t"]) >= TRANSITION_FRAMES:
		_load_area(str(transition["to"]), str(transition["entry"]))
		transition = {"phase": "in", "t": 0}
	elif transition["phase"] == "in" and int(transition["t"]) >= TRANSITION_FRAMES:
		transition = {}

func fade_alpha() -> float:
	if transition.is_empty():
		return 0.0
	var t := float(transition["t"]) / TRANSITION_FRAMES
	return t if transition["phase"] == "out" else 1.0 - t

## ------------------------------------------------------------------ interação
func _update_interact_target() -> void:
	interact_target = find_interactable(player)

func find_interactable(p: Player) -> Entity:
	var best: Entity = null
	var best_d := 1e9
	var f := p.facing_vec()
	for e: Entity in room.entities:
		if not e.can_interact():
			continue
		var rel := Vector2(e.px - p.px, e.py - p.py)
		var d := rel.length()
		if d > 92.0:
			continue
		var score := d - rel.normalized().dot(f) * 30.0 if d > 0.01 else 0.0
		if score < best_d:
			best_d = score
			best = e
	return best

func try_interact(p: Player) -> void:
	var t := find_interactable(p)
	if t != null:
		t.interact(p)
		_log("interact", {"id": t.eid, "type": t.kind})

## ------------------------------------------------------------------ combate
func player_attack_hits(p: Player, spec: Dictionary) -> void:
	var c := p.body_center()
	var f := p.facing_vec()
	var reach := float(spec["reach_px"])
	for e: Entity in room.entities:
		if e.team != 1 or not e.alive or p.hit_set.has(e.get_instance_id()):
			continue
		var rel := e.body_center() - c
		var d := rel.length() - e.hurt_r
		if d > reach:
			continue
		if rel.length() > 36.0 and rel.normalized().dot(f) < 0.34:
			continue
		p.hit_set[e.get_instance_id()] = true
		hit_kb_px = float(spec.get("knockback_px", 36))
		if e.take_hit(int(spec["damage"]), Vector2(p.px, p.py), "sword"):
			hitstop = 3
			Sfx.play("hit")
			spawn_vfx("hit", e.body_center(), {"dir": f})
			_log("hit", {"target": e.eid, "dmg": int(spec["damage"]), "hp": e.hp})
		else:
			Sfx.play("clank")
			spawn_vfx("clank", e.body_center(), {})

func cast_root_power(p: Player, at: Vector2) -> void:
	Sfx.play("root")
	spawn_vfx("root_burst", at, {})
	var rooted := 0
	var rooted_ids: Array = []
	for e: Entity in room.entities:
		if e.team == 1 and e.alive and not e.is_boss():
			if Vector2(e.px, e.py).distance_to(at) <= 120.0 + e.hurt_r:
				if e.has_method("root"):
					e.call("root", int(controller_params.get("root_power_frames", 90)))
					rooted += 1
					rooted_ids.append(e.eid)
		if e is WorldObject and e.kind == "root_gate" and not (e as WorldObject).active:
			if Vector2(e.px, e.py).distance_to(Vector2(p.px, p.py)) <= 150.0:
				(e as WorldObject).open_root_gate()
	_log("power", {"rooted": rooted, "ids": rooted_ids})

func hit_player(dmg: int, from: Vector2, src: String) -> bool:
	return player.take_hit(dmg, from, src)

## ------------------------------------------------------------------ callbacks de feedback
func on_player_swing(_p: Player, i: int) -> void:
	Sfx.play("swing%d" % (i + 1))

func on_player_dodge(p: Player) -> void:
	Sfx.play("dodge")
	spawn_vfx("dust", Vector2(p.px, p.py), {})

func on_player_hurt(p: Player, dmg: int, src: String) -> void:
	Sfx.play("hurt")
	shake(8.0, 12)
	hitstop = 4
	_log("player_hurt", {"dmg": dmg, "src": src, "hp": p.hp})

func on_player_dying(_p: Player) -> void:
	Sfx.play("down")
	_log("player_down", {"area": current_area})

## MP01: derrota explícita. Em jogo ao vivo mostra a tela "Você caiu" (HUD) e espera a escolha;
## em replay/autopiloto/teste mantém o renascimento imediato (determinismo dos replays existentes).
var defeated: bool = false
var defeat_t: int = 0

func on_player_dead() -> void:
	GameState.deaths += 1
	if input.mode == InputSource.Mode.LIVE and autopilot == null:
		defeated = true
		defeat_t = 0
		_log("defeat", {"area": current_area, "deaths": GameState.deaths})
		return
	respawn_at_checkpoint()

func respawn_at_checkpoint() -> void:
	defeated = false
	var cp: Dictionary = GameState.checkpoint
	player.heal_full()
	player.alive = true
	player._set_state(Player.S.NORMAL)
	player.invuln = 60
	_log("respawn", cp)
	transition = {"phase": "out", "t": TRANSITION_FRAMES - 1, "to": str(cp.get("level", "V01")), "entry": str(cp.get("entry", "spawn"))}

func on_gate_opened(g: WorldObject) -> void:
	Sfx.play("door_open")
	_log("gate_open", {"id": g.eid, "type": g.kind})

func on_plate(pl: WorldObject) -> void:
	Sfx.play("plate")
	_log("plate", {"id": pl.eid})

func on_block_moved(_b: WorldObject) -> void:
	Sfx.play("block")

func on_lever(l: WorldObject) -> void:
	Sfx.play("lever")
	_log("lever", {"id": l.eid})

func on_reset(_r: WorldObject) -> void:
	Sfx.play("reset")

func on_key(k: WorldObject) -> void:
	Sfx.play("chest")
	toast.emit("Chave")
	_log("key", {"id": k.eid})

func on_seal(s: WorldObject) -> void:
	Sfx.play("seal")
	_log("seal", {"id": s.eid})

func on_chest(c: WorldObject, item: String) -> void:
	Sfx.play("chest")
	spawn_vfx("sparkle", Vector2(c.px, c.py - 40), {})
	match item:
		"heart_container":
			GameState.hp_max += 1
			player.heal_full()
			toast.emit("Coração de Musgo! Vida máxima +1")
		"seeds":
			toast.emit("Sementes douradas")
		_:
			toast.emit(item)
	GameState.set_flag("item:" + item)
	_log("chest", {"id": c.eid, "item": item})
	GameState.save_game()

func on_checkpoint(c: WorldObject) -> void:
	GameState.checkpoint = {"level": current_area, "entry": c.eid}
	player.heal_full()
	Sfx.play("checkpoint")
	spawn_vfx("sparkle", Vector2(c.px, c.py - 50), {})
	GameState.save_game()
	toast.emit("Descanso: vida restaurada e progresso salvo")
	_log("checkpoint", {"area": current_area, "id": c.eid})

func show_dialog(npc: WorldObject) -> void:
	var lines: Array = npc.params.get("lines", [])
	var alt: Dictionary = npc.params.get("lines_after", {})
	if not alt.is_empty() and GameState.has_flag(str(alt.get("flag", ""))):
		lines = alt.get("lines", lines)
	if lines.is_empty():
		return
	dialog = {"speaker": str(npc.params.get("name", "")), "lines": lines, "i": 0, "t": 0}
	GameState.set_flag("talked:" + npc.eid)
	Sfx.play("talk")
	dialog_requested.emit(dialog["speaker"], lines)

func show_text(text: String) -> void:
	dialog = {"speaker": "", "lines": [text], "i": 0, "t": 0}
	dialog_requested.emit("", [text])

func _tick_dialog() -> void:
	dialog["t"] = int(dialog["t"]) + 1
	if int(dialog["t"]) > 8 and (input.pressed(InputSource.B_INTERACT) or input.pressed(InputSource.B_ATTACK)):
		dialog["i"] = int(dialog["i"]) + 1
		dialog["t"] = 0
		Sfx.play("ui_tick")
		if int(dialog["i"]) >= (dialog["lines"] as Array).size():
			dialog = {}

## ------------------------------------------------------------------ cutscenes
func start_cutscene(cname: String, data: Dictionary = {}) -> void:
	cutscene = {"name": cname, "t": 0, "data": data}
	player.freeze(true)
	_log("cutscene", {"name": cname})

func _tick_cutscene() -> void:
	cutscene["t"] = int(cutscene["t"]) + 1
	for e: Entity in room.entities:
		if e.has_method("cutscene_tick"):
			e.call("cutscene_tick", cutscene)
	if int(cutscene["t"]) >= int(cutscene.get("data", {}).get("length", 240)):
		var cname: String = cutscene["name"]
		cutscene = {}
		player.freeze(false)
		_on_cutscene_end(cname)

func _on_cutscene_end(cname: String) -> void:
	match cname:
		"liberation":
			GameState.set_flag("insignia")
			GameState.set_flag("guardian_freed")
			GameState.checkpoint = {"level": current_area, "entry": str(room.data.get("spawn", "spawn"))}
			GameState.save_game()
			toast.emit("Insígnia da Passagem obtida! [%s] enraíza inimigos e abre portões de raízes" % Settings.key_name("power"))
		"miniboss_down":
			GameState.set_flag("miniboss_clear")
			GameState.save_game()
		"ending":
			GameState.set_flag("vs01_complete")
			GameState.save_game()
			ended = true
			ending_reached.emit()

## ------------------------------------------------------------------ vfx / feedback
func shake(amp: float, frames: int) -> void:
	shake_amp = amp
	shake_t = frames

func screen_flash(frames: int) -> void:
	if not Settings.reduce_flash:
		flash_t = frames

func spawn_vfx(vname: String, at: Vector2, opts: Dictionary) -> void:
	if vfx_layer == null:
		return
	var v := Vfx.new()
	v.setup(vname, at, opts)
	vfx_layer.add_child(v)

func _tick_vfx() -> void:
	if vfx_layer == null:
		return
	for c: Node in vfx_layer.get_children():
		var v := c as Vfx
		if v != null:
			v.step()

func _log(ev: String, d: Dictionary) -> void:
	var e := d.duplicate()
	e["ev"] = ev
	e["tick"] = tick_count
	events.append(e)

func has_event(ev: String) -> bool:
	for e: Dictionary in events:
		if e.get("ev", "") == ev:
			return true
	return false

func write_trace(path: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		push_error("trace: não abriu %s" % path)
		return
	f.store_line("tick,area,x,y,vx,vy,state,facing8,hp,enemies")
	for l: String in trace_lines:
		f.store_line(l)
	f.close()
