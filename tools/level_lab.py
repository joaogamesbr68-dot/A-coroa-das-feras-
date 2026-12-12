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
def schema_errors(d) -> list[str]:
    try:
        import jsonschema
    except ImportError:
        return ["jsonschema ausente (instale requirements.txt)"]
    v = jsonschema.Draft202012Validator(read_json(ROOT / "schemas/level.schema.json"))
    return [f"schema: {'/'.join(str(x) for x in e.path) or '(raiz)'}: {e.message}" for e in v.iter_errors(d)]


def load_checked(path) -> tuple[Level | None, list[str]]:
    """Carrega validando o schema ANTES de construir o Level (nível malformado = FAIL, não erro de uso)."""
    d = read_json(path)
    errs = schema_errors(d)
    if errs:
        return None, errs
    return Level(d, rel(path)), []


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
        for c in e.get("params", {}).get("cells", []):
            if not lv.in_bounds(int(c[0]), int(c[1])):
                errs.append(f"célula fora da grade em {e['id']}.cells: {c}")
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
    for e in lv.ents("door", "bridge", "exit", "portal"):
        p = e.get("params", {})
        req = p.get("requires")
        # flags globais '@nome' são produzidas em outra área (validadas pelo world_validator)
        if req and req not in produced and req not in external and not str(req).startswith("@"):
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
GATE_TYPES = ("door", "root_gate", "exit", "portal")


def entity_cells(e: dict) -> list[tuple[int, int]]:
    """Células ocupadas: âncora + params.cells (portas, portões de raiz, saídas, portais) — igual ao engine."""
    out = [(e["x"], e["y"])]
    if e["type"] in GATE_TYPES:
        for c in e.get("params", {}).get("cells", []):
            t = (int(c[0]), int(c[1]))
            if t not in out:
                out.append(t)
    return out


class Model:
    """Modelo discreto da sala, com a semântica do engine (world_object.gd / world.gd).

    Estado concreto = (x, y, flags, blocos, itens). Flags persistentes ficam no estado; flags de placas
    sem trava (latch:false) são DINÂMICAS: valem só enquanto bloco (ou jogador, se by=any) ocupa a placa.
    room_clear é persistente (o engine trava a sala limpa)."""

    def __init__(self, lv: Level, assume_items: tuple[str, ...] = (), assume_flags: tuple[str, ...] = ()):
        self.lv = lv
        self.assume_items = tuple(sorted(assume_items))
        self.assume_flags = frozenset(assume_flags) | frozenset(lv.data.get("assume_flags", []))
        self.objs: dict[tuple[int, int], list[dict]] = {}
        for e in lv.entities:
            for c in entity_cells(e):
                self.objs.setdefault(c, []).append(e)
        self.block_init = tuple(sorted((e["x"], e["y"]) for e in lv.ents("block")))
        self.clear = lv.data.get("clear", {"type": "none"})
        self.bridge_cells: dict[tuple[int, int], str] = {}
        for b in lv.ents("bridge"):
            p = b.get("params", {})
            for c in p.get("cells", [[b["x"], b["y"]]]):
                self.bridge_cells[(c[0], c[1])] = p.get("requires", "")
        self.hazards = {(e["x"], e["y"]) for e in lv.ents("hazard")}
        # placas: (célula, flag, by, latch)
        self.plates = [((e["x"], e["y"]), e["params"].get("sets", ""), e["params"].get("by", "block"),
                        bool(e["params"].get("latch", True))) for e in lv.ents("plate") if e.get("params", {}).get("sets")]
        self.enemies = lv.ents("enemy", "boss")
        self.interactables = [e for e in lv.entities if e["type"] in INTERACTABLE]
        # passabilidade estática (independe de flags/blocos) + células dinâmicas reavaliadas por estado
        dyn = set(self.bridge_cells)
        for e in lv.entities:
            if e["type"] in ("door", "root_gate"):
                dyn |= set(entity_cells(e))
        dyn |= {(e["x"], e["y"]) for e in lv.ents("key")} | {c for c, s_, by, latch in self.plates}
        self._dynamic_cells = sorted(c for c in dyn if lv.in_bounds(*c))
        self._static_ok = bytearray(lv.w * lv.h)
        none = frozenset()
        for y in range(lv.h):
            for x in range(lv.w):
                if (x, y) not in dyn and self.passable(x, y, none, ()):
                    self._static_ok[y * lv.w + x] = 1
        self._event_candidates = sorted({(e["x"], e["y"]) for e in lv.ents("key")} |
                                        {c for c, s_, by, latch in self.plates if by == "any"})
        from collections import OrderedDict
        self._region_cache: OrderedDict = OrderedDict()

    # ---- flags
    def has(self, f: str, eff: frozenset) -> bool:
        return f == "" or f in eff or f in self.assume_flags

    def eff(self, flags: frozenset, pos, blocks: tuple) -> frozenset:
        dyn = [s for c, s, by, latch in self.plates if not latch and (c in blocks or (by == "any" and c == pos))]
        return flags | frozenset(dyn) if dyn else flags

    def settle(self, pos, flags, blocks: tuple) -> frozenset:
        nf = set(flags)
        for c, s, by, latch in self.plates:
            if latch and (c in blocks or (by == "any" and c == pos)):
                nf.add(s)
        e = self.eff(frozenset(nf), pos, blocks)
        t = self.clear.get("type")
        if t == "none" or (t == "flag" and self.has(self.clear.get("flag", ""), e)):
            nf.add("room_clear")
        return frozenset(nf)

    # ---- passagem
    def door_open(self, e: dict, eff: frozenset) -> bool:
        p = e.get("params", {})
        if p.get("open") or f"door:{e['id']}" in eff:
            return True
        req = p.get("requires")
        if req and not p.get("requires_item"):
            return self.has(req, eff)
        return False

    def passable(self, x: int, y: int, eff: frozenset, blocks: tuple) -> bool:
        lv = self.lv
        if not lv.in_bounds(x, y) or lv.static_solid(x, y):
            return False
        if lv.is_water(x, y):
            req = self.bridge_cells.get((x, y))
            if req is None or not self.has(req, eff):
                return False
        if (x, y) in self.hazards:  # conservador: espinho = parede (timing validado em engine)
            return False
        if (x, y) in blocks:
            return False
        for e in self.objs.get((x, y), []):
            t = e["type"]
            if t in SOLID_OBJECTS:
                return False
            if t == "door" and not self.door_open(e, eff):
                return False
            if t == "root_gate" and f"gate:{e['id']}" not in eff:
                return False
            if t == "prop" and e.get("params", {}).get("solid"):
                return False
        return True

    def is_event(self, c, flags: frozenset) -> bool:
        """Células cuja entrada muda o estado: chave não pega, placa by=any (sem trava, ou ainda não travada)."""
        for e in self.objs.get(c, []):
            if e["type"] == "key" and f"picked:{e['id']}" not in flags:
                return True
        for pc, s, by, latch in self.plates:
            if pc == c and by == "any" and (not latch or s not in flags):
                return True
        return False

    def event_cells(self, flags: frozenset) -> list:
        return [c for c in self._event_candidates if self.is_event(c, flags)]

    # ---- passo concreto (fonte única de verdade; usado pelo replay e para verificar a rota do solver)
    def enter(self, pos, flags, blocks, items):
        nf = set(flags)
        nit = list(items)
        for e in self.objs.get(pos, []):
            if e["type"] == "key" and f"picked:{e['id']}" not in nf:
                nf.add(f"picked:{e['id']}")
                nit.append("key")
        return self.settle(pos, frozenset(nf), blocks), tuple(sorted(nit))

    def step(self, st, act: str):
        x, y, flags, blocks, items = st
        eff = self.eff(flags, (x, y), blocks)
        if act.startswith(("move_", "push_")):
            dx, dy = DIRS[act.split("_", 1)[1]]
            nx, ny = x + dx, y + dy
            if (nx, ny) in blocks:
                if not act.startswith("push_"):
                    return None
                bx, by = nx + dx, ny + dy
                if not self.passable(bx, by, eff, blocks) or self.lv.is_water(bx, by):
                    return None
                nb = tuple(sorted([b for b in blocks if b != (nx, ny)] + [(bx, by)]))
                nf, nit = self.enter((nx, ny), flags, nb, items)
                return (nx, ny, nf, nb, nit)
            if act.startswith("push_") or not self.passable(nx, ny, eff, blocks):
                return None
            nf, nit = self.enter((nx, ny), flags, blocks, items)
            return (nx, ny, nf, blocks, nit)
        if act.startswith("interact_"):
            dname, eid = act[len("interact_"):].split(":", 1)
            dx, dy = DIRS[dname]
            ents = [e for e in self.objs.get((x + dx, y + dy), []) if e["id"] == eid]
            if not ents:
                return None
            r = self.interact(ents[0], st, eff)
            return r
        if act == "assume_defeat_enemies":
            if not self.can_assume_combat(st):
                return None
            return (x, y, self.settle((x, y), flags | {"room_clear"}, blocks), blocks, items)
        if act == "leave_and_reenter":
            sp = self.lv.by_id[self.lv.data["spawn"]]
            if not self.lv.data.get("reset_on_reenter") or (x, y) != (sp["x"], sp["y"]) or blocks == self.block_init:
                return None
            return (x, y, self.settle((x, y), flags, self.block_init), self.block_init, items)
        return None

    def interact(self, e: dict, st, eff):
        x, y, flags, blocks, items = st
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
            for c, s, by, latch in self.plates:
                if not latch:
                    nf.discard(s)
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
                return None
        elif t == "root_gate" and f"gate:{e['id']}" not in flags:
            need = p.get("requires_item", "insignia")
            if need in self.assume_items or need in nit:
                nf.add(f"gate:{e['id']}")
            else:
                return None
        else:
            return None
        ns = (x, y, self.settle((x, y), frozenset(nf), nb), nb, tuple(sorted(nit)))
        return ns if ns != st else None

    # ---- região livre do jogador (normalização de estado: posição dentro da região é irrelevante)
    def labels(self, flags: frozenset, blocks: tuple):
        """(rótulos, representantes): componente conexa por célula (0 = não andável ou célula de evento);
        representante = menor índice linha-a-linha da componente. Cache LRU limitado."""
        key = (flags, blocks)
        hit = self._region_cache.get(key)
        if hit is not None:
            self._region_cache.move_to_end(key)
            return hit
        from array import array
        w, h = self.lv.w, self.lv.h
        eff = self.eff(flags, None, blocks)
        ok = bytearray(self._static_ok)
        for c in self._dynamic_cells:  # portas, portões, pontes, células de evento
            ok[c[1] * w + c[0]] = 1 if (self.passable(c[0], c[1], eff, blocks) and not self.is_event(c, flags)) else 0
        for bx, by in blocks:
            ok[by * w + bx] = 0
        lab = array("i", bytes(4 * w * h))
        reps = [None]
        for i in range(w * h):
            if ok[i] and not lab[i]:
                cur = len(reps)
                reps.append((i % w, i // w))
                lab[i] = cur
                st = [i]
                while st:
                    j = st.pop()
                    jx, jy = j % w, j // w
                    for nx, ny in ((jx + 1, jy), (jx - 1, jy), (jx, jy + 1), (jx, jy - 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            k = ny * w + nx
                            if ok[k] and not lab[k]:
                                lab[k] = cur
                                st.append(k)
        hit = (lab, reps)
        self._region_cache[key] = hit
        if len(self._region_cache) > 4096:
            self._region_cache.popitem(last=False)
        return hit

    def label_at(self, pos, flags, blocks) -> int:
        if not self.lv.in_bounds(*pos):
            return 0
        return self.labels(flags, blocks)[0][pos[1] * self.lv.w + pos[0]]

    def region(self, pos, flags: frozenset, blocks: tuple) -> frozenset:
        lab, _ = self.labels(flags, blocks)
        L = self.label_at(pos, flags, blocks)
        if not L:
            return frozenset({pos})
        w = self.lv.w
        return frozenset((i % w, i // w) for i in range(len(lab)) if lab[i] == L)

    def is_flyer(self, e: dict) -> bool:
        if e.get("params", {}).get("flyer"):
            return True
        kind = e.get("params", {}).get("kind")
        spec = ROOT / "data" / "enemies" / f"{kind}.json"
        if kind and spec.is_file():
            try:
                return read_json(spec).get("movement") == "flyer"
            except (OSError, ValueError):
                return False
        return False

    def air_passable(self, x: int, y: int, eff: frozenset, blocks: tuple) -> bool:
        lv = self.lv
        if not lv.in_bounds(x, y) or lv.static_solid(x, y) or (x, y) in blocks:
            return False
        for e in self.objs.get((x, y), []):
            t = e["type"]
            if t in SOLID_OBJECTS:
                return False
            if t == "door" and not self.door_open(e, eff):
                return False
            if t == "root_gate" and f"gate:{e['id']}" not in eff:
                return False
            if t == "prop" and e.get("params", {}).get("solid"):
                return False
        return True

    def flyer_reaches(self, e: dict, near: set, eff: frozenset, blocks: tuple) -> bool:
        start = (e["x"], e["y"])
        if start in near:
            return True
        seen = {start}
        stack = [start]
        while stack:
            cx, cy = stack.pop()
            for dx, dy in DIRS.values():
                n = (cx + dx, cy + dy)
                if n in seen or not self.air_passable(n[0], n[1], eff, blocks):
                    continue
                if n in near:
                    return True
                seen.add(n)
                stack.append(n)
        return False

    def can_assume_combat(self, st) -> bool:
        """Combate só pode ser suposto se TODOS os inimigos são alcançáveis: andantes na região do
        jogador (ou vizinhos a ela); voadores (params.flyer) vêm até o jogador."""
        x, y, flags, blocks, items = st
        if self.clear.get("type") not in ("enemies", "boss") or "room_clear" in flags:
            return False
        if not self.enemies:
            return False
        reg = self.region((x, y), flags, blocks) if not self.is_event((x, y), flags) else frozenset({(x, y)})
        near = set(reg)
        for cx, cy in reg:
            for dx, dy in DIRS.values():
                near.add((cx + dx, cy + dy))
        eff_now = None
        for e in self.enemies:
            if self.is_flyer(e):
                # G1c (D5): voador atravessa água e espinhos, mas não paredes nem objetos sólidos;
                # só é alcançável se o espaço aéreo dele encosta na região do jogador.
                if eff_now is None:
                    eff_now = self.eff(flags, (x, y), blocks)
                if not self.flyer_reaches(e, near, eff_now, blocks):
                    return False
                continue
            if (e["x"], e["y"]) not in near:
                # o inimigo pode estar numa região conectada à do jogador por chão livre (ele persegue)
                eff = self.eff(flags, (x, y), blocks)
                if not self.passable(e["x"], e["y"], eff, blocks):
                    return False
                er = self.region((e["x"], e["y"]), flags, blocks)
                if not (er & near):
                    return False
        return True


def _norm(m: Model, st):
    """Chave canônica: ('R', representante da região, ...) ou ('P', posição, ...) se em célula de evento."""
    x, y, flags, blocks, items = st
    if m.is_event((x, y), flags):
        return ("P", (x, y), flags, blocks, items)
    L = m.label_at((x, y), flags, blocks)
    if not L:
        return ("P", (x, y), flags, blocks, items)
    return ("R", m.labels(flags, blocks)[1][L], flags, blocks, items)


def _cells_of(m: Model, key) -> frozenset:
    kind, rep, flags, blocks, items = key
    if kind == "P":
        return frozenset({rep})
    return m.region(rep, flags, blocks)


INTERACTABLE = {"lever", "seal", "reset", "chest", "checkpoint", "door", "root_gate"}


def _macro_successors(m: Model, key):
    """Transições macro em O(objetos): (célula concreta de origem, ação concreta, estado concreto resultante)."""
    kind, rep, flags, blocks, items = key
    if kind == "P":
        inreg = lambda c: c == rep  # noqa: E731
        L = 0
    else:
        L = m.label_at(rep, flags, blocks)
        inreg = lambda c: m.label_at(c, flags, blocks) == L  # noqa: E731
    out = []
    seen = set()

    def add(c, act):
        ns = m.step((c[0], c[1], flags, blocks, items), act)
        if ns is None:
            return
        k = (act, ns[0], ns[1], ns[2], ns[3], ns[4])
        if k in seen:
            return
        seen.add(k)
        out.append((c, act, ns))

    # 1) estado fixo (célula de evento): todo passo/empurrão/interação a partir dela
    if kind == "P":
        for dname, (dx, dy) in DIRS.items():
            n = (rep[0] + dx, rep[1] + dy)
            add(rep, f"push_{dname}" if n in blocks else f"move_{dname}")
    # 2) empurrões: jogador atrás de cada bloco
    for bx, by in blocks:
        for dname, (dx, dy) in DIRS.items():
            c = (bx - dx, by - dy)
            if kind == "R" and inreg(c):
                add(c, f"push_{dname}")
    # 3) entrar em células de evento vizinhas à região
    if kind == "R":
        for ev in m.event_cells(flags):
            for dname, (dx, dy) in DIRS.items():
                c = (ev[0] - dx, ev[1] - dy)
                if inreg(c):
                    add(c, f"move_{dname}")
    # 4) interações com objetos vizinhos
    for e in m.interactables:
        for cell in entity_cells(e):
            for dname, (dx, dy) in DIRS.items():
                c = (cell[0] - dx, cell[1] - dy)
                if inreg(c):
                    add(c, f"interact_{dname}:{e['id']}")
    # 5) combate suposto (com guarda) e reentrada que reinicia blocos
    add(rep, "assume_defeat_enemies")
    sp = m.lv.by_id[m.lv.data["spawn"]]
    spc = (sp["x"], sp["y"])
    if inreg(spc):
        add(spc, "leave_and_reenter")
    return out


def _path_in(m: Model, key, a, b) -> list[str] | None:
    """Rota de movimentos dentro da região do estado (a -> b)."""
    if a == b:
        return []
    cells = _cells_of(m, key)
    prev = {a: None}
    dq = deque([a])
    while dq:
        c = dq.popleft()
        if c == b:
            break
        for dname, (dx, dy) in DIRS.items():
            n = (c[0] + dx, c[1] + dy)
            if n in cells and n not in prev:
                prev[n] = (c, dname)
                dq.append(n)
    if b not in prev:
        return None
    out = []
    c = b
    while prev[c] is not None:
        p, dname = prev[c]
        out.append(f"move_{dname}")
        c = p
    return out[::-1]


def _exit_goals(lv: Level) -> dict:
    """célula -> requisito (flag, exige sala limpa)."""
    goals = {}
    ids = {x["id"] for x in lv.data.get("exits", [])}
    for e in lv.entities:
        if e["type"] in ("exit", "portal") and (e["id"] in ids or e["type"] == "portal"):
            req = e.get("params", {}).get("requires", "")
            for c in entity_cells(e):
                goals[c] = (req, e["type"] == "portal")
    return goals


def _adjacent_goal(m: Model, c, rep, kind, L, flags, blocks) -> bool:
    """Objetivo numa célula de evento (fora dos rótulos) conta se for alcançável num passo a partir da região."""
    if m.label_at(c, flags, blocks) != 0 or not m.is_event(c, flags):
        return False
    for dx, dy in DIRS.values():
        n = (c[0] - dx, c[1] - dy)
        if (kind == "P" and n == rep) or (kind == "R" and m.label_at(n, flags, blocks) == L):
            return True
    return False


def solve(lv: Level, budget_s: float = 60.0, start=None, goal_cells=None, need_clear: bool = False,
          goal_flags: tuple[str, ...] = (), assume_items=(), assume_flags=(), check_dead: bool = True,
          max_states: int = 1_000_000) -> dict:
    m = Model(lv, tuple(assume_items), tuple(assume_flags))
    if start is None:
        sp = lv.by_id[lv.data["spawn"]]
        start = (sp["x"], sp["y"])
    goal_req = {tuple(c): ("", False) for c in goal_cells} if goal_cells is not None else _exit_goals(lv)
    f0, it0 = m.enter(tuple(start), frozenset(), m.block_init, m.assume_items)
    c0 = (start[0], start[1], f0, m.block_init, it0)
    k0 = _norm(m, c0)

    def goal_cell(key):
        kind, rep, flags, blocks, items = key
        eff = m.eff(flags, rep if kind == "P" else None, blocks)
        if need_clear and "room_clear" not in flags:
            return None
        if not all(m.has(g, eff) for g in goal_flags):
            return None
        L = m.label_at(rep, flags, blocks) if kind == "R" else 0
        for c in sorted(goal_req):
            if not (c == rep if kind == "P" else (m.label_at(c, flags, blocks) == L or _adjacent_goal(m, c, rep, kind, L, flags, blocks))):
                continue
            r = goal_req[c]
            req, portal = r
            if (not req or m.has(req, eff)) and (not portal or "room_clear" in flags):
                return c
        # saída adjacente à região que não é passável por si (ex.: socket na borda) não conta
        return None

    t0 = time.monotonic()
    idx = {k0: 0}
    keys = [k0]
    parent: dict[int, tuple] = {0: (None, None, None, None)}
    edges: list[list[int]] = [[]]
    q = deque([0])
    goals: list[int] = []
    inconclusive = None
    while q:
        if time.monotonic() - t0 > budget_s:
            inconclusive = f"orçamento {budget_s}s estourado"
            break
        if len(keys) > max_states:
            inconclusive = f"limite de {max_states} estados"
            break
        if len(keys) % 2048 == 0 and _rss_mb() > MEM_LIMIT_MB:
            inconclusive = f"limite de memória {MEM_LIMIT_MB} MB ({len(keys)} estados)"
            break
        i = q.popleft()
        k = keys[i]
        if goal_cell(k) is not None:
            goals.append(i)
        for c, act, ns in _macro_successors(m, k):
            nk = _norm(m, ns)
            j = idx.get(nk)
            if j is None:
                j = len(keys)
                idx[nk] = j
                keys.append(nk)
                edges.append([])
                parent[j] = (i, c, act, (ns[0], ns[1]))
                q.append(j)
            edges[i].append(j)
    res = {"level": lv.id, "states": len(keys), "elapsed_s": round(time.monotonic() - t0, 3),
           "model": "region-normalized/2"}

    def build_route(g):
        chain = []
        j = g
        while parent[j][0] is not None:
            chain.append(j)
            j = parent[j][0]
        chain.reverse()
        route, assumptions = [], set()
        cur = tuple(start)
        for j in chain:
            i, c, act, landed = parent[j]
            mv = _path_in(m, keys[i], cur, c)
            if mv is None:
                raise RuntimeError(f"reconstrução falhou em {act}")
            route += mv
            route.append(act)
            if act.startswith("assume"):
                assumptions.add("combate vencível (validar por replay em engine)")
            cur = landed
        gc = goal_cell(keys[g])
        mv = _path_in(m, keys[g], cur, gc)
        route += mv or []
        return route, sorted(assumptions)

    if goals:
        route, assumptions = build_route(goals[0])
        res.update(route=route, route_len=len(route), assumptions=assumptions)
        # auto-verificação: a rota reconstruída roda no passo concreto e termina numa célula-objetivo
        chk = _run_concrete(m, c0, route)
        res["route_verified"] = chk is not None and (chk[0], chk[1]) in goal_req
        if not res["route_verified"]:
            res.update(status="FAIL", reason="rota reconstruída não reproduz no modelo concreto (erro interno)")
            return res
    if inconclusive:
        res.update(status="INCONCLUSIVE", reason=inconclusive, route_found=bool(goals))
        return res
    if not goals:
        res.update(status="FAIL", reason="objetivo inalcançável a partir do spawn")
        return res
    res["status"] = "PASS"
    if check_dead:
        rev: list[list[int]] = [[] for _ in keys]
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
        dead = [i for i in range(len(keys)) if i not in good]
        if dead:
            k = keys[dead[0]]
            res.update(status="FAIL", reason="softlock: estado alcançável sem rota ao objetivo",
                       dead_states=len(dead), example_dead={"pos": list(k[1]), "flags": sorted(k[2]), "blocks": [list(b) for b in k[3]]})
    return res


MEM_LIMIT_MB = 3000


def _rss_mb() -> float:
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def _run_concrete(m: Model, st, route):
    for act in route:
        st = m.step(st, act)
        if st is None:
            return None
    return st


def _worse(a: str, b: str) -> str:
    rank = {"PASS": 0, "INCONCLUSIVE": 1, "FAIL": 2}
    return a if rank.get(a, 2) >= rank.get(b, 2) else b


def solve_level(lv: Level, budget: float, assume_items=(), assume_flags=(), max_states: int = 1_000_000) -> dict:
    """Resolve nível. Com sockets (salas do templo), testa:
    - todo par socket A -> socket B (exige room_clear se a sala tem clear != none) e o retorno B -> A;
    - se houver saída/portal: cada socket -> saída (portal exige room_clear);
    - se houver `goal` (sala opcional sem saída própria): de cada socket, cumprir as flags e voltar ao socket."""
    sockets = lv.data.get("sockets")
    if not sockets:
        return solve(lv, budget, assume_items=assume_items, assume_flags=assume_flags, max_states=max_states)
    results = []
    status = "PASS"
    assumptions: set = set()
    need = lv.data.get("clear", {}).get("type", "none") != "none"
    goal = lv.data.get("goal")
    has_exit = bool(_exit_goals(lv))
    n = len(sockets)
    single = n == 1 and not goal
    n_solves = n * (n - 1) * 2 + (n if goal else 0) + (n if has_exit else 0) + (n if single else 0)
    per = max(1.0, budget / max(1, n_solves))
    kw = dict(assume_items=assume_items, max_states=max_states)
    for a, ca in sockets.items():
        for b, cb in sockets.items():
            if a == b:
                continue
            r = solve(lv, per, start=tuple(ca), goal_cells={tuple(cb)}, need_clear=need, assume_flags=assume_flags, **kw)
            back = solve(lv, per, start=tuple(cb), goal_cells={tuple(ca)},
                         assume_flags=tuple(assume_flags) + ("room_clear",), check_dead=False, **kw)
            assumptions |= set(r.get("assumptions", []))
            item = {"entry": a, "exit": b, "status": r["status"], "return": back["status"], "route_len": r.get("route_len")}
            if r["status"] != "PASS":
                item["reason"] = r.get("reason")
            results.append(item)
            status = _worse(_worse(status, r["status"]), back["status"])
    if has_exit:
        for a, ca in sockets.items():
            r = solve(lv, per, start=tuple(ca), need_clear=need, assume_flags=assume_flags, **kw)
            assumptions |= set(r.get("assumptions", []))
            item = {"entry": a, "exit": "EXIT", "status": r["status"], "route_len": r.get("route_len")}
            if r["status"] != "PASS":
                item["reason"] = r.get("reason")
            results.append(item)
            status = _worse(status, r["status"])
    if single:
        # G1c (D6): sala de 1 socket sem objetivo não gera par; verifica entrar, cumprir o clear e VOLTAR
        # pelo mesmo socket, com análise de beco sem saída (bloco que tranca a volta = FAIL).
        for a, ca in sockets.items():
            r = solve(lv, per, start=tuple(ca), goal_cells={tuple(ca)}, need_clear=need, assume_flags=assume_flags,
                      **kw)
            assumptions |= set(r.get("assumptions", []))
            item = {"entry": a, "exit": a + " (volta)", "status": r["status"], "route_len": r.get("route_len")}
            if r["status"] != "PASS":
                item["reason"] = r.get("reason")
            results.append(item)
            status = _worse(status, r["status"])
    if goal:
        for a, ca in sockets.items():
            r = solve(lv, per, start=tuple(ca), goal_cells={tuple(ca)}, goal_flags=tuple(goal.get("flags", [])),
                      assume_flags=assume_flags, **kw)
            assumptions |= set(r.get("assumptions", []))
            item = {"entry": a, "exit": "goal+return", "status": r["status"], "route_len": r.get("route_len")}
            if r["status"] != "PASS":
                item["reason"] = r.get("reason")
            results.append(item)
            status = _worse(status, r["status"])
    if not results:
        # nenhuma verificação gerada = nada provado (lição L3: 0 itens nunca é PASS)
        return {"level": lv.id, "status": "FAIL", "pairs": [], "assumptions": [],
                "reason": "nenhum par socket/saída/objetivo verificável (PASS vazio proibido)"}
    return {"level": lv.id, "status": status, "pairs": results, "assumptions": sorted(assumptions)}


# ---------------------------------------------------------------- preview
COLORS = {"#": (60, 55, 62), "T": (43, 74, 68), "R": (110, 104, 96), "W": (94, 84, 75), "H": (196, 93, 67),
          "~": (66, 185, 190), ".": (200, 190, 160)}
# tipo -> (cor, letra). Cores distintas por função; letra desfaz ambiguidade restante.
ENT_STYLE = {"spawn": ((90, 200, 255), "S"), "exit": ((255, 214, 64), "E"), "portal": ((255, 160, 40), "O"),
             "door": ((150, 90, 50), "D"), "lever": ((60, 220, 140), "L"), "plate": ((230, 230, 230), "P"),
             "block": ((150, 140, 130), "B"), "chest": ((240, 170, 60), "C"), "enemy": ((229, 60, 157), "e"),
             "boss": ((150, 30, 110), "X"), "checkpoint": ((120, 255, 230), "K"), "npc": ((53, 140, 88), "N"),
             "hazard": ((255, 70, 70), "^"), "bridge": ((170, 110, 60), "="), "root_gate": ((121, 51, 95), "G"),
             "key": ((255, 240, 120), "k"), "seal": ((160, 120, 255), "Z"), "reset": ((76, 88, 120), "R"),
             "prop": ((122, 78, 58), "."), "sign": ((190, 140, 90), "i"), "statue": ((180, 180, 190), "T")}


def preview(lv: Level, out: Path, route: list[str] | None = None, scale: int = 16) -> None:
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", max(8, int(scale * 0.6)))
        lfont = ImageFont.truetype("DejaVuSans.ttf", 12)
    except OSError:
        font = lfont = ImageFont.load_default()
    types = sorted({e["type"] for e in lv.entities})
    leg_h = 20 * ((len(types) + 3) // 4) + 8
    W = max(lv.w * scale, 4 * 150)
    img = Image.new("RGB", (W, lv.h * scale + leg_h), (24, 22, 28))
    dr = ImageDraw.Draw(img)
    for y, row in enumerate(lv.grid):
        for x, c in enumerate(row):
            col = COLORS.get(c, COLORS["."])
            dr.rectangle([x * scale, y * scale, (x + 1) * scale - 1, (y + 1) * scale - 1], fill=col)
    blocks_final = None
    for e in lv.entities:
        col, ch = ENT_STYLE.get(e["type"], ((255, 255, 255), "?"))
        for (cx, cy) in entity_cells(e):
            x, y = cx * scale, cy * scale
            pad = max(1, scale // 8)
            if e["type"] in ("enemy", "boss"):
                dr.ellipse([x + pad, y + pad, x + scale - pad, y + scale - pad], fill=col, outline=(20, 18, 22))
            else:
                dr.rectangle([x + pad, y + pad, x + scale - pad, y + scale - pad], fill=col, outline=(20, 18, 22))
            if scale >= 12:
                dr.text((x + scale / 2, y + scale / 2), ch, fill=(10, 10, 12), font=font, anchor="mm")
    for side, c in lv.data.get("sockets", {}).items():
        dr.rectangle([c[0] * scale, c[1] * scale, (c[0] + 1) * scale - 1, (c[1] + 1) * scale - 1], outline=(90, 200, 255), width=2)
    if route:
        m = Model(lv)
        sp = lv.by_id[lv.data["spawn"]]
        f0, it0 = m.enter((sp["x"], sp["y"]), frozenset(), m.block_init, ())
        st = (sp["x"], sp["y"], f0, m.block_init, it0)
        pts = [(st[0], st[1])]
        for act in route:
            ns = m.step(st, act)
            if ns is None:
                break
            st = ns
            if (st[0], st[1]) != pts[-1]:
                pts.append((st[0], st[1]))
        dr.line([(px * scale + scale // 2, py * scale + scale // 2) for px, py in pts], fill=(255, 255, 255), width=max(1, scale // 5))
        blocks_final = st[3]
        for bx, by in blocks_final:  # posição final dos blocos: contorno branco tracejado
            dr.rectangle([bx * scale + 2, by * scale + 2, (bx + 1) * scale - 3, (by + 1) * scale - 3], outline=(255, 255, 255), width=2)
    y0 = lv.h * scale + 6
    for i, t in enumerate(types):
        col, ch = ENT_STYLE.get(t, ((255, 255, 255), "?"))
        x = 6 + (i % 4) * 150
        y = y0 + (i // 4) * 20
        dr.rectangle([x, y, x + 14, y + 14], fill=col)
        dr.text((x + 7, y + 7), ch, fill=(10, 10, 12), font=lfont, anchor="mm")
        dr.text((x + 20, y), t, fill=(235, 230, 220), font=lfont)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)


# ---------------------------------------------------------------- replay
def replay(lv: Level, route: list[str], assume_items=()) -> dict:
    m = Model(lv, tuple(assume_items))
    sp = lv.by_id[lv.data["spawn"]]
    f0, it0 = m.enter((sp["x"], sp["y"]), frozenset(), m.block_init, m.assume_items)
    st = (sp["x"], sp["y"], f0, m.block_init, it0)
    for k, act in enumerate(route):
        ns = m.step(st, act)
        if ns is None:
            return {"status": "FAIL", "step": k, "action": act, "reason": "ação impossível no estado"}
        st = ns
    goals = _exit_goals(lv)
    eff = m.eff(st[2], (st[0], st[1]), st[3])
    r = goals.get((st[0], st[1]))
    ok = r is not None and (not r[0] or m.has(r[0], eff)) and (not r[1] or "room_clear" in st[2])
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
                lv, errs = load_checked(path)
                if lv is None:
                    bad += 1
                    print(f"FAIL {rel(path)}:\n  - " + "\n  - ".join(errs[:10]))
                    continue
                errs = check_level(lv)
                if errs:
                    bad += 1
                    print(f"FAIL {lv.id} ({rel(path)}):\n  - " + "\n  - ".join(errs))
                else:
                    print(f"PASS {lv.id} ({rel(path)})")
            return 1 if bad else 0
        if a.cmd == "solve":
            lv, errs = load_checked(a.level)
            if lv is not None:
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
            if res.get("assumptions"):
                print("  SUPOSIÇÕES (não provadas pelo solver): " + "; ".join(res["assumptions"]))
            if res.get("status") == "INCONCLUSIVE":
                print(f"  rota encontrada antes do limite: {'sim' if res.get('route_found') else 'não'}")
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
            files = sorted(Path(ROOT / a.dir).rglob("*.route.json"))
            if not files:
                print(f"NOT_RUN: 0 rotas *.route.json em {a.dir} (nada verificado)")
                return 1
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
