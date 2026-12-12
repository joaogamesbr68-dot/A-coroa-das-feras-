#!/usr/bin/env python3
"""QA-G2 (qa-regressao) — aplica UMA mutação numa cópia descartável do commit 2729776.

Uso: mut_apply.py <ID> <dir_da_copia>
Cada substituição exige que o trecho original ocorra exatamente o número de vezes esperado
(senão aborta com exit 3: mutação inválida, não conta como "sobrevivente").
Nunca aplicar no repositório principal: o script recusa caminhos fora de reports/qa/independent/G2/tmp/clean*.
"""
import json
import sys
from pathlib import Path

PLAYER = "game/player/player.gd"
WORLD = "game/systems/world.gd"
INPUT = "game/systems/input_source.gd"
MODEL = "tools/movement_lab.py"
PARAMS = "data/controller_params.json"

# id -> (descrição, expectativa declarada, [(arquivo, original, novo, ocorrências)] ou função de parâmetros)
MUT = {
    "P1_speed300": ("params: speed 320 -> 300 (perfil afirma 320 px/s)", "deveria falhar: perfil/decisão fixam 320",
                    lambda p: p.__setitem__("speed", 300)),
    "P2_iframes6": ("params: dodge_iframes 12 -> 6", "deveria falhar: spikes_dodge_iframes",
                    lambda p: p.__setitem__("dodge_iframes", 6)),
    "P3_kb36": ("params: slash1.knockback_px 20 -> 36 (reverte decisão G2)", "deveria falhar: combo_edge",
                lambda p: p["attacks"][0].__setitem__("knockback_px", 36)),
    "P4_collider70": ("params: collider [36,28] -> [70,28] (caixa mais larga que 1 tile)", "deveria falhar: corredor de 1 tile",
                      lambda p: p.__setitem__("collider", [70, 28])),
    "P5_rootcd420": ("params: root_cooldown_frames 360 -> 420", "deveria falhar: power_cooldown",
                     lambda p: p.__setitem__("root_cooldown_frames", 420)),
    "E1_engine_nudge3": ("engine: quina assistida 4 -> 3 px/tick (só player.gd)", "deveria falhar: paridade corner_slide/corridor",
                         [(PLAYER, "var step := minf(4.0, float(k))", "var step := minf(3.0, float(k))", 1)]),
    "E2_engine_nolatch": ("engine: latch de entrada no hitstop desligado (input_source.gd)", "deveria falhar: combo_hits (decisão G2)",
                          [(INPUT, "\tlatched |= bits & ~prev_bits", "\tpass", 1)]),
    "E3_hitstop2": ("engine: hitstop do golpe 3 -> 2 quadros (world.gd)", "deveria falhar: single_hit mede hitstop_frames",
                    [(WORLD, "\t\t\thitstop = 3", "\t\t\thitstop = 2", 1)]),
    "E3b_hitstop0": ("engine: hitstop do golpe 3 -> 0 (world.gd)", "deveria falhar: single_hit",
                     [(WORLD, "\t\t\thitstop = 3", "\t\t\thitstop = 0", 1)]),
    "E4_dead150": ("engine: espera em DEAD 90 -> 150 quadros (+1 s até o controle)", "deveria falhar: death_respawn (perfil 1,58 s)",
                   [(PLAYER, "\t\t\tif st_t >= 90:", "\t\t\tif st_t >= 150:", 1)]),
    "E5_iframes_lt": ("engine: i-frames st_t <= dodge_iframes -> st_t < dodge_iframes (11 em vez de 12)", "deveria falhar (fronteira de i-frames)",
                      [(PLAYER, "st_t <= int(P.get(\"dodge_iframes\", 12))", "st_t < int(P.get(\"dodge_iframes\", 12))", 1)]),
    "E6_engine_lunge26": ("engine: avanço do slash1 2.4 -> 2.6 px/tick (só player.gd)", "deveria falhar: paridade attack_*",
                          [(PLAYER, "var lunge := 2.4 if attack_idx == 0 else 3.0", "var lunge := 2.6 if attack_idx == 0 else 3.0", 1)]),
    "E8_engine_dt_eps": ("engine: DT 1/60 -> 1/60.000001 (desvio relativo 1,7e-8, só player.gd)", "deveria falhar se a paridade fosse bit a bit",
                         [(PLAYER, "const DT := 1.0 / 60.0", "const DT := 1.0 / 60.000001", 1)]),
    "M1_model_nudge3": ("modelo: quina assistida 4 -> 3 px/tick (só movement_lab.py)", "deveria falhar: paridade",
                        [(MODEL, "step = min(4.0, float(k))", "step = min(3.0, float(k))", 1)]),
    "M2_model_facing": ("modelo: limiar de facing l > 0.2 -> l > 0.6 (só movement_lab.py)", "deveria falhar: facing8 diverge em walk_half",
                        [(MODEL, "                if l > 0.2:", "                if l > 0.6:", 1)]),
    "B1_both_no_corner": ("engine+modelo: quina assistida desligada nos dois (locomoção move sem assistência)", "deveria falhar: corner_slide/corridor não atravessam",
                          [(PLAYER, "\t_move(true)", "\t_move(false)", 1), (MODEL, "        self.move(True)", "        self.move(False)", 1)]),
    "B2_both_dodge_latency1": ("engine+modelo: esquiva perde o 1º quadro no aperto (latência +1)", "deveria falhar: decisão G2 latência 0",
                               [(PLAYER, "\t_set_state(S.DODGE)\n\tworld.on_player_dodge(self)\n\tst_t = 1\n\t_tick_dodge()",
                                 "\t_set_state(S.DODGE)\n\tworld.on_player_dodge(self)", 1),
                                (MODEL, "        self.set_state(self.DODGE)\n        self.st_t = 1\n        self.tick_dodge()",
                                 "        self.set_state(self.DODGE)", 1)]),
    "P6_reach200": ("params: slash1.reach_px 100 -> 200 (dobra o alcance)", "deveria falhar: out_of_reach/limite de alcance",
                    lambda p: p["attacks"][0].__setitem__("reach_px", 200)),
    "P7_rootdur30": ("params: root_power_frames 90 -> 30 (raiz 1,5 s -> 0,5 s; GDD fixa 1,5 s)", "deveria falhar: duração da raiz",
                     lambda p: p.__setitem__("root_power_frames", 30)),
    "E9_root_radius600": ("engine: raio da Insígnia 120 -> 600 px (world.gd)", "deveria falhar: raio de 120 px",
                          [(WORLD, "distance_to(at) <= 120.0 + e.hurt_r", "distance_to(at) <= 600.0 + e.hurt_r", 1)]),
    "P6b_reach150": ("params: slash1.reach_px 100 -> 150 (+50%)", "deveria falhar: limite superior de alcance",
                     lambda p: p["attacks"][0].__setitem__("reach_px", 150)),
}


def main() -> int:
    mid, d = sys.argv[1], Path(sys.argv[2]).resolve()
    if "/reports/qa/independent/G2/tmp/clean" not in str(d):
        print(f"RECUSADO: {d} fora das cópias descartáveis")
        return 2
    desc, expect, spec = MUT[mid]
    print(f"MUTAÇÃO {mid}: {desc}\nEXPECTATIVA: {expect}")
    if callable(spec):
        for rel in (PARAMS,):
            p = json.loads((d / rel).read_text())
            spec(p)
            (d / rel).write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n")
        return 0
    for rel, old, new, n in spec:
        f = d / rel
        s = f.read_text()
        c = s.count(old)
        if c != n:
            print(f"INVÁLIDA: '{old[:40]}' ocorre {c}x em {rel} (esperado {n})")
            return 3
        f.write_text(s.replace(old, new))
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--list":
        print("\n".join(MUT))
        sys.exit(0)
    sys.exit(main())
