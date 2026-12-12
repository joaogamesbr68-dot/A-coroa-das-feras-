class_name InputSource
extends RefCounted
## Fonte de entrada por tick (abstração player_id/dispositivo). Modos: live, replay, record.
## Entrada quantizada (0,01) para que gravação e reprodução sejam idênticas.
## Formato de replay: {"version":1, "level":..., "seed":..., "frames":[[tick, mx100, my100, bits], ...]}
## cada entrada vale do tick indicado até a próxima (run-length).

const B_ATTACK := 1
const B_DODGE := 2
const B_INTERACT := 4
const B_POWER := 8
const B_PAUSE := 16

enum Mode { LIVE, REPLAY, SCRIPTED }

var mode: Mode = Mode.LIVE
var player_id: int = 0
var device: int = -1
var recording: bool = false
var record_frames: Array = []
var replay_frames: Array = []
var replay_idx: int = 0
var last_tick: int = -1
## estado atual
var mx: float = 0.0
var my: float = 0.0
var bits: int = 0
var prev_bits: int = 0
## bordas de botão retidas enquanto a simulação de gameplay está congelada (hitstop):
## um aperto durante o congelamento não pode se perder.
var latched: int = 0
## modo SCRIPTED (autopiloto): o script escreve scripted_mx/my/bits antes do tick
var scripted_mx: float = 0.0
var scripted_my: float = 0.0
var scripted_bits: int = 0

static func quant(v: float) -> int:
	return clampi(roundi(v * 100.0), -100, 100)

func load_replay(data: Dictionary) -> void:
	mode = Mode.REPLAY
	replay_frames = data.get("frames", [])
	replay_idx = 0

func replay_finished(tick: int) -> bool:
	if mode != Mode.REPLAY:
		return false
	var end_tick: int = int(replay_frames[-1][0]) if replay_frames.size() > 0 else 0
	return tick > end_tick + 1

## Amostra a entrada do tick (chamar 1x por tick de simulação).
func sample(tick: int, paused_ui: bool = false) -> void:
	prev_bits = bits
	var qx: int = 0
	var qy: int = 0
	var b: int = 0
	match mode:
		Mode.LIVE:
			if not paused_ui:
				var v := Input.get_vector("move_left", "move_right", "move_up", "move_down", 0.2)
				qx = quant(v.x)
				qy = quant(v.y)
				if Input.is_action_pressed("attack"): b |= B_ATTACK
				if Input.is_action_pressed("dodge"): b |= B_DODGE
				if Input.is_action_pressed("interact"): b |= B_INTERACT
				if Input.is_action_pressed("power"): b |= B_POWER
			if Input.is_action_pressed("pause"): b |= B_PAUSE
		Mode.SCRIPTED:
			qx = quant(scripted_mx)
			qy = quant(scripted_my)
			b = scripted_bits
		Mode.REPLAY:
			while replay_idx + 1 < replay_frames.size() and int(replay_frames[replay_idx + 1][0]) <= tick:
				replay_idx += 1
			if replay_frames.size() > 0 and int(replay_frames[replay_idx][0]) <= tick:
				var fr: Array = replay_frames[replay_idx]
				qx = int(fr[1])
				qy = int(fr[2])
				b = int(fr[3])
	mx = qx / 100.0
	my = qy / 100.0
	bits = b
	if recording:
		var last: Array = record_frames[-1] if record_frames.size() > 0 else []
		if last.is_empty() or int(last[1]) != qx or int(last[2]) != qy or int(last[3]) != b:
			record_frames.append([tick, qx, qy, b])
	last_tick = tick

func held(mask: int) -> bool:
	return (bits & mask) != 0

func pressed(mask: int) -> bool:
	return ((bits & mask) != 0 and (prev_bits & mask) == 0) or (latched & mask) != 0

## chamar nos ticks em que o gameplay não roda (hitstop): guarda as bordas do tick
func latch_edges() -> void:
	latched |= bits & ~prev_bits

## chamar depois de um tick de gameplay: as bordas retidas já foram oferecidas
func consume_latch() -> void:
	latched = 0

func move_vec() -> Vector2:
	return Vector2(mx, my)

func to_replay(meta: Dictionary) -> Dictionary:
	var d := meta.duplicate()
	d["version"] = 1
	d["frames"] = record_frames
	return d
