#!/usr/bin/env python3
"""Gerador das fixtures da re-revisão QA-G1b (revisor qa-regressao, rodada r2).

Escreve fixtures .lvl.json e rotas manuais (.route.json) nesta pasta. Não depende de nada do repositório
além da biblioteca padrão. Uso: python gen_fixtures.py  (cwd = esta pasta ou qualquer outra).
Convenção: x = coluna, y = linha. Cada fixture tem `expected` em intended_route_notes.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
TEMPLATES = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # levels/temple da cópia limpa (para N1/N2/D4b)


def lvl(id_, grid, ents, *, exits=None, notes="", extra=None):
    h, w = len(grid), len(grid[0])
    assert all(len(r) == w for r in grid), id_
    d = {"id": id_, "title": id_, "function": "teach", "challenges": [], "size_tiles": {"w": w, "h": h},
         "tile_px": 64, "camera": {"mode": "fixed", "limits": [0, 0, w * 64, h * 64]}, "spawn": "spawn",
         "exits": exits if exits is not None else [{"id": "exit", "to": "END_FIXTURE"}], "checkpoints": [],
         "entities": ents, "legend": {"#": "solid", ".": "floor", "~": "water"}, "art_layer": "fixture",
         "intended_route_notes": notes, "difficulty": 1, "grid": grid}
    if extra:
        d.update(extra)
    return d


def E(id_, type_, x, y, **params):
    return {"id": id_, "type": type_, "x": x, "y": y, "params": params}


def save(d, name=None):
    p = OUT / f"{name or d['id']}.lvl.json"
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return p


def route(name, level_id, acts):
    (OUT / "routes").mkdir(exist_ok=True)
    (OUT / "routes" / f"{name}.route.json").write_text(json.dumps({"level": level_id, "route": acts}) + "\n")


# ------------------------------------------------------------------ achados anteriores
# B1: saída exige flag sem produtor (check/solve devem reprovar)
save(lvl("R2_B1_EXIT_REQ", ["#######", "#.....#", "#.....#", "#.....#", "#######"],
         [E("spawn", "spawn", 1, 2), E("exit", "exit", 5, 2, requires="selo_quebrado")],
         notes="ESPERADO FAIL: saída exige flag sem produtor"))
route("R2_B1_EXIT_REQ.manual", "R2_B1_EXIT_REQ", ["move_E"] * 4)
# B1b: produtor existe mas está num bolsão inalcançável
save(lvl("R2_B1b_EXIT_REQ_POCKET", ["#########", "#.....#.#", "#.....#.#", "#.....#.#", "#########"],
         [E("spawn", "spawn", 1, 2), E("lever", "lever", 7, 2, sets="selo"), E("exit", "exit", 5, 2, requires="selo")],
         notes="ESPERADO FAIL: alavanca produtora emparedada"))
# B2: porta de 2 células (vertical) com a alavanca atrás dela
save(lvl("R2_B2_DOOR_2CELLS", ["##########", "#....#...#", "#........#", "#........#", "##########"],
         [E("spawn", "spawn", 1, 2), E("door", "door", 5, 2, requires="abre", cells=[[5, 2], [5, 3]]),
          E("lever", "lever", 7, 2, sets="abre"), E("exit", "exit", 8, 1)],
         notes="ESPERADO FAIL: alavanca atrás da porta de 2 células"))
route("R2_B2_DOOR_2CELLS.manual", "R2_B2_DOOR_2CELLS", ["move_S", "move_E", "move_E", "move_E", "move_E", "move_E", "move_E", "move_E", "move_N", "move_N"])
# B3: placa sem trava (by:any) longe da porta
save(lvl("R2_B3_PLATE_NOLATCH", ["#########", "#....#..#", "#.......#", "#....#..#", "#########"],
         [E("spawn", "spawn", 1, 3), E("plate", "plate", 2, 1, sets="porta", by="any", latch=False),
          E("door", "door", 5, 2, requires="porta"), E("exit", "exit", 7, 2)],
         notes="ESPERADO FAIL: a flag da placa some ao sair dela, a porta fecha antes"))
# R1: inimigo andante emparedado; porta exige room_clear
save(lvl("R2_R1_ENEMY_WALLED", ["###########", "#.....#...#", "#.........#", "#.....#####", "#.....##.##", "###########"],
         [E("spawn", "spawn", 1, 2), E("boar", "enemy", 8, 4, kind="boar"), E("door", "door", 6, 2, requires="room_clear"),
          E("exit", "exit", 8, 2)], extra={"clear": {"type": "enemies"}},
         notes="ESPERADO FAIL: inimigo inalcançável, combate não pode ser suposto"))
# R1 positivo: inimigo alcançável -> PASS condicional com SUPOSIÇÕES no stdout
save(lvl("R2_R1_ENEMY_OK", ["##############", "#.......#....#", "#............#", "#.......######", "#.......######", "##############"],
         [E("spawn", "spawn", 1, 1), E("boar", "enemy", 7, 4, kind="boar"), E("door", "door", 8, 2, requires="room_clear"),
          E("exit", "exit", 11, 2)], extra={"clear": {"type": "enemies"}},
         notes="ESPERADO PASS condicional (SUPOSIÇÕES no stdout)"))

# ------------------------------------------------------------------ D1–D7
# D1: placa latch:false by:any adjacente à porta que ela abre
save(lvl("R2_D1_PLATE_ADJ_DOOR", ["########", "#...####", "#......#", "#...####", "########"],
         [E("spawn", "spawn", 1, 2), E("plate", "plate", 3, 2, sets="p", by="any", latch=False),
          E("door", "door", 4, 2, requires="p"), E("exit", "exit", 6, 2)],
         notes="D1: porta fecha sobre o jogador ao sair da placa; ESPERADO FAIL (ou aviso)"))
route("R2_D1_PLATE_ADJ_DOOR.manual", "R2_D1_PLATE_ADJ_DOOR", ["move_E"] * 5)
# D2: clear flag (alavanca) + saída exige room_clear
save(lvl("R2_D2_EXIT_RC_FLAG", ["#######", "#.....#", "#.....#", "#.....#", "#######"],
         [E("spawn", "spawn", 1, 2), E("lever", "lever", 3, 1, sets="alav"), E("exit", "exit", 5, 2, requires="room_clear")],
         extra={"clear": {"type": "flag", "flag": "alav"}}, notes="D2: engine não seta room_clear para clear=flag"))
route("R2_D2_EXIT_RC_FLAG.manual", "R2_D2_EXIT_RC_FLAG", ["move_E", "move_E", "interact_N:lever", "move_E", "move_E"])
# D2c (controle): mesma sala, porta (não saída) exige room_clear -> engine usa is_clear() e funciona
save(lvl("R2_D2c_DOOR_RC_FLAG", ["########", "#....#.#", "#......#", "#....#.#", "########"],
         [E("spawn", "spawn", 1, 2), E("lever", "lever", 3, 1, sets="alav"), E("door", "door", 5, 2, requires="room_clear"),
          E("exit", "exit", 6, 2)], extra={"clear": {"type": "flag", "flag": "alav"}},
         notes="controle de D2: porta com room_clear usa room.is_clear() na engine"))
route("R2_D2c_DOOR_RC_FLAG.manual", "R2_D2c_DOOR_RC_FLAG", ["move_E", "move_E", "interact_N:lever", "move_E", "move_E", "move_E"])
# D2n: sem clear (none) + saída exige room_clear
save(lvl("R2_D2n_EXIT_RC_NONE", ["#######", "#.....#", "#.....#", "#.....#", "#######"],
         [E("spawn", "spawn", 1, 2), E("exit", "exit", 5, 2, requires="room_clear")],
         notes="D2/D3: clear ausente (none) + saída com room_clear"))
route("R2_D2n_EXIT_RC_NONE.manual", "R2_D2n_EXIT_RC_NONE", ["move_E"] * 4)
# D3: sem clear + ponte exige room_clear
save(lvl("R2_D3_BRIDGE_RC_NONE", ["########", "#..~...#", "#..~...#", "#..~...#", "########"],
         [E("spawn", "spawn", 1, 2), E("bridge", "bridge", 3, 2, requires="room_clear", cells=[[3, 2]]), E("exit", "exit", 6, 2)],
         notes="D3: ponte com room_clear em sala sem clear"))
route("R2_D3_BRIDGE_RC_NONE.manual", "R2_D3_BRIDGE_RC_NONE", ["move_E"] * 5)
# D4: portal + clear por placa sem trava
save(lvl("R2_D4_PORTAL_PLATE", ["#########", "#.......#", "#.......#", "#.......#", "#########"],
         [E("spawn", "spawn", 1, 2), E("plate", "plate", 2, 3, sets="p", by="any", latch=False),
          E("portal", "portal", 7, 2, to="END_FIXTURE"), E("exit", "exit", 8, 0)],
         extra={"clear": {"type": "flag", "flag": "p"}}, notes="D4: portal exige is_clear() dinâmico na engine"))
route("R2_D4_PORTAL_PLATE.manual", "R2_D4_PORTAL_PLATE", ["move_S", "move_E", "move_N", "move_E", "move_E", "move_E", "move_E", "move_E"])
# D5: voador emparedado
save(lvl("R2_D5_FLYER_WALLED", ["###########", "#.....#...#", "#.........#", "#.....#####", "#.....##.##", "###########"],
         [E("spawn", "spawn", 1, 2), E("moth", "enemy", 8, 4, kind="moth", flyer=True), E("door", "door", 6, 2, requires="room_clear"),
          E("exit", "exit", 8, 2)], extra={"clear": {"type": "enemies"}},
         notes="D5: voador cercado de paredes (voa sobre água, não atravessa parede)"))
# D6: 1 socket, sem saída nem goal; socket SOBRE PAREDE e spawn isolado (sala obviamente quebrada)
save(lvl("R2_D6_ONE_SOCKET", ["#########", "#.#######", "#########"],
         [E("spawn", "spawn", 1, 1)], exits=[], extra={"sockets": {"S": [4, 2]}},
         notes="D6: 1 socket em parede; nada a verificar => não pode ser PASS"))
# D7: chave atrás da própria porta (1 célula) e (2 células)
save(lvl("R2_D7_KEY_1CELL", ["########", "#...#..#", "#......#", "#...#..#", "########"],
         [E("spawn", "spawn", 1, 2), E("door", "door", 4, 2, requires_item="key"), E("key", "key", 5, 1), E("exit", "exit", 6, 2)],
         notes="D7: chave atrás da própria porta (1 célula); ESPERADO FAIL"))
route("R2_D7_KEY_1CELL.manual", "R2_D7_KEY_1CELL", ["move_E"] * 5)
save(lvl("R2_D7b_KEY_2CELL", ["########", "#...#..#", "#......#", "#......#", "########"],
         [E("spawn", "spawn", 1, 2), E("door", "door", 4, 2, requires_item="key", cells=[[4, 2], [4, 3]]), E("key", "key", 5, 1),
          E("exit", "exit", 6, 2)], notes="D7: chave atrás da própria porta (2 células); ESPERADO FAIL"))
route("R2_D7b_KEY_2CELL.manual", "R2_D7b_KEY_2CELL", ["move_E"] * 5)

# ------------------------------------------------------------------ novos negativos
# N4: alavanca atrás de quina de parede (diagonal) — solver exige adjacência ortogonal; engine alcança 92 px sem linha de visão
save(lvl("R2_N4_LEVER_CORNER", ["#########", "#...#.###", "#....#..#", "#......##", "#########"],
         [E("spawn", "spawn", 1, 2), E("lever", "lever", 5, 1, sets="abre"), E("door", "door", 5, 3, requires="abre"),
          E("exit", "exit", 7, 2)],
         notes="N4: alavanca (5,1) num bolsão selado (vizinhos ortogonais todos parede); (4,2) é vizinha diagonal. ESPERADO FAIL"))
route("R2_N4_LEVER_CORNER.manual", "R2_N4_LEVER_CORNER", ["move_E", "move_E", "move_E", "interact_N:lever", "move_S", "move_E", "move_E", "move_N", "move_E"])

if TEMPLATES:
    t01 = json.loads((TEMPLATES / "T01.lvl.json").read_text())
    t08 = json.loads((TEMPLATES / "T08.lvl.json").read_text())
    # D4b (G3): T01 com a alavanca do clear trocada por placa by:any latch:false no mesmo lugar
    d = copy.deepcopy(t01)
    for e in d["entities"]:
        if e["type"] == "lever":
            e["type"] = "plate"
            e["params"] = {"sets": e["params"]["sets"], "by": "any", "latch": False}
    d["intended_route_notes"] = "QA-G1b r2 D4b: clear por placa sem trava; sockets locked fecham ao sair da placa"
    (OUT / "tpl_D4b").mkdir(exist_ok=True)
    (OUT / "tpl_D4b" / "T01.lvl.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    # N1 (G3): T01 com o socket E (vira W com flip=1 na seed 1) declarado 2 colunas para dentro (fora da borda)
    d = copy.deepcopy(t01)
    d["sockets"]["E"] = [d["sockets"]["E"][0] - 2, d["sockets"]["E"][1]]
    d["intended_route_notes"] = "QA-G1b r2 N1: socket E fora da borda (x=w-3); engine só dispara na borda"
    (OUT / "tpl_N1").mkdir(exist_ok=True)
    (OUT / "tpl_N1" / "T01.lvl.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    # N2 (G3): T08 com o baú emparedado (como NEG_T08_CHEST_WALLED) E goal com chave digitada errada ("flag")
    d = copy.deepcopy(t08)
    cx, cy = next((e["x"], e["y"]) for e in d["entities"] if e["type"] == "chest")
    g = [list(r) for r in d["grid"]]
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (dx or dy) and g[cy + dy][cx + dx] == ".":
                g[cy + dy][cx + dx] = "R"
    d["grid"] = ["".join(r) for r in g]
    d["goal"] = {"flag": d["goal"]["flags"]}
    d["intended_route_notes"] = "QA-G1b r2 N2: baú emparedado + goal com chave 'flag' (typo de 'flags')"
    (OUT / "tpl_N2").mkdir(exist_ok=True)
    (OUT / "tpl_N2" / "T08.lvl.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    # N2b: mesmo baú emparedado, goal com flags vazias
    d2 = copy.deepcopy(d)
    d2["goal"] = {"flags": []}
    d2["intended_route_notes"] = "QA-G1b r2 N2b: baú emparedado + goal.flags vazio"
    (OUT / "tpl_N2b").mkdir(exist_ok=True)
    (OUT / "tpl_N2b" / "T08.lvl.json").write_text(json.dumps(d2, ensure_ascii=False, indent=1) + "\n")
    # N2c (controle): baú emparedado com goal correto -> deve reprovar
    d3 = copy.deepcopy(d)
    d3["goal"] = {"flags": t08["goal"]["flags"]}
    d3["intended_route_notes"] = "QA-G1b r2 N2c (controle): baú emparedado, goal correto"
    (OUT / "tpl_N2c").mkdir(exist_ok=True)
    (OUT / "tpl_N2c" / "T08.lvl.json").write_text(json.dumps(d3, ensure_ascii=False, indent=1) + "\n")
    # N3 (G3 --templates): diretório de override com nome de arquivo fora do padrão (minúsculo)
    (OUT / "tpl_N3").mkdir(exist_ok=True)
    (OUT / "tpl_N3" / "t08.lvl.json").write_text(json.dumps(d3, ensure_ascii=False, indent=1) + "\n")
print("ok", OUT)
