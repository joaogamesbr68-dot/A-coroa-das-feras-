"""Gera o roteiro (replay) da vitrine do herói AP01 V4.0 no Bosque de Musgo (B01): E01 parado, E02 corrida, E03 golpes.

O herói fica na clareira central (21,14), onde a câmera o mantém no centro da tela (960, 540): os recortes
dos vídeos E01–E03 saem da captura do jogo real em 1920×1080, sem ampliar. Uso:
  .venv/bin/python tests/ap01_v4/make_showcase_replay.py tests/ap01_v4/showcase_b01.replay.json
Marcas de tempo (tick inicial de cada trecho) vão para o campo "marks" do arquivo.
"""
import json
import sys

A, D = 1, 2
seg, marks, T = [], {}, [0]


def hold(n, mx=0, my=0, bit=None):
    seg.append((n, mx, my, bit)); T[0] += n


def mark(name):
    marks[name] = T[0]


def tap(bit, mx=0, my=0, n=2):
    hold(n, mx, my, bit)


def combo(mx=0, my=0):
    tap(A, mx, my, 2); hold(4); tap(A, 0, 0, 2); hold(44)


def face(mx, my):
    hold(2, mx, my); hold(10)


def go(dx=0, dy=0, settle=0):
    if dx:
        hold(max(1, round((abs(dx) + 3) / 5.333)), 100 if dx > 0 else -100, 0)
    if dy:
        hold(max(1, round((abs(dy) + 3) / 5.333)), 0, 100 if dy > 0 else -100)
    if settle:
        hold(settle)


# chegada à clareira central (21,14)
go(dy=-576, settle=20)
# E01 — parado nas quatro direções
face(0, 100); mark("idle_front"); hold(330)
face(100, 0); mark("idle_side"); hold(240)
face(-100, 0); mark("idle_left"); hold(240)
face(0, -100); mark("idle_back"); hold(240)
# E02 — corrida: laço com retas, diagonais e mudanças de direção
mark("run")
go(dx=256); hold(14, 71, 71); go(dx=-448); hold(14, -71, -71); go(dy=-64); go(dx=192); go(dy=64)
hold(12, 71, -71); hold(12, -71, 71); go(dx=-128); go(dx=128, settle=30)
mark("run_end")
# E03 — golpes (golpe 1 + golpe 2) nas quatro direções
face(100, 0); mark("attack_side"); combo(); hold(20)
face(-100, 0); mark("attack_left"); combo(); hold(20)
face(0, 100); mark("attack_front"); combo(); hold(20)
face(0, -100); mark("attack_back"); combo(); hold(20)
# reações: esquivas
mark("dodge")
tap(D, 100, 0); hold(40); tap(D, -100, 0); hold(40); tap(D, 0, 100); hold(40); tap(D, 0, -100); hold(40)
mark("end"); hold(30)

frames, t = [], 0
for n, mx, my, bit in seg:
    frames.append([t, mx, my, bit or 0])
    if bit:
        frames.append([t + n, mx, my, 0])
    t += n
frames.append([t, 0, 0, 0])
replay = {"version": 1, "note": "AP01 V4.0 E01–E03 — roteiro de entradas (scripted), jogo real",
          "start": {"seed": 7, "level": "B01", "entry": "spawn", "hp_max": 5, "flags": []},
          "marks": marks, "frames": frames, "expect": {}}
out = sys.argv[1] if len(sys.argv) > 1 else "tests/ap01_v4/showcase_b01.replay.json"
json.dump(replay, open(out, "w"), indent=None)
print(out, "ticks", t, f"({t / 60:.1f} s)", marks)
