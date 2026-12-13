extends Node
## Entrada do jogo. Argumentos (após `--`):
##   --level ID [--entry E]        inicia direto numa área (laboratório/greybox)
##   --new-game [--seed N]         nova campanha (V01)
##   --continue                    carrega save
##   --replay FILE                 reproduz entradas gravadas; exit 0 se "expect" cumprido
##   --trace CSV                   grava trace por tick
##   --record FILE                 grava entradas ao sair
##   --capture PNG [--capture-frames N]   captura de tela após N ticks e sai
##   --quit-after N                sai após N ticks (exit 0)
##   --capture-seq DIR [--capture-from A --capture-to B --capture-step S]
##                                 salva quadros (tick em [A,B], a cada S) em DIR/t%05d.png;
##                                 use o argumento de engine --fixed-fps 60 para 1 tick por quadro
##   --test                        roda testes de engine (res://tests/test_runner.gd)
##   --autopilot [--route R.json]  executa rota do level_lab no engine (gera replay com --record)
##   --playbot PLANO.json          MP01: joga a partida inteira (tests/mp01/plan_playthrough.py) e sai com PASS/FAIL
##   --capture-ending PNG / --capture-defeat PNG   captura a tela final / "Você caiu" ~4 s depois de aparecer
##   --save-path P                 slot de save alternativo (testes)

var args: Dictionary = {}
var world: World = null
var ui: CanvasLayer = null
var hud: Hud = null
var capture_at: int = -1
var seq_dir: String = ""
var seq_from: int = 0
var seq_to: int = 0
var seq_step: int = 1
var seq_last: int = -1
var quit_after: int = -1
var replay_expect: Dictionary = {}
var replay_mode: bool = false
var finished: bool = false

func _ready() -> void:
	args = parse_args(OS.get_cmdline_user_args())
	if args.has("save-path"):
		GameState.save_path = str(args["save-path"])
	if args.has("test"):
		var runner: Node = load("res://tests/test_runner.gd").new()
		add_child(runner)
		return
	ui = CanvasLayer.new()
	ui.layer = 10
	add_child(ui)
	if args.has("replay"):
		_start_replay(str(args["replay"]))
	elif args.has("level"):
		_start_world(str(args["level"]), str(args.get("entry", "spawn")), int(args.get("seed", 1)))
	elif args.has("new-game"):
		GameState.reset_new_game(int(args.get("seed", _new_seed())))
		_start_world("V01", "spawn", -1)
	elif args.has("continue"):
		if GameState.load_game() == "":
			_start_world(str(GameState.checkpoint["level"]), str(GameState.checkpoint["entry"]), -1)
		else:
			_show_title()
	else:
		_show_title()
	if args.has("capture"):
		capture_at = int(args.get("capture-frames", 30))
	if args.has("quit-after"):
		quit_after = int(args["quit-after"])
	if args.has("capture-seq"):
		seq_dir = str(args["capture-seq"])
		DirAccess.make_dir_recursive_absolute(seq_dir)
		seq_from = int(args.get("capture-from", 0))
		seq_to = int(args.get("capture-to", 600))
		seq_step = maxi(1, int(args.get("capture-step", 1)))

func _process(_d: float) -> void:
	if seq_dir == "" or world == null:
		return
	var t := world.tick_count
	if t < seq_from or t > seq_to or t == seq_last or (t - seq_from) % seq_step != 0:
		return
	seq_last = t
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png("%s/t%05d.png" % [seq_dir, t])

static func parse_args(a: PackedStringArray) -> Dictionary:
	var out: Dictionary = {}
	var i := 0
	while i < a.size():
		var k := a[i]
		if k.begins_with("--"):
			k = k.substr(2)
			if i + 1 < a.size() and not a[i + 1].begins_with("--"):
				out[k] = a[i + 1]
				i += 2
				continue
			out[k] = true
		i += 1
	return out

func _new_seed() -> int:
	return int(Time.get_unix_time_from_system()) % 1000000

func _show_title() -> void:
	var t: Control = load("res://ui/title.gd").new()
	t.name = "Title"
	ui.add_child(t)
	t.connect("start_game", _on_title_start)

func _on_title_start(mode: String) -> void:
	var t := ui.get_node_or_null("Title")
	if t:
		t.queue_free()
	if mode == "new":
		GameState.reset_new_game(_new_seed())
		_start_world("V01", "spawn", -1)
	else:
		if GameState.load_game() == "":
			_start_world(str(GameState.checkpoint["level"]), str(GameState.checkpoint["entry"]), -1)
		else:
			GameState.reset_new_game(_new_seed())
			_start_world("V01", "spawn", -1)

func _start_world(level: String, entry: String, seed: int) -> void:
	if seed >= 0 and GameState.temple_seed < 0:
		GameState.reset_new_game(seed)
	world = World.new()
	world.name = "World"
	add_child(world)
	move_child(world, 0)
	if args.has("trace"):
		world.trace_enabled = true
	if args.has("record"):
		world.input.recording = true
	if args.has("playbot"):
		var pb: Object = load("res://tests/playbot.gd").new()
		if not pb.call("load_plan", str(args["playbot"])):
			push_error("plano inválido: %s" % args["playbot"])
			get_tree().quit(2)
			return
		Sfx.muted_for_tests = not args.has("sound")
		Settings.assist_mode = false
		world.autopilot = pb
		world.input.mode = InputSource.Mode.SCRIPTED
	elif args.has("autopilot"):
		var ap: Object = load("res://tests/autopilot.gd").new()
		if args.has("route") and not ap.call("load_route", str(args["route"])):
			push_error("rota inválida: %s" % args["route"])
			get_tree().quit(2)
			return
		for it: Variant in ap.get("assume_items"):
			GameState.set_flag(str(it))
		Sfx.muted_for_tests = true
		Settings.assist_mode = false
		world.autopilot = ap
		world.input.mode = InputSource.Mode.SCRIPTED
		world.input.recording = true
	hud = Hud.new()
	hud.world = world
	ui.add_child(hud)
	world.ending_reached.connect(_on_ending)
	world.start_at(level, entry)

func _start_replay(path: String) -> void:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if typeof(d) != TYPE_DICTIONARY:
		push_error("replay inválido: %s" % path)
		get_tree().quit(2)
		return
	replay_mode = true
	var st: Dictionary = d.get("start", {})
	GameState.reset_new_game(int(st.get("seed", 1)))
	for f: Variant in st.get("flags", []):
		GameState.set_flag(str(f))
	GameState.hp_max = int(st.get("hp_max", 5))
	if st.has("checkpoint"):
		GameState.checkpoint = st["checkpoint"]
	Sfx.muted_for_tests = true
	## replays não dependem das preferências locais (determinismo): só o que o arquivo declara
	Settings.assist_mode = bool(st.get("assist", false))
	_start_world(str(st.get("level", "V01")), str(st.get("entry", "spawn")), -1)
	world.input.load_replay(d)
	replay_expect = d.get("expect", {})

var title_frames: int = 0

func _physics_process(_d: float) -> void:
	if world == null and capture_at >= 0 and not finished:
		## captura da tela de título (sem mundo carregado)
		title_frames += 1
		if title_frames >= capture_at:
			finished = true
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(str(args["capture"]))
			print("CAPTURE ", args["capture"])
			get_tree().quit(0)
		return
	if world == null or finished:
		return
	## capturas de estados em que a simulação para (tela final / tela de derrota)
	var hold_cap := ""
	if args.has("capture-ending") and world.ended:
		hold_cap = str(args["capture-ending"])
	elif args.has("capture-defeat") and world.defeated:
		hold_cap = str(args["capture-defeat"])
	if hold_cap != "":
		title_frames += 1
		if title_frames >= 240:
			finished = true
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(hold_cap)
			print("CAPTURE ", hold_cap)
			get_tree().quit(0)
		return
	if replay_mode and (world.input.replay_finished(world.tick_count) or world.ended):
		_finish_replay()
	if world.autopilot != null and world.ended and not bool(world.autopilot.get("done")):
		world.autopilot.call("drive", world)  ## o mundo para no final: o piloto ainda precisa registrar o resultado
	if world.autopilot != null and bool(world.autopilot.get("done")):
		print("%s %s ticks=%d area=%s %s" % ["PLAYBOT" if args.has("playbot") else "AUTOPILOT", "PASS" if world.autopilot.get("ok") else "FAIL", world.tick_count,
			world.current_area, world.autopilot.get("result")])
		_quit(0 if world.autopilot.get("ok") else 1)
		return
		return
	if capture_at >= 0 and world.tick_count >= capture_at:
		capture_at = -1
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(str(args["capture"]))
		print("CAPTURE ", args["capture"], " ", img.get_size())
		_quit(0)
		return
	if quit_after >= 0 and world.tick_count >= quit_after:
		_quit(0)

func _finish_replay() -> void:
	finished = true
	var ok := true
	var why: Array = []
	if replay_expect.has("area") and world.current_area != str(replay_expect["area"]):
		ok = false
		why.append("area=%s esperado %s" % [world.current_area, replay_expect["area"]])
	for f: Variant in replay_expect.get("flags", []):
		if not GameState.has_flag(str(f)):
			ok = false
			why.append("flag ausente %s" % f)
	for ev: Variant in replay_expect.get("events", []):
		if not world.has_event(str(ev)):
			ok = false
			why.append("evento ausente %s" % ev)
	if replay_expect.get("player_alive", false) and world.player.hp <= 0:
		ok = false
		why.append("jogador morto")
	if replay_expect.has("max_deaths") and GameState.deaths > int(replay_expect["max_deaths"]):
		ok = false
		why.append("mortes=%d" % GameState.deaths)
	print("REPLAY %s ticks=%d area=%s hp=%d deaths=%d %s" % ["PASS" if ok else "FAIL", world.tick_count, world.current_area, world.player.hp, GameState.deaths, ", ".join(why)])
	_quit(0 if ok else 1)

func _on_ending() -> void:
	if replay_mode:
		return
	hud.show_ending()

func _quit(code: int) -> void:
	finished = true
	if world != null:
		if args.has("trace"):
			world.write_trace(str(args["trace"]))
		if args.has("record"):
			var f := FileAccess.open(str(args["record"]), FileAccess.WRITE)
			if f:
				f.store_string(JSON.stringify(world.input.to_replay({"start": {"level": str(args.get("level", "V01")), "entry": str(args.get("entry", "spawn")), "seed": GameState.temple_seed}}), " "))
				f.close()
		if args.has("events"):
			var f2 := FileAccess.open(str(args["events"]), FileAccess.WRITE)
			if f2:
				f2.store_string(JSON.stringify(world.events, " "))
				f2.close()
	get_tree().quit(code)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.physical_keycode == KEY_F11:
		Settings.fullscreen = not Settings.fullscreen
		Settings.apply_window()
