#!/usr/bin/env python3
"""dungeon_forge — templo do Bosque por semente (salas autorais + conectores recíprocos).

Comandos:
  generate --seed N [--blueprint data/dungeon_blueprint.json] [--out JSON]
  validate --count 200 --start-seed 0 [--blueprint B] [--out JSON] [--regressions tests/routes/dungeon_regressions.json]

Algoritmo GEN_VERSION (espelhado em game/dungeon/dungeon_gen.gd; mesma sequência de chamadas ao PRNG):
  1. rng = XorShift32(seed)
  2. para cada grupo alternativo em mandatory (ex. ["T03","T07"]): escolhe rng.randi(len)
  3. embaralha (Fisher-Yates) os índices de blueprint.shuffle_range [a, b] da ordem
  4. caminho em grade: T01 em (0,0) com porta S para ENTRANCE; cada sala seguinte é colocada
     em N/E/W livre (nunca S) escolhido por rng.randi; portas recíprocas
  5. flip horizontal por sala na ordem (rng.randi(2))
  6. T08: candidatos (sala do meio na ordem, lado em E,W,N) com célula livre; rng.randi
Exit: 0 PASS, 1 FAIL, 2 uso.
"""
from __future__ import annotations

import argparse
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import OPPOSITE, ROOT, Level, XorShift32, env_info, read_json, rel, stable_hash, write_json  # noqa: E402

GEN_VERSION = "dungeon_forge/1"
STEP = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}


def flatten_order(bp: dict, rng: XorShift32) -> list[str]:
    order = []
    for item in bp["mandatory"]:
        if isinstance(item, list):
            order.append(item[rng.randi(len(item))])
        else:
            order.append(item)
    a, b = bp.get("shuffle_range", [1, 3])
    mid = order[a:b + 1]
    rng.shuffle(mid)
    order[a:b + 1] = mid
    return order


def generate(seed: int, bp: dict) -> dict:
    rng = XorShift32(seed)
    order = flatten_order(bp, rng)
    rooms: dict[str, dict] = {}
    occupied: dict[tuple[int, int], str] = {}
    cur = (0, 0)
    rooms[order[0]] = {"cell": [0, 0], "doors": {"S": "ENTRANCE"}}
    occupied[cur] = order[0]
    for prev, r in zip(order, order[1:]):
        opts = [d for d in ("N", "E", "W") if (cur[0] + STEP[d][0], cur[1] + STEP[d][1]) not in occupied
                and (cur[0] + STEP[d][0], cur[1] + STEP[d][1]) != (0, 1)]
        d = opts[rng.randi(len(opts))]
        nxt = (cur[0] + STEP[d][0], cur[1] + STEP[d][1])
        rooms[prev]["doors"][d] = r
        rooms[r] = {"cell": [nxt[0], nxt[1]], "doors": {OPPOSITE[d]: prev}}
        occupied[nxt] = r
        cur = nxt
    rooms[order[-1]]["exit"] = "PORTAL_B01"
    for r in order:
        rooms[r]["flip"] = rng.randi(2)
    optional = {}
    a, b = bp.get("shuffle_range", [1, 3])
    for opt in bp.get("optional", []):
        cands = []
        for host in order[a:b + 1]:
            hx, hy = rooms[host]["cell"]
            for side in ("E", "W", "N"):
                c = (hx + STEP[side][0], hy + STEP[side][1])
                if c not in occupied and c != (0, 1) and side not in rooms[host]["doors"]:
                    cands.append((host, side, c))
        if cands:
            host, side, c = cands[rng.randi(len(cands))]
            rooms[host]["doors"][side] = opt
            rooms[opt] = {"cell": [c[0], c[1]], "doors": {OPPOSITE[side]: host}, "flip": rng.randi(2)}
            occupied[c] = opt
            optional[opt] = {"attached_to": host, "side": side}
    out = {"generator_version": GEN_VERSION, "seed": seed, "order": order, "rooms": {k: rooms[k] for k in sorted(rooms)},
           "optional": optional}
    out["hash"] = stable_hash({k: v for k, v in out.items() if k != "hash"})
    return out


# ------------------------------------------------------------------ validação
_template_cache: dict = {}
TEMPLATE_OVERRIDE: Path | None = None  # --templates DIR: arquivos ali substituem os de levels/temple (fixtures negativas)


def template_path(room_id: str) -> Path:
    if TEMPLATE_OVERRIDE is not None and (TEMPLATE_OVERRIDE / f"{room_id}.lvl.json").exists():
        return TEMPLATE_OVERRIDE / f"{room_id}.lvl.json"
    return ROOT / "levels/temple" / f"{room_id}.lvl.json"


def template_pairs(room_id: str, flip: int, budget: float = 240.0) -> dict | None:
    """Resultados level_lab por par de sockets (cache). None se template ausente."""
    key = (room_id, flip)
    if key in _template_cache:
        return _template_cache[key]
    p = template_path(room_id)
    if not p.exists():
        _template_cache[key] = None
        return None
    import copy
    from level_lab import check_level, solve_level
    data = read_json(p)
    if flip:
        data = flip_level(copy.deepcopy(data))
    lv = Level(data, rel(p))
    errs = check_level(lv)
    if errs:
        res = {"check": errs, "pairs": {}}
    else:
        sr = solve_level(lv, budget)
        res = {"check": [], "status": sr["status"], "pairs": {(x["entry"], x["exit"]): x for x in sr.get("pairs", [])},
               "sockets": sorted(data.get("sockets", {}))}
    _template_cache[key] = res
    return res


def flip_level(d: dict) -> dict:
    """Espelho horizontal (mesma regra do loader Godot)."""
    w = d["size_tiles"]["w"]
    d["grid"] = [row[::-1] for row in d["grid"]]
    for e in d["entities"]:
        e["x"] = w - 1 - e["x"]
        p = e.get("params", {})
        if "cells" in p:
            p["cells"] = [[w - 1 - c[0], c[1]] for c in p["cells"]]
    sk = d.get("sockets", {})
    if sk:
        new = {}
        for side, c in sk.items():
            ns = {"E": "W", "W": "E"}.get(side, side)
            nx = (w - 2 - c[0]) if side in ("N", "S") else (w - 1 - c[0])  # N/S: abertura de 2 colunas
            new[ns] = [nx, c[1]]
        d["sockets"] = new
    return d


DEFAULT_ORDER_RULES = {"first": "T01", "last": "T06", "before": [["T01", "T02"], ["T01", "T04"]],
                       "immediately_before": [["T05", "T06"]]}


def validate_layout(lay: dict, bp: dict, check_rooms: bool = True) -> list[str]:
    errs = []
    order = lay["order"]
    rooms = lay["rooms"]
    alts = [x for x in bp["mandatory"] if isinstance(x, list)]
    # ordem / restrições do blueprint (order_rules, lidas do arquivo — não fixas no código)
    rules = bp.get("order_rules", DEFAULT_ORDER_RULES)
    if order[0] != rules["first"]:
        errs.append(f"{rules['first']} não é a primeira sala")
    if order[-1] != rules["last"]:
        errs.append(f"{rules['last']} não é a sala final")
    for a_, b_ in rules.get("before", []):
        if a_ in order and b_ in order and order.index(b_) < order.index(a_):
            errs.append(f"{b_} antes de {a_}")
    for a_, b_ in rules.get("immediately_before", []):
        if a_ not in order or b_ not in order or order.index(a_) != order.index(b_) - 1:
            errs.append(f"{a_} não está imediatamente antes de {b_}")
    for g in alts:
        n = sum(1 for r in g if r in order)
        if n != 1:
            errs.append(f"grupo alternativo {g} com {n} salas na rota")
    mand = [x for x in bp["mandatory"] if not isinstance(x, list)]
    for m in mand:
        if m not in order:
            errs.append(f"sala obrigatória ausente: {m}")
    # células sem sobreposição
    cells = {}
    for r, info in rooms.items():
        c = tuple(info["cell"])
        if c in cells:
            errs.append(f"sobreposição {r}/{cells[c]} em {c}")
        cells[c] = r
    # portas recíprocas + adjacência
    for r, info in rooms.items():
        for side, tgt in info["doors"].items():
            if tgt in rooms:
                back = rooms[tgt]["doors"].get(OPPOSITE[side])
                if back != r:
                    errs.append(f"porta não recíproca {r}.{side}->{tgt} (volta={back})")
                dx, dy = STEP[side]
                if [info["cell"][0] + dx, info["cell"][1] + dy] != rooms[tgt]["cell"]:
                    errs.append(f"porta {r}.{side} não adjacente a {tgt}")
            elif tgt != "ENTRANCE":
                errs.append(f"porta {r}.{side} aponta para {tgt} inexistente")
    # progressão com travas: porta para a próxima sala abre após limpar a atual
    cleared: set[str] = set()
    reach = {order[0]}
    for i, r in enumerate(order):
        if r not in reach:
            errs.append(f"sala obrigatória inalcançável: {r}")
            break
        cleared.add(r)
        if i + 1 < len(order):
            nxt = order[i + 1]
            if nxt not in rooms[r]["doors"].values():
                errs.append(f"sem porta {r}->{nxt}")
            reach.add(nxt)
    # opcional alcançável e retornável
    for opt, inf in lay.get("optional", {}).items():
        host = inf["attached_to"]
        if host not in order or opt not in rooms:
            errs.append(f"opcional {opt} sem anfitrião válido")
            continue
        if rooms[opt]["doors"] != {OPPOSITE[inf["side"]]: host}:
            errs.append(f"opcional {opt} portas inválidas")
    # Insígnia só após o chefe
    for r in rooms:
        if r == "T06":
            continue
        p = template_path(r)
        if p.exists():
            d = read_json(p)
            if any(e.get("params", {}).get("item") == "insignia" for e in d["entities"]):
                errs.append(f"Insígnia antes do chefe em {r}")
    # salas: par entrada->saída resolvível nos templates (com flip)
    have_templates = False
    if check_rooms:
        have_templates = any(template_pairs(r, rooms[r]["flip"]) is not None for r in rooms)
    if check_rooms and have_templates:
        for r in rooms:
            if template_pairs(r, rooms[r]["flip"]) is None:
                errs.append(f"template ausente: levels/temple/{r}.lvl.json (salas parcialmente validadas não contam)")
        for i, r in enumerate(order):
            entry = "S" if i == 0 else next(s for s, t in rooms[r]["doors"].items() if t == order[i - 1])
            exits = [s for s, t in rooms[r]["doors"].items() if s != entry]
            tp = template_pairs(r, rooms[r]["flip"])
            if tp is None:
                continue
            if tp["check"]:
                errs.append(f"template {r} falha check: {tp['check'][:2]}")
                continue
            for ex in exits:
                pr = tp["pairs"].get((entry, ex))
                if not pr or pr["status"] != "PASS" or pr.get("return") != "PASS":
                    errs.append(f"{r} flip={rooms[r]['flip']} {entry}->{ex} não resolvível ({pr and pr['status']}/{pr and pr.get('return')})")
            if rooms[r].get("exit"):  # sala final: entrada -> portal/saída do templo
                pr = tp["pairs"].get((entry, "EXIT"))
                if not pr or pr["status"] != "PASS":
                    errs.append(f"{r} flip={rooms[r]['flip']} {entry}->saída {rooms[r]['exit']} não resolvível ({pr and pr['status']})")
        for opt, inf in lay.get("optional", {}).items():
            tp = template_pairs(opt, rooms[opt]["flip"])
            if tp is None:
                continue
            side_in = OPPOSITE[inf["side"]]
            pr = tp["pairs"].get((side_in, "goal+return"))
            if tp["check"] or not pr or pr["status"] != "PASS":
                errs.append(f"opcional {opt} flip={rooms[opt]['flip']} entrada {side_in}: objetivo+retorno não resolvível ({pr and pr['status']})")
            if side_in not in (tp.get("sockets") or {side_in: 1}):
                errs.append(f"opcional {opt} sem socket {side_in}")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dungeon_forge", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate"); g.add_argument("--seed", type=int, required=True)
    g.add_argument("--blueprint", default="data/dungeon_blueprint.json"); g.add_argument("--out")
    v = sub.add_parser("validate"); v.add_argument("--count", type=int, default=200); v.add_argument("--start-seed", type=int, default=0)
    v.add_argument("--blueprint", default="data/dungeon_blueprint.json"); v.add_argument("--out")
    v.add_argument("--regressions", default="tests/routes/dungeon_regressions.json"); v.add_argument("--no-rooms", action="store_true")
    v.add_argument("--templates", default=None, help="diretório cujos T0x.lvl.json substituem os de levels/temple")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        bp = read_json(ROOT / a.blueprint if not Path(a.blueprint).is_absolute() else a.blueprint)
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    if a.cmd == "generate":
        lay = generate(a.seed, bp)
        if a.out:
            write_json(a.out, lay)
        else:
            import json
            print(json.dumps(lay, ensure_ascii=False, indent=2))
        errs = validate_layout(lay, bp)
        if errs:
            print("FAIL: " + "; ".join(errs), file=sys.stderr)
            return 1
        return 0
    global TEMPLATE_OVERRIDE
    if getattr(a, "templates", None):
        TEMPLATE_OVERRIDE = Path(a.templates) if Path(a.templates).is_absolute() else ROOT / a.templates
        if not TEMPLATE_OVERRIDE.is_dir():
            print(f"ERROR: --templates {a.templates} não é diretório", file=sys.stderr)
            return 2
    if a.count < 1:
        print("ERROR: --count deve ser >= 1 (execução com 0 seeds não é evidência)", file=sys.stderr)
        return 2
    seeds = list(range(a.start_seed, a.start_seed + a.count))
    reg_path = ROOT / a.regressions
    if reg_path.exists():
        seeds += [s for s in read_json(reg_path).get("seeds", []) if s not in seeds]
    failures = []
    hashes = {}
    orders = {}
    alt = {}
    opt_hosts = {}
    for s in seeds:
        l1 = generate(s, bp)
        l2 = generate(s, bp)
        if l1["hash"] != l2["hash"]:
            failures.append({"seed": s, "errors": ["não determinístico"]})
            continue
        errs = validate_layout(l1, bp, check_rooms=not a.no_rooms)
        if errs:
            failures.append({"seed": s, "errors": errs})
        hashes[s] = l1["hash"]
        orders[" ".join(l1["order"])] = orders.get(" ".join(l1["order"]), 0) + 1
        for r in ("T03", "T07"):
            if r in l1["order"]:
                alt[r] = alt.get(r, 0) + 1
        for o, inf in l1["optional"].items():
            opt_hosts[inf["attached_to"]] = opt_hosts.get(inf["attached_to"], 0) + 1
    rooms_checked = not a.no_rooms and any(v is not None for v in _template_cache.values())
    report = {"generator_version": GEN_VERSION, "count": len(seeds), "start_seed": a.start_seed, "failures": failures,
              "distinct_layouts": len(set(hashes.values())), "orders": orders, "alternatives": alt, "optional_hosts": opt_hosts,
              "room_solvability": "checked" if rooms_checked else "NOT_RUN (templates ausentes em levels/temple)",
              "templates": {f"{k[0]}{'_flip' if k[1] else ''}": (v if v is None else {"status": v.get("status"), "check": v["check"]})
                            for k, v in sorted(_template_cache.items())},
              "template_override": rel(TEMPLATE_OVERRIDE) if TEMPLATE_OVERRIDE else None,
              "env": env_info(), "status": "FAIL" if failures else "PASS"}
    if a.out:
        write_json(ROOT / a.out if not Path(a.out).is_absolute() else a.out, report)
    report["scope"] = "estrutural+salas" if rooms_checked else "estrutural (salas NOT_RUN)"
    if a.out:
        write_json(ROOT / a.out if not Path(a.out).is_absolute() else a.out, report)
    print(f"{report['status']} [{report['scope']}]: {len(seeds) - len(failures)}/{len(seeds)} seeds aprovadas "
          f"({len(failures)} reprovadas); layouts distintos={report['distinct_layouts']}; "
          f"ordens={len(orders)}; alternativas={alt}; salas={report['room_solvability']}")
    for f in failures[:5]:
        print(f"  seed {f['seed']}: {f['errors'][:3]}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
