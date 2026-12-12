#!/usr/bin/env python3
"""level_lab — validação, solver, preview e replay de níveis ACF (.lvl.json).

Comandos:
  check L [L...]                      estrutura, schema, spawn seguro, saídas, ligações
  solve L --profile P --mode topdown --budget 60 [--out JSON] [--assume-items insignia]
                                      BFS de estados (posição, flags, blocos, itens);
                                      detecta softlock (estado alcançável sem rota ao objetivo);
                                      orçamento estourado => INCONCLUSIVE (exit 1)
  preview L --out PNG [--route JSON] [--scale 16]
  replay L R                          reexecuta rota (JSON de ações) no modelo e exige objetivo
  replay-all [--dir tests/routes]     todas as rotas *.route.json
  redundancy LEVELS...                pares de salas com mesma função e geometria quase igual

Exit: 0 PASS, 1 FAIL/INCONCLUSIVE, 2 erro de uso.
Limite: prova de navegação em grade conservadora (1 célula = 64 px; colisor 36x28 cabe);
combate é suposição registrada e deve ser validado por replay em engine e humano.
"""
from __future__ import annotations

import argparse
import sys
import time
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import DIRS, ROOT, Level, env_info, read_json, rel, write_json  # noqa: E402

SOLID_OBJECTS = {"lever", "reset", "chest", "checkpoint", "npc", "sign", "seal", "statue"}
MARKERS = {"S": "spawn", "E": "exit", "C": "checkpoint", "K": "key", "D": "door", "B": "block", "L": "lever", "P": "plate"}


class LevelError(Exception):
    pass


# ---------------------------------------------------------------- check
def check_level(lv: Level, schema_check: bool = True) -> list[str]:
    errs: list[str] = []
    d = lv.data
    if schema_check:
        try:
            import jsonschema
            schema = read_json(ROOT / "schemas/level.schema.json")
            jsonschema.Draft202012Validator(schema).validate(d)
        except ImportError:
            errs.append("jsonschema ausente (instale requirements.txt)")
        except Exception as e:  # jsonschema.ValidationError
            errs.append(f"schema: {getattr(e, 'message', e)}")
            return errs
    if len(lv.grid) != lv.h:
        errs.append(f"grid tem {len(lv.grid)} linhas, size_tiles.h={lv.h}")
    for i, row in enumerate(lv.grid):
        if len(row) != lv.w:
            errs.append(f"linha {i} tem {len(row)} colunas, size_tiles.w={lv.w}")
    if errs:
        return errs
    ids = [e["id"] for e in lv.entities]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        errs.append(f"ids duplicados: {sorted(dup)}")
    for e in lv.entities:
        if not lv.in_bounds(e["x"], e["y"]):
            errs.append(f"entidade fora da grade: {e['id']}")
            continue
        if e["type"] not in ("prop", "door", "root_gate", "bridge", "exit") and lv.static_solid(e["x"], e["y"]):
            errs.append(f"entidade {e['id']} ({e['type']}) sobre célula sólida {e['x']},{e['y']}")
    spawn = lv.by_id.get(d.get("spawn", ""))
    if not spawn or spawn["type"] != "spawn":
        errs.append("spawn ausente ou não é entidade type=spawn")
    sockets = d.get("sockets", {})
    exits = d.get("exits", [])
    if not exits and not sockets:
        errs.append("nenhuma saída (exits vazio e sem sockets)")
    for x in exits:
        ent = lv.by_id.get(x["id"])
        if not ent or ent["type"] != "exit":
            errs.append(f"saída {x['id']} sem entidade type=exit")
    # marcadores da grade coerentes com entidades
    legend = d.get("legend", {})
    pos = {(e["x"], e["y"]): e for e in lv.entities}
    for y, row in enumerate(lv.grid):
        for x, c in enumerate(row):
            if c in MARKERS and c in legend:
                ent = pos.get((x, y))
                if not ent or ent["type"] != MARKERS[c]:
                    errs.append(f"marcador '{c}' em {x},{y} sem entidade {MARKERS[c]}")
    # ligações: requisitos precisam de produtor
    produced = set()
    items = set()
    for e in lv.entities:
        p = e.get("params", {})
        if e["type"] in ("lever", "plate", "seal") and p.get("sets"):
            produced.add(p["sets"])
        if e["type"] == "chest" and p.get("item"):
            items.add(p["item"])
        if e["type"] == "key":
            items.add("key")
    clear = d.get("clear", {"type": "none"})
    if clear.get("type") == "flag":
        if clear.get("flag") not in produced:
            errs.append(f"clear.flag '{clear.get('flag')}' sem produtor")
        produced.add("room_clear")
    elif clear.get("type") == "enemies":
        if not lv.ents("enemy", "boss"):
            errs.append("clear=enemies sem inimigos")
        produced.add("room_clear")
    elif clear.get("type") == "boss":
        if not lv.ents("boss"):
            errs.append("clear=boss sem chefe")
        produced.add("room_clear")
    elif clear.get("type") == "none":
        produced.add("room_clear")
    external = set(d.get("external_flags", []))
    for e in lv.ents("door", "bridge"):
        p = e.get("params", {})
        req = p.get("requires")
        if req and req not in produced and req not in external:
            errs.append(f"{e['type']} {e['id']} requer '{req}' sem produtor na sala")
        if p.get("requires_item") and p["requires_item"] not in items and p["requires_item"] not in external:
            errs.append(f"{e['type']} {e['id']} requer item '{p['requires_item']}' inexistente")
    # spawn seguro
    if spawn:
        sx, sy = spawn["x"], spawn["y"]
        for e in lv.ents("enemy", "boss", "hazard"):
            dist = max(abs(e["x"] - sx), abs(e["y"] - sy))
            lim = 1 if e["type"] == "hazard" else int(e.get("params", {}).get("safe_radius", 4))
            if dist <= lim:
                errs.append(f"spawn perigoso: {e['type']} {e['id']} a {dist} tiles (mín {lim + 1})")
        if lv.is_water(sx, sy):
            errs.append("spawn sobre água")
    cam = d.get("camera", {})
    lim = cam.get("limits", [])
    if len(lim) == 4 and (lim[2] > lv.w * lv.data["tile_px"] + 64 or lim[3] > lv.h * lv.data["tile_px"] + 64):
        errs.append("camera.limits além do nível")
    return errs


# ---------------------------------------------------------------- solver model
class Model:
    """Modelo discreto da sala. Estado = (x, y, flags, blocos, itens)."""

    def __init__(self, lv: Level, assume_items: tuple[str, ...] = (), assume_flags: tuple[str, ...] = ()):
        self.lv = lv
        self.assume_items = tuple(sorted(assume_items))
        self.assume_flags = frozenset(assume_flags) | frozenset(lv.data.get("assume_flags", []))
        self.objs = {}
        for e in lv.entities:
            self.objs.setdefault((e["x"], e["y"]), []).append(e)
        self.block_init = tuple(sorted((e["x"], e["y"]) for e in lv.ents("block")))
        self.clear = lv.data.get("clear", {"type": "none"})
        self.bridge_cells: dict[tuple[int, int], str] = {}
        for b in lv.ents("bridge"):
            p = b.get("params", {})
            for c in p.get("cells", [[b["x"], b["y"]]]):
                self.bridge_cells[(c[0], c[1])] = p.get("requires", "")
        self.hazards = {(e["x"], e["y"]) for e in lv.ents("hazard")}

    def flags_with_clear(self, flags: frozenset) -> frozenset:
        t = self.clear.get("type")
        if t == "flag" and self.clear.get("flag") in flags:
            return flags | {"room_clear"}
        if t == "none":
            return flags | {"room_clear"}
        return flags

    def door_open(self, e: dict, flags: frozenset) -> bool:
        p = e.get("params", {})
        if p.get("open"):
            return True
        if f"door:{e['id']}" in flags:
            return True
        req = p.get("requires")
        if req and not p.get("requires_item"):
            return req in flags or req in self.assume_flags
        return False

    def passable(self, x: int, y: int, flags: frozenset, blocks: tuple) -> bool:
        lv = self.lv
        if not lv.in_bounds(x, y) or lv.static_solid(x, y):
            return False
        if lv.is_water(x, y):
            req = self.bridge_cells.get((x, y))
            if req is None or (req and req not in flags and req not in self.assume_flags):
                return False
        if (x, y) in self.hazards:
            return False
        if (x, y) in blocks:
            return False
        for e in self.objs.get((x, y), []):
            t = e["type"]
            if t in SOLID_OBJECTS:
                return False
            if t == "door" and not self.door_open(e, flags):
                return False
            if t == "root_gate" and f"gate:{e['id']}" not in flags:
                return False
            if t == "prop" and e.get("params", {}).get("solid"):
                return False
        return True

    def apply_plates(self, x: int, y: int, flags: set, blocks: tuple) -> None:
        for (bx, by) in list(blocks) + [(x, y)]:
            for e in self.objs.get((bx, by), []):
                if e["type"] == "plate":
                    by_ = e.get("params", {}).get("by", "block")
                    if (bx, by) in blocks or by_ == "any":
                        flags.add(e["params"]["sets"])

    def successors(self, st):
        x, y, flags, blocks, items = st
        out = []
        for dname, (dx, dy) in DIRS.items():
            nx, ny = x + dx, y + dy
            if (nx, ny) in blocks:
                bx, by = nx + dx, ny + dy
                if self.passable(bx, by, flags, blocks) and not self.lv.is_water(bx, by):
                    nb = tuple(sorted([b for b in blocks if b != (nx, ny)] + [(bx, by)]))
                    nf = set(flags)
                    self.apply_plates(nx, ny, nf, nb)
                    out.append((f"push_{dname}", (nx, ny, self.flags_with_clear(frozenset(nf)), nb, items)))
                continue
            if self.passable(nx, ny, flags, blocks):
                nf = set(flags)
                nit = list(items)
                for e in self.objs.get((nx, ny), []):
                    if e["type"] == "key" and f"picked:{e['id']}" not in flags:
                        nf.add(f"picked:{e['id']}")
                        nit.append("key")
                self.apply_plates(nx, ny, nf, blocks)
                out.append((f"move_{dname}", (nx, ny, self.flags_with_clear(frozenset(nf)), blocks, tuple(sorted(nit)))))
        # interações com vizinhos
        for dname, (dx, dy) in DIRS.items():
            for e in self.objs.get((x + dx, y + dy), []):
                t, p = e["type"], e.get("params", {})
                nf = set(flags)
                nit = list(items)
                nb = blocks
                if t == "lever" and p.get("sets"):
                    if p.get("toggle"):
                        nf ^= {p["sets"]}
                    else:
                        nf.add(p["sets"])
                elif t == "seal" and p.get("sets"):
                    nf.add(p["sets"])
                elif t == "reset":
                    nb = self.block_init
                    for pl in self.lv.ents("plate"):
                        if not pl.get("params", {}).get("latch", True):
                            nf.discard(pl["params"]["sets"])
                elif t == "chest" and f"opened:{e['id']}" not in flags:
                    nf.add(f"opened:{e['id']}")
                    if p.get("item"):
                        nit.append(p["item"])
                elif t == "checkpoint":
                    nf.add(f"cp:{e['id']}")
                elif t == "door" and p.get("requires_item") and f"door:{e['id']}" not in flags:
                    it = p["requires_item"]
                    if it in nit:
                        nit.remove(it)
                        nf.add(f"door:{e['id']}")
                    elif it in self.assume_items:
                        nf.add(f"door:{e['id']}")
                    else:
                        continue
                elif t == "root_gate" and f"gate:{e['id']}" not in flags:
                    if p.get("requires_item", "insignia") in self.assume_items or p.get("requires_item", "insignia") in nit:
                        nf.add(f"gate:{e['id']}")
                    else:
                        continue
                else:
                    continue
                ns = (x, y, self.flags_with_clear(frozenset(nf)), nb, tuple(sorted(nit)))
                if ns != st:
                    out.append((f"interact_{dname}:{e['id']}", ns))
        # combate: suposição registrada (validar em engine)
        if self.clear.get("type") in ("enemies", "boss") and "room_clear" not in flags:
            out.append(("assume_defeat_enemies", (x, y, flags | {"room_clear"}, blocks, items)))
        if self.lv.data.get("reset_on_reenter") and blocks != self.block_init:
            sp = self.lv.by_id[self.lv.data["spawn"]]
            if (x, y) == (sp["x"], sp["y"]):
                out.append(("leave_and_reenter", (x, y, flags, self.block_init, items)))
        return out


def solve(lv: Level, budget_s: float = 60.0, start=None, goal_cells=None, need_clear: bool = False,
          goal_flags: tuple[str, ...] = (), assume_items=(), assume_flags=(), check_dead: bool = True) -> dict:
    m = Model(lv, tuple(assume_items), tuple(assume_flags))
    if start is None:
        sp = lv.by_id[lv.data["spawn"]]
        start = (sp["x"], sp["y"])
    if goal_cells is None:
        goal_cells = {(lv.by_id[x["id"]]["x"], lv.by_id[x["id"]]["y"]) for x in lv.data.get("exits", []) if x["id"] in lv.by_id}
    goal_cells = set(goal_cells)
    f0 = set()
    m.apply_plates(start[0], start[1], f0, m.block_init)
    s0 = (start[0], start[1], m.flags_with_clear(frozenset(f0)), m.block_init, m.assume_items)

    def is_goal(st):
        if (st[0], st[1]) not in goal_cells:
            return False
        if need_clear and "room_clear" not in st[2]:
            return False
        return all(g in st[2] for g in goal_flags)

    t0 = time.monotonic()
    idx = {s0: 0}
    states = [s0]
    parent = {0: (None, None)}
    edges: list[list[int]] = [[]]
    q = deque([0])
    goals = []
    assumptions = set()
    inconclusive = False
    while q:
        if time.monotonic() - t0 > budget_s:
            inconclusive = True
            break
        i = q.popleft()
        st = states[i]
        if is_goal(st):
            goals.append(i)
        for act, ns in m.successors(st):
            j = idx.get(ns)
            if j is None:
                j = len(states)
                idx[ns] = j
                states.append(ns)
                edges.append([])
                parent[j] = (i, act)
                q.append(j)
            edges[i].append(j)
    res = {"level": lv.id, "states": len(states), "elapsed_s": round(time.monotonic() - t0, 3)}
    if inconclusive:
        res.update(status="INCONCLUSIVE", reason=f"orçamento {budget_s}s estourado")
        return res
    if not goals:
        res.update(status="FAIL", reason="objetivo inalcançável a partir do spawn")
        return res
    g = goals[0]
    route = []
    while parent[g][0] is not None:
        p, act = parent[g]
        route.append(act)
        if act.startswith("assume"):
            assumptions.add("combate vencível (validar por replay em engine)")
        g = p
    route.reverse()
    res.update(status="PASS", route=route, route_len=len(route), assumptions=sorted(assumptions))
    if check_dead:
        rev: list[list[int]] = [[] for _ in states]
        for i, outs in enumerate(edges):
            for j in outs:
                rev[j].append(i)
        good = set(goals)
        dq = deque(goals)
        while dq:
            j = dq.popleft()
            for i in rev[j]:
                if i not in good:
                    good.add(i)
                    dq.append(i)
        dead = [i for i in range(len(states)) if i not in good]
        if dead:
            st = states[dead[0]]
            res.update(status="FAIL", reason="softlock: estado alcançável sem rota ao objetivo",
                       dead_states=len(dead), example_dead={"pos": [st[0], st[1]], "flags": sorted(st[2]), "blocks": [list(b) for b in st[3]]})
    return res


def solve_level(lv: Level, budget: float, assume_items=(), assume_flags=()) -> dict:
    """Resolve nível; com sockets, testa todos os pares entrada->saída e retorno."""
    sockets = lv.data.get("sockets")
    if not sockets:
        return solve(lv, budget, assume_items=assume_items, assume_flags=assume_flags)
    results = []
    status = "PASS"
    per = max(1.0, budget / max(1, len(sockets) ** 2))
    for a, ca in sockets.items():
        for b, cb in sockets.items():
            if a == b:
                continue
            need = lv.data.get("clear", {}).get("type", "none") != "none"
            r = solve(lv, per, start=tuple(ca), goal_cells={tuple(cb)}, need_clear=need,
                      assume_items=assume_items, assume_flags=assume_flags)
            back = solve(lv, per, start=tuple(cb), goal_cells={tuple(ca)}, assume_items=assume_items,
                         assume_flags=tuple(assume_flags) + ("room_clear",), check_dead=False)
            item = {"entry": a, "exit": b, "status": r["status"], "return": back["status"], "route_len": r.get("route_len")}
            if r["status"] != "PASS":
                item["reason"] = r.get("reason")
            results.append(item)
            for s in (r["status"], back["status"]):
                if s == "INCONCLUSIVE" and status == "PASS":
                    status = "INCONCLUSIVE"
                elif s == "FAIL":
                    status = "FAIL"
    goal = lv.data.get("goal")  # salas sem saída extra (ex.: segredo) exigem flag e retorno
    if goal:
        sk = next(iter(sockets.values()))
        r = solve(lv, budget / 2, start=tuple(sk), goal_cells={tuple(sk)}, goal_flags=tuple(goal.get("flags", [])),
                  assume_items=assume_items, assume_flags=assume_flags)
        results.append({"entry": "any", "exit": "goal+return", "status": r["status"], "reason": r.get("reason")})
        if r["status"] != "PASS":
            status = r["status"] if status == "PASS" else status
    return {"level": lv.id, "status": status, "pairs": results}


# ---------------------------------------------------------------- preview
COLORS = {"#": (60, 55, 62), "T": (43, 74, 68), "R": (110, 104, 96), "W": (94, 84, 75), "H": (196, 93, 67),
          "~": (66, 185, 190), ".": (200, 190, 160)}
ENT_COL = {"spawn": (112, 228, 216), "exit": (239, 193, 90), "door": (152, 93, 56), "lever": (112, 228, 216),
           "plate": (239, 193, 90), "block": (163, 148, 136), "chest": (239, 193, 90), "enemy": (229, 60, 157),
           "boss": (121, 51, 95), "checkpoint": (112, 228, 216), "npc": (53, 107, 88), "hazard": (229, 60, 157),
           "bridge": (152, 93, 56), "root_gate": (121, 51, 95), "key": (239, 193, 90), "seal": (112, 228, 216),
           "reset": (76, 88, 96), "prop": (122, 78, 58), "sign": (152, 93, 56)}


def preview(lv: Level, out: Path, route: list[str] | None = None, scale: int = 16) -> None:
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (lv.w * scale, lv.h * scale), (0, 0, 0))
    dr = ImageDraw.Draw(img)
    for y, row in enumerate(lv.grid):
        for x, c in enumerate(row):
            col = COLORS.get(c, COLORS["."])
            dr.rectangle([x * scale, y * scale, (x + 1) * scale - 1, (y + 1) * scale - 1], fill=col)
    for e in lv.entities:
        col = ENT_COL.get(e["type"], (255, 255, 255))
        x, y = e["x"] * scale, e["y"] * scale
        pad = max(1, scale // 6)
        if e["type"] in ("enemy", "boss"):
            dr.ellipse([x + pad, y + pad, x + scale - pad, y + scale - pad], fill=col, outline=(48, 42, 50))
        else:
            dr.rectangle([x + pad, y + pad, x + scale - pad, y + scale - pad], fill=col, outline=(48, 42, 50))
    for side, c in lv.data.get("sockets", {}).items():
        dr.rectangle([c[0] * scale, c[1] * scale, (c[0] + 1) * scale - 1, (c[1] + 1) * scale - 1], outline=(112, 228, 216), width=2)
    if route:
        sp = lv.by_id[lv.data["spawn"]]
        x, y = sp["x"], sp["y"]
        pts = [(x, y)]
        for a in route:
            if a.startswith(("move_", "push_")):
                dx, dy = DIRS[a.split("_")[1][0]]
                x, y = x + dx, y + dy
                pts.append((x, y))
        dr.line([(px * scale + scale // 2, py * scale + scale // 2) for px, py in pts], fill=(255, 255, 255), width=max(1, scale // 5))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)


# ---------------------------------------------------------------- replay
def replay(lv: Level, route: list[str], assume_items=()) -> dict:
    m = Model(lv, tuple(assume_items))
    sp = lv.by_id[lv.data["spawn"]]
    f0 = set()
    m.apply_plates(sp["x"], sp["y"], f0, m.block_init)
    st = (sp["x"], sp["y"], m.flags_with_clear(frozenset(f0)), m.block_init, m.assume_items)
    for k, act in enumerate(route):
        nxt = dict(m.successors(st))
        if act not in nxt:
            return {"status": "FAIL", "step": k, "action": act, "reason": "ação impossível no estado"}
        st = nxt[act]
    goals = {(lv.by_id[x["id"]]["x"], lv.by_id[x["id"]]["y"]) for x in lv.data.get("exits", [])}
    ok = (st[0], st[1]) in goals
    return {"status": "PASS" if ok else "FAIL", "steps": len(route), "final": [st[0], st[1]], "flags": sorted(st[2])}


def redundancy(levels: list[Level], threshold: float = 0.9) -> list[dict]:
    pairs = []
    for i in range(len(levels)):
        for j in range(i + 1, len(levels)):
            a, b = levels[i], levels[j]
            if a.data["function"] != b.data["function"] or (a.w, a.h) != (b.w, b.h):
                continue
            sa = {(x, y) for y in range(a.h) for x in range(a.w) if a.static_solid(x, y)}
            sb = {(x, y) for y in range(b.h) for x in range(b.w) if b.static_solid(x, y)}
            jac = len(sa & sb) / max(1, len(sa | sb))
            ta = sorted(e["type"] for e in a.entities)
            tb = sorted(e["type"] for e in b.entities)
            if jac >= threshold and ta == tb:
                pairs.append({"a": a.id, "b": b.id, "jaccard_solid": round(jac, 3)})
    return pairs


# ---------------------------------------------------------------- CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="level_lab", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("levels", nargs="+")
    s = sub.add_parser("solve"); s.add_argument("level"); s.add_argument("--profile", default="data/mechanics_profile.json")
    s.add_argument("--mode", default="topdown", choices=["topdown"]); s.add_argument("--budget", type=float, default=60.0)
    s.add_argument("--out"); s.add_argument("--assume-items", nargs="*", default=[]); s.add_argument("--assume-flags", nargs="*", default=[])
    p = sub.add_parser("preview"); p.add_argument("level"); p.add_argument("--out", required=True)
    p.add_argument("--route"); p.add_argument("--scale", type=int, default=16)
    r = sub.add_parser("replay"); r.add_argument("level"); r.add_argument("route")
    ra = sub.add_parser("replay-all"); ra.add_argument("--dir", default="tests/routes")
    rd = sub.add_parser("redundancy"); rd.add_argument("levels", nargs="+"); rd.add_argument("--threshold", type=float, default=0.9)
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        if a.cmd == "check":
            bad = 0
            for path in a.levels:
                lv = Level.load(path)
                errs = check_level(lv)
                if errs:
                    bad += 1
                    print(f"FAIL {lv.id} ({rel(path)}):\n  - " + "\n  - ".join(errs))
                else:
                    print(f"PASS {lv.id} ({rel(path)})")
            return 1 if bad else 0
        if a.cmd == "solve":
            lv = Level.load(a.level)
            errs = check_level(lv)
            if errs:
                print("FAIL check:\n  - " + "\n  - ".join(errs))
                return 1
            prof = read_json(ROOT / a.profile) if a.profile and (ROOT / a.profile).exists() else {}
            res = solve_level(lv, a.budget, assume_items=a.assume_items, assume_flags=a.assume_flags)
            res.update(env=env_info(), profile=a.profile, profile_source=prof.get("fields", {}).get("speed", {}).get("source"), mode=a.mode)
            if a.out:
                write_json(ROOT / a.out if not Path(a.out).is_absolute() else a.out, res)
            msg = res.get("reason") or ""
            print(f"{res['status']} {lv.id} states={res.get('states', '-')} route_len={res.get('route_len', '-')} {msg}".rstrip())
            if res.get("pairs"):
                for it in res["pairs"]:
                    print(f"  {it['entry']}->{it['exit']}: {it['status']} return={it.get('return', '-')} {it.get('reason') or ''}".rstrip())
            return 0 if res["status"] == "PASS" else 1
        if a.cmd == "preview":
            lv = Level.load(a.level)
            route = None
            if a.route:
                route = read_json(a.route).get("route")
            preview(lv, Path(a.out), route, a.scale)
            print(f"PASS preview {a.out}")
            return 0
        if a.cmd == "replay":
            lv = Level.load(a.level)
            rd = read_json(a.route)
            res = replay(lv, rd["route"], rd.get("assume_items", []))
            print(f"{res['status']} replay {lv.id} {res}")
            return 0 if res["status"] == "PASS" else 1
        if a.cmd == "replay-all":
            files = sorted(Path(ROOT / a.dir).glob("*.route.json"))
            bad = 0
            for f in files:
                rd = read_json(f)
                lv = Level.load(ROOT / rd["level"])
                res = replay(lv, rd["route"], rd.get("assume_items", []))
                bad += res["status"] != "PASS"
                print(f"{res['status']} {f.name}")
            print(f"{'PASS' if not bad else 'FAIL'}: {len(files) - bad}/{len(files)} rotas")
            return 1 if bad else 0
        if a.cmd == "redundancy":
            lvls = [Level.load(p) for p in a.levels]
            pairs = redundancy(lvls, a.threshold)
            for pr in pairs:
                print(f"REDUNDANT {pr}")
            print(f"{'FAIL' if pairs else 'PASS'}: {len(pairs)} pares redundantes em {len(lvls)} níveis")
            return 1 if pairs else 0
    except (KeyError, ValueError, FileNotFoundError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
