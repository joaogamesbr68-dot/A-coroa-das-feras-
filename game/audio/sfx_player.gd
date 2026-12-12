extends Node
## Mixer de eventos: SFX com limite de vozes e prioridade; música em loop. Buses Music/SFX (Settings).
## Os WAV são sintetizados por tools/sfxforge.py e sincronizados em res://assets/audio/.

const MAX_VOICES := 10
var players: Array[AudioStreamPlayer] = []
var music_player: AudioStreamPlayer
var cache: Dictionary = {}
var current_music: String = ""
var last_play_tick: Dictionary = {}
var events_table: Dictionary = {}
var muted_for_tests: bool = false
var played: Array[String] = []

func _ready() -> void:
	for i in range(MAX_VOICES):
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		players.append(p)
	music_player = AudioStreamPlayer.new()
	music_player.bus = "Music"
	add_child(music_player)
	var t := "res://assets/audio/events.json"
	if FileAccess.file_exists(t):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(t))
		if typeof(d) == TYPE_DICTIONARY:
			events_table = d

func _stream(n: String) -> AudioStream:
	if cache.has(n):
		return cache[n]
	var p := "res://assets/audio/%s.wav" % n
	var s: AudioStream = load(p) if ResourceLoader.exists(p) else null
	cache[n] = s
	return s

func play(ev: String) -> void:
	played.append(ev)
	if played.size() > 512:
		played = played.slice(256)
	if muted_for_tests:
		return
	var spec: Dictionary = events_table.get(ev, {})
	var variants: Array = spec.get("variants", [ev])
	var name: String = variants[Engine.get_physics_frames() % variants.size()]
	var s := _stream(name)
	if s == null:
		return
	var now := Engine.get_physics_frames()
	if now - int(last_play_tick.get(ev, -100)) < int(spec.get("min_gap", 2)):
		return
	last_play_tick[ev] = now
	var prio := int(spec.get("priority", 1))
	var chosen: AudioStreamPlayer = null
	for p: AudioStreamPlayer in players:
		if not p.playing:
			chosen = p
			break
	if chosen == null:
		for p2: AudioStreamPlayer in players:
			if int(p2.get_meta("prio", 0)) <= prio:
				chosen = p2
				break
	if chosen == null:
		return
	chosen.stream = s
	chosen.volume_db = float(spec.get("volume_db", 0.0))
	chosen.pitch_scale = 1.0 + float(spec.get("pitch_jitter", 0.0)) * (float(now % 7) / 3.0 - 1.0)
	chosen.set_meta("prio", prio)
	chosen.play()

func music(track: String) -> void:
	if track == current_music:
		return
	current_music = track
	if muted_for_tests:
		return
	var s := _stream("music_" + track)
	if s == null:
		music_player.stop()
		return
	music_player.stream = s
	music_player.volume_db = -4.0
	music_player.play()

func stop_music() -> void:
	current_music = ""
	music_player.stop()
