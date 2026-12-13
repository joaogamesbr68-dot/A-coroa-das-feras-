"""Gera o roteiro de entrada (replay) da demonstração E04 do AP01 V4.0 no Bosque de Musgo (B01).

É um roteiro de entradas de controle (direção + botões), reproduzido pelo jogo real em tempo de simulação:
o que aparece no vídeo é o jogo executando, não uma montagem. Uso:
  .venv/bin/python tests/ap01_v4/make_demo_replay.py tests/ap01_v4/demo_b01.replay.json
"""
import json
import sys

A, D = 1, 2          # bits: ataque, esquiva
seg = []             # (ticks, mx, my, bits_por_tick | None)


def hold(n, mx=0, my=0):
    seg.append((n, mx, my, None))


def tap(bit, mx=0, my=0, n=3):
    seg.append((n, mx, my, bit))


def combo(mx=0, my=0):
    """golpe 1 + golpe 2 (o segundo aperto entra no buffer do primeiro)."""
    tap(A, mx, my, 2); hold(4, 0, 0); tap(A, 0, 0, 2); hold(40, 0, 0)


def face(mx, my):
    hold(2, mx, my); hold(6, 0, 0)


def go(dx=0, dy=0, settle=8):
    """anda dx/dy px (um eixo por vez, velocidade 320 px/s): ~5,33 px por tick."""
    if dx:
        hold(max(1, round((abs(dx) + 3) / 5.333)), 100 if dx > 0 else -100, 0)
    if dy:
        hold(max(1, round((abs(dy) + 3) / 5.333)), 0, 100 if dy > 0 else -100)
    hold(settle)


# 1) parado (respiração, capa, piscada no 3º ciclo de ~1,2 s)
hold(250)
# 2) corrida pelo corredor até a trilha principal (linha 13), virando à direita
go(dy=-640, settle=0); go(dx=512, settle=20)
# 3) broto da direita (35,14): alinhar e golpear voltado para a direita
go(dx=300, settle=0); go(dy=64, settle=6); face(100, 0); combo(); combo(); combo(); hold(20)
# 4) esquiva, broto de cima (32,11): golpe para cima e para a esquerda
tap(D, -100, 0, 2); hold(30); go(dy=-130, settle=4); face(-100, 0); combo(); combo(); hold(10)
face(0, -100); combo(); hold(10)
# 5) corrida longa para a esquerda pela trilha (linha 13), com duas diagonais, até os javalis
go(dy=36, settle=0); go(dx=-600, settle=0); hold(16, -71, 71); hold(16, -71, -71); go(dx=-420, settle=6)
face(-100, 0); combo(); hold(6); tap(D, 100, 0, 2); hold(26); face(-100, 0); combo(); hold(6)
face(0, 100); combo(); hold(6); face(-100, 0); combo(); combo(); tap(D, 0, -100, 2); hold(26)
face(-100, 0); combo(); combo(); hold(20)
# 6) volta correndo e para (retorno ao parado)
go(dx=520, settle=0); hold(160)

frames, t = [], 0
for n, mx, my, bit in seg:
    frames.append([t, mx, my, bit or 0])
    if bit:
        frames.append([t + n, mx, my, 0])
    t += n
frames.append([t, 0, 0, 0])
replay = {"version": 1, "note": "AP01 V4.0 E04 — roteiro de entradas (scripted), jogo real",
          "start": {"seed": 7, "level": "B01", "entry": "spawn", "hp_max": 8, "flags": []},
          "frames": frames, "expect": {}}
out = sys.argv[1] if len(sys.argv) > 1 else "tests/ap01_v4/demo_b01.replay.json"
json.dump(replay, open(out, "w"), indent=None)
print(out, "ticks", t, f"({t / 60:.1f} s)")
