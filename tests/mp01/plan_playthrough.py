"""MP01 — plano de partida completa para o playbot do engine (teste de aceitação, não ferramenta de produção).

Calcula, para uma seed, a sequência de trechos (área, rota) do novo jogo ao final, usando o solver existente
(tools/level_lab.solve) e o gerador de templo (tools/dungeon_forge.generate). Combate entra como a ação
"fight" (o playbot luta de verdade no engine). Uso:
  python tests/mp01/plan_playthrough.py --seed 7 --out tmp/mp01_plan_7.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from acf_common import Level, read_json  # noqa: E402
import dungeon_forge  # noqa: E402
import level_lab  # noqa: E402

OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}


def world(lid: str) -> Level:
    return Level(read_json(ROOT / "levels/world" / f"{lid}.lvl.json"))


def cells_of(lv: Level, eid: str) -> set:
    e = lv.by_id[eid]
    out = {(e["x"], e["y"])}
    out |= {tuple(c) for c in e["params"].get("cells", [])}
    return out


def start_of(lv: Level, eid: str) -> tuple:
    e = lv.by_id[eid]
    return (e["x"], e["y"])


def leg(lv: Level, start, goal, pre=(), post=(), **kw) -> dict:
    r = level_lab.solve(lv, 60.0, start=start, goal_cells=goal, **kw)
    if r["status"] != "PASS":
        raise SystemExit(f"solver {r['status']} em {lv.id} {start}->{sorted(goal)}: {r.get('reason')}")
    route = [a for a in r["route"] if not a.startswith("assume")]
    ## combate primeiro: no engine os sockets trancados só abrem com a sala limpa, e o solver
    ## registra a suposição de combate no fim da rota (ao cumprir o objetivo)
    fight = ["fight"] if any(a.startswith("assume") for a in r["route"]) and "fight" not in pre else []
    return {"area": lv.id, "start": list(start), "route": fight + list(pre) + route + list(post)}


def temple_room(rid: str, flip: int, doors: dict) -> Level:
    """Sala como o engine a monta para a seed: espelhada e com os sockets sem ligação murados."""
    d = read_json(ROOT / "levels/temple" / f"{rid}.lvl.json")
    if flip:
        d = dungeon_forge.flip_level(d)
    grid = [list(r) for r in d["grid"]]
    for side, (x, y) in d["sockets"].items():
        if side in doors:
            continue
        cells = [(x, y), (x + 1, y)] if side in "NS" else [(x, y - 1), (x, y), (x, y + 1)]
        for cx, cy in cells:
            grid[cy][cx] = "#"
    d["grid"] = ["".join(r) for r in grid]
    d["sockets"] = {s: c for s, c in d["sockets"].items() if s in doors}
    return Level(d)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    bp = read_json(ROOT / "data/dungeon_blueprint.json")
    lay = dungeon_forge.generate(a.seed, bp)
    legs = []
    v, b, m, p = world("V01"), world("B01"), world("M01"), world("P01")
    legs.append(leg(v, start_of(v, "spawn"), cells_of(v, "exit_north")))
    legs.append(leg(b, start_of(b, "from_v01"), cells_of(b, "exit_east")))
    legs.append(leg(m, start_of(m, "from_b01"), cells_of(m, "exit_temple"), pre=["fight"], assume_flags=("@miniboss_clear", "miniboss_clear")))
    order = lay["order"]
    for i, rid in enumerate(order):
        info = lay["rooms"][rid]
        lv = temple_room(rid, int(info.get("flip", 0)), info["doors"])
        sk = lv.data["sockets"]
        entry = "S" if i == 0 else next(s for s, t in info["doors"].items() if t == order[i - 1])
        need = lv.data.get("clear", {}).get("type", "none") != "none"
        sx, sy = sk[entry]
        inward = {"N": (sx, sy + 1), "S": (sx, sy - 1), "W": (sx + 1, sy), "E": (sx - 1, sy)}[entry]
        if rid == "T06":
            legs.append(leg(lv, inward, cells_of(lv, "portal_b01"), pre=["fight"], assume_flags=("room_clear",)))
        else:
            ex = next(s for s, t in info["doors"].items() if t == order[i + 1])
            legs.append(leg(lv, inward, {tuple(sk[ex])}, need_clear=need, pre=["rest"] if rid == "T05" else ()))
    # volta ao bosque pelo portal: poder da Insígnia no portão de raízes e saída norte
    gate = start_of(b, "root_gate_p01")
    below = (gate[0], gate[1] + 1)
    g1 = leg(b, start_of(b, "temple_portal"), {below}, assume_items=("insignia",), assume_flags=("insignia",))
    g1["route"] += ["power_N", "move_N", "move_N"]
    legs.append(g1)
    trig = cells_of(p, "ending_trigger")
    legs.append(leg(p, start_of(p, "from_b01"), trig, post=["wait_end"]))
    out = {"seed": a.seed, "order": order, "layout_hash": lay["hash"], "legs": legs}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False))
    print(f"PLAN seed={a.seed} ordem={'-'.join(order)} trechos={len(legs)} ações={sum(len(l['route']) for l in legs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
