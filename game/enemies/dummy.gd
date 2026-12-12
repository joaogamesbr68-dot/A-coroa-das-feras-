extends Enemy
## Alvo de treino (laboratório G2): não ataca, regenera vida, mede acertos.

var hits_taken: int = 0

func configure() -> void:
	max_hp = 999
	contact_dmg = 0
	hurt_r = 26.0
	body_h = 36.0
	color = Color("#C8A66E")

func think() -> void:
	if est == E.RECOVER and et > 10:
		set_state(E.IDLE)

func take_hit(dmg: int, from: Vector2, src: String) -> bool:
	var ok := super.take_hit(dmg, from, src)
	if ok:
		hits_taken += 1
		hp = max_hp
	return ok

func knock_resist() -> float:
	return float(params.get("knock_resist", 0.0))

func is_boss() -> bool:
	return bool(params.get("boss", false))
