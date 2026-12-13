extends Node
## Testes de engine (headless): `godot --headless --path game -- --test [--only NOME]`.
## Exit 0 se todos passam. Saída: linhas "PASS/FAIL nome: detalhe" + resumo.

var results: Array = []
var repo_root: String = ""
var only: String = ""

func _ready() -> void:
	repo_root = ProjectSettings.globalize_path("res://").path_join("..").simplify_path()
	var a: Dictionary = get_parent().args if get_parent() and "args" in get_parent() else {}
	only = str(a.get("only", ""))
	Sfx.muted_for_tests = true
	GameState.save_path = "user://test_save.json"
	await _run_all()
	var failed := 0
	for r: Array in results:
		print("%s %s: %s" % ["PASS" if r[1] else "FAIL", r[0], r[2]])
		if not r[1]:
			failed += 1
	if results.is_empty():
		print("TESTS NOT_RUN: 0 testes selecionados (--only '%s')" % only)
		get_tree().quit(1)
		return
	print("TESTS %s: %d/%d" % ["PASS" if failed == 0 else "FAIL", results.size() - failed, results.size()])
	get_tree().quit(0 if failed == 0 else 1)

func check(name: String, ok: bool, detail: String = "") -> void:
	results.append([name, ok, detail])

func _run_all() -> void:
	var tests: Array[String] = []
	for m: Dictionary in get_method_list():
		var n: String = m["name"]
		if n.begins_with("test_") and (only == "" or n.contains(only)):
			tests.append(n)
	tests.sort()
	for n: String in tests:
		var r: Variant = call(n)
		if r is Object and r.has_method("is_valid"):
			await r

func read_repo_json(rel_path: String) -> Variant:
	var p := repo_root.path_join(rel_path)
	if not FileAccess.file_exists(p):
		return null
	return JSON.parse_string(FileAccess.get_file_as_string(p))

## ------------------------------------------------------------------ G1
func test_prng_parity() -> void:
	var ref: Variant = read_repo_json("tests/routes/prng_reference.json")
	if ref == null:
		check("prng_parity", false, "referência ausente")
		return
	var r := XorShift32.new(0)
	var v := [r.next_u32(), r.next_u32(), r.next_u32()]
	var r2 := XorShift32.new(12345)
	var v2 := []
	for i in range(10):
		v2.append(r2.randi_n(100))
	var ok := str(v) == str(_norm(ref["seed0_first3"])) and str(v2) == str(_norm(ref["seed12345_randi100_x10"]))
	check("prng_parity", ok, "%s vs %s" % [v, ref["seed0_first3"]])

func test_dungeon_parity_200() -> void:
	var ref: Variant = read_repo_json("reports/level_validation/dungeon_python_layouts.json")
	if ref == null:
		check("dungeon_parity_200", false, "rode tools/dungeon_parity.py dump antes")
		return
	var bp := GameState.load_blueprint()
	var bad := 0
	var first := ""
	for item: Dictionary in ref["layouts"]:
		var s := int(item["seed"])
		var g := DungeonGen.generate(s, bp)
		g.erase("hash")
		var py: Dictionary = item.duplicate(true)
		py.erase("hash")
		if JSON.stringify(_norm(g), "", true) != JSON.stringify(_norm(py), "", true):
			bad += 1
			if first == "":
				first = "seed %d: gd=%s py=%s" % [s, JSON.stringify(_norm(g), "", true), JSON.stringify(_norm(py), "", true)]
	check("dungeon_parity_200", bad == 0, "%d divergentes de %d %s" % [bad, (ref["layouts"] as Array).size(), first])

func _norm(v: Variant) -> Variant:
	## normaliza números (JSON lê int como float)
	if typeof(v) == TYPE_DICTIONARY:
		var o := {}
		for k: Variant in v:
			o[str(k)] = _norm(v[k])
		return o
	if typeof(v) == TYPE_ARRAY:
		var a := []
		for x: Variant in v:
			a.append(_norm(x))
		return a
	if typeof(v) == TYPE_FLOAT and float(v) == floorf(float(v)):
		return int(v)
	return v

func test_loader_fix01() -> void:
	var w := World.new()
	add_child(w)
	GameState.reset_new_game(1)
	w.start_at("FIX01", "spawn")
	var r := w.room
	var ok := r != null and r.w == 7 and r.h == 5 and r.static_kind(0, 0) == Room.C_SOLID and r.static_kind(1, 2) == Room.C_FLOOR
	ok = ok and r.by_id.has("lever") and r.by_id.has("door") and r.by_id.has("exit")
	ok = ok and is_equal_approx(w.player.px, 96.0) and is_equal_approx(w.player.py, 160.0)
	var door: WorldObject = r.by_id["door"]
	ok = ok and r.blocked(4, 2) and not door.active
	check("loader_fix01", ok, "w=%d h=%d player=(%.1f,%.1f)" % [r.w, r.h, w.player.px, w.player.py])
	w.queue_free()

func test_collision_no_tunnel() -> void:
	var w := World.new()
	add_child(w)
	GameState.reset_new_game(1)
	w.start_at("FIX01", "spawn")
	var r := w.room
	## anda para a esquerda contra a parede x=0 (borda em 64 px)
	var res: Array = r.move_box(96.0, 160.0, 18.0, 14.0, -200.0, 0.0)
	var ok1: bool = is_equal_approx(float(res[0]), 64.0 + 18.0) and bool(res[2])
	## para baixo contra a parede inferior y=4 (borda 256)
	var res2: Array = r.move_box(96.0, 160.0, 18.0, 14.0, 0.0, 500.0)
	var ok2: bool = is_equal_approx(float(res2[1]), 256.0 - 14.0) and bool(res2[3])
	check("collision_no_tunnel", ok1 and ok2, "x=%.2f y=%.2f" % [res[0], res2[1]])
	w.queue_free()

func test_lever_opens_door() -> void:
	var w := World.new()
	add_child(w)
	GameState.reset_new_game(1)
	w.start_at("FIX01", "spawn")
	var lever: WorldObject = w.room.by_id["lever"]
	lever.interact(w.player)
	var door: WorldObject = w.room.by_id["door"]
	door.tick()
	check("lever_opens_door", door.active and not w.room.blocked(4, 2), "door.active=%s" % door.active)
	w.queue_free()

## ------------------------------------------------------------------ G1c (achados D1–D4, D7 da QA-G1b)
func _g1c_world(level: String) -> World:
	var w := World.new()
	add_child(w)
	GameState.reset_new_game(1)
	w.start_at(level, "spawn")
	return w

func _put_player(w: World, c: Vector2i) -> void:
	w.player.px = c.x * Room.TILE + Room.TILE * 0.5
	w.player.py = c.y * Room.TILE + Room.TILE * 0.5

func test_g1c_key_door_two_cells() -> void:
	var w := _g1c_world("POS_QC_KEY_DOOR2")
	var door: WorldObject = w.room.by_id["door"]
	var key: WorldObject = w.room.by_id["key"]
	door.tick()
	var closed_both := w.room.blocked(5, 2) and w.room.blocked(5, 3) and not door.active
	door.interact(w.player)  ## sem chave: continua trancada
	door.tick()
	var still_closed := not door.active and w.room.blocked(5, 3)
	_put_player(w, Vector2i(key.cell.x, key.cell.y))
	key.tick()
	var picked := key.active and door.room_keys_available() == 1
	door.interact(w.player)
	door.tick()
	var opened := door.active and not w.room.blocked(5, 2) and not w.room.blocked(5, 3) and door.room_keys_available() == 0
	check("g1c_key_door_two_cells", closed_both and still_closed and picked and opened,
		"fechada=%s sem_chave=%s pegou=%s abriu=%s" % [closed_both, still_closed, picked, opened])
	w.queue_free()

func test_g1c_room_clear_latches_flag() -> void:
	var w := _g1c_world("POS_QC_PORTAL_FLAG_NOLATCH")
	var before := not w.room.is_clear()
	w.room.set_flag("p")
	w._update_room_clear()
	w.room.clear_flag_local("p")  ## placa sem trava soltou
	var latched := w.room.has_flag("room_clear") and w.room.is_clear()
	check("g1c_room_clear_latches_flag", before and latched, "antes_limpa=%s travou=%s" % [not before, latched])
	w.queue_free()

func test_g1c_room_clear_none() -> void:
	var w := _g1c_world("POS_QC_BRIDGE_ROOMCLEAR_NONE")
	w._update_room_clear()
	var ok := w.room.has_flag("room_clear") and w.room.bridge_active(Vector2i(5, 2))
	check("g1c_room_clear_none", ok, "room_clear=%s ponte=%s" % [w.room.has_flag("room_clear"), w.room.bridge_active(Vector2i(5, 2))])
	w.queue_free()

func test_g1c_door_waits_for_player() -> void:
	var w := _g1c_world("POS_QC_PLATE_ADJ_DOOR")
	var door: WorldObject = w.room.by_id["door"]
	w.room.set_flag("p")
	door.tick()
	var open1 := door.active
	_put_player(w, Vector2i(5, 2))  ## herói dentro da porta
	w.room.clear_flag_local("p")
	door.tick()
	var waits := door.active and not w.room.blocked(5, 2)
	_put_player(w, Vector2i(6, 2))  ## saiu
	door.tick()
	var closes := not door.active and w.room.blocked(5, 2)
	check("g1c_door_waits_for_player", open1 and waits and closes, "abriu=%s esperou=%s fechou=%s" % [open1, waits, closes])
	w.queue_free()

func test_save_roundtrip_and_backup() -> void:
	GameState.save_path = "user://test_save.json"
	GameState.delete_save()
	GameState.reset_new_game(777)
	GameState.set_flag("insignia")
	GameState.set_flag("T03:room_clear")
	GameState.hp_max = 6
	var ok1 := GameState.save_game()
	var lay_hash: String = str(GameState.temple_layout["hash"])
	GameState.reset_new_game(1)
	var err := GameState.load_game()
	var ok2 := err == "" and GameState.has_flag("insignia") and GameState.hp_max == 6 and GameState.temple_seed == 777 \
		and str(GameState.temple_layout["hash"]) == lay_hash
	## segundo save cria .bak; corromper principal -> carrega backup
	GameState.save_game()
	var f := FileAccess.open(GameState.save_path, FileAccess.WRITE)
	f.store_string("{corrompido")
	f.close()
	GameState.reset_new_game(1)
	var err2 := GameState.load_game()
	var ok3 := err2 == "" and GameState.has_flag("insignia") and GameState.temple_seed == 777
	check("save_roundtrip_and_backup", ok1 and ok2 and ok3, "err=%s err2=%s" % [err, err2])
	GameState.delete_save()

## ------------------------------------------------------------------ MP01 (derrota, retorno, gatilho de final)
func test_mp01_defeat_screen_and_respawn() -> void:
	var w := World.new()
	add_child(w)
	GameState.reset_new_game(1)
	w.start_at("B01", "from_v01")
	GameState.checkpoint = {"level": "B01", "entry": "from_v01"}
	w.input.mode = InputSource.Mode.LIVE
	var d0 := GameState.deaths
	w.player.hp = 0
	w.on_player_dead()
	var t0 := w.tick_count
	w.step()
	var frozen := w.defeated and w.tick_count == t0  ## tela "Você caiu": simulação parada aguardando escolha
	w.respawn_at_checkpoint()
	var ok := frozen and not w.defeated and GameState.deaths == d0 + 1 and w.player.hp == w.player.max_hp
	check("mp01_defeat_screen_and_respawn", ok, "parado=%s derrotado=%s quedas=%d hp=%d/%d" % [frozen, w.defeated, GameState.deaths - d0, w.player.hp, w.player.max_hp])
	w.queue_free()

func test_mp01_ending_trigger_and_temple_gate() -> void:
	var w := World.new()
	add_child(w)
	GameState.reset_new_game(1)
	w.start_at("M01", "from_b01")
	var exit_locked := not w.room.has_flag("@miniboss_clear")
	var auto_cp := str(GameState.checkpoint.get("level", "")) == "M01"
	GameState.set_flag("miniboss_clear")
	var exit_open := w.room.has_flag("@miniboss_clear")
	w.queue_free()
	var w2 := World.new()
	add_child(w2)
	w2.start_at("P01", "from_b01")
	_put_player(w2, Vector2i(14, 4))
	var trig: WorldObject = w2.room.by_id["ending_trigger"]
	trig.tick()
	var started := str(w2.cutscene.get("name", "")) == "ending"
	for i in range(200):
		w2.step()
	var ok := exit_locked and exit_open and auto_cp and started and w2.ended and GameState.has_flag("vs01_complete")
	check("mp01_ending_trigger_and_temple_gate", ok, "trava=%s abre=%s retorno_auto=%s cena=%s fim=%s" % [exit_locked, exit_open, auto_cp, started, w2.ended])
	w2.queue_free()
