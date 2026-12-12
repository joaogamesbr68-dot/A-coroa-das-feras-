#!/usr/bin/env python3
"""level_metrics — geometria medida das salas e coerência do catálogo de desafios (G3).

Comandos:
  measure LEVEL... [--json OUT]
      Mede cada sala a partir do .lvl.json (a mesma fonte do loader Godot e do solver):
      piso, água, espinhos, objetos por tipo, inimigos por kind, maior quadrado livre
      (espaço de manobra, em tiles) e distância em passos de tile (BFS 4-vizinhos) da
      entrada sul — ou do spawn — até cada objeto de interação, com pontes baixadas e erguidas.
  challenges [--levels DIR] [--challenges DIR] [--json OUT]
      Confere data/challenges/*.json contra as salas:
        - todo id em `challenges` de uma sala existe no catálogo;
        - `rooms` de cada desafio é recíproco com as salas que o citam (sala ainda não
          construída só é aceita com status PLANEJADO);
        - `geometry_tiles.measured[<sala>]` é IGUAL ao que `measure` calcula hoje
          (o catálogo não pode divergir do template).

Exit: 0 PASS, 1 FAIL, 2 erro de uso. Saída determinística; não escreve nada além de --json.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import ROOT, SOLID_CHARS, WATER_CHARS, read_json  # noqa: E402

INTERACT = ("lever", "plate", "seal", "chest", "checkpoint", "portal", "sign", "reset", "boss", "npc", "key", "door", "bridge")


def _cells(e: dict) -> list[tuple[int, int]]:
    cs = (e.get("params") or {}).get("cells")
    pts = [(e["x"], e["y"])]
    if cs:
        pts += [tuple(c) for c in cs]
    return pts


def measure(path: Path) -> dict:
    lv = read_json(path)
    grid = lv["grid"]
    h = len(grid)
    w = len(grid[0])
    ents = lv.get("entities", [])
    hazard = {(e["x"], e["y"]) for e in ents if e["type"] == "hazard"}
    bridge_cells = set()
    for e in ents:
        if e["type"] == "bridge":
            bridge_cells |= set(_cells(e))

    def tile(x, y):
        return grid[y][x]

    floor = {(x, y) for y in range(h) for x in range(w) if tile(x, y) not in SOLID_CHARS and tile(x, y) not in WATER_CHARS}
    water = {(x, y) for y in range(h) for x in range(w) if tile(x, y) in WATER_CHARS}
    open_cells = floor - hazard

    # maior quadrado de piso livre (sem espinhos/água/paredes)
    best = 0
    dp = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if (x, y) in open_cells:
                dp[y][x] = 1 if x == 0 or y == 0 else 1 + min(dp[y - 1][x], dp[y][x - 1], dp[y - 1][x - 1])
                best = max(best, dp[y][x])

    sockets = lv.get("sockets") or {}
    if "S" in sockets:
        start = tuple(sockets["S"])
        start_label = "socket S"
    else:
        sp = lv.get("spawn")
        start = tuple(sp.get("S") or next(iter(sp.values()))) if isinstance(sp, dict) else tuple(sp)
        start_label = "spawn"

    def bfs(passable: set) -> dict:
        dist = {start: 0} if start in passable else {}
        q = deque(dist)
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in passable and n not in dist:
                    dist[n] = dist[(x, y)] + 1
                    q.append(n)
        return dist

    walk_base = floor - hazard
    d_low = bfs(walk_base)
    d_up = bfs(walk_base | (bridge_cells & water))

    def reach(e):
        # objeto sólido (alavanca, baú, selo...) é alcançado de um vizinho
        targets = []
        for (cx, cy) in _cells(e):
            targets += [(cx, cy), (cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)]
        lo = [d_low[t] for t in targets if t in d_low]
        up = [d_up[t] for t in targets if t in d_up]
        return (min(lo) if lo else None), (min(up) if up else None)

    dist = {}
    for e in ents:
        if e["type"] in INTERACT:
            lo, up = reach(e)
            dist[e["id"]] = {"bridges_down": lo, "bridges_up": up}

    return {
        "id": lv["id"],
        "file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "function": lv.get("function"),
        "size": [w, h],
        "floor_tiles": len(floor),
        "water_tiles": len(water),
        "hazard_tiles": len(hazard),
        "max_open_square": best,
        "objects": dict(sorted(Counter(e["type"] for e in ents if e["type"] not in ("spawn",)).items())),
        "enemies": dict(sorted(Counter((e.get("params") or {}).get("kind") for e in ents if e["type"] in ("enemy", "boss")).items())),
        "from": start_label,
        "steps_from_entry": dict(sorted(dist.items())),
    }


def cmd_measure(a) -> int:
    out = []
    for p in a.levels:
        p = Path(p)
        if not p.exists():
            print(f"erro de uso: {p} não existe", file=sys.stderr)
            return 2
        m = measure(p)
        out.append(m)
        print(f"{m['id']}: {m['size'][0]}x{m['size'][1]} piso {m['floor_tiles']} água {m['water_tiles']} espinhos {m['hazard_tiles']} "
              f"quadrado livre {m['max_open_square']} inimigos {m['enemies'] or '-'}")
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


def check_challenges(levels_dir: Path, ch_dir: Path) -> tuple[list[str], dict]:
    errors: list[str] = []
    cat = {}
    for p in sorted(ch_dir.glob("*.json")):
        d = read_json(p)
        cat[d["id"]] = d
    cites: dict[str, set] = {}
    metrics = {}
    for p in sorted(levels_dir.rglob("*.lvl.json")):
        if "fixtures" in p.parts or "lab" in p.parts:
            continue
        lv = read_json(p)
        m = measure(p)
        metrics[lv["id"]] = m
        for cid in lv.get("challenges", []):
            if cid not in cat:
                errors.append(f"{lv['id']}: desafio '{cid}' fora do catálogo")
            cites.setdefault(cid, set()).add(lv["id"])
    summary = {}
    for cid, d in cat.items():
        rooms = set(d.get("rooms", []))
        actual = cites.get(cid, set())
        for r in sorted(actual - rooms):
            errors.append(f"{cid}: sala {r} cita o desafio mas `rooms` não a declara")
        for r in sorted(rooms - actual):
            if r in metrics:
                errors.append(f"{cid}: `rooms` declara {r}, mas a sala não cita o desafio")
            elif d.get("status") != "PLANEJADO":
                errors.append(f"{cid}: sala {r} não existe e o status é {d.get('status')} (só PLANEJADO pode apontar sala futura)")
        measured = (d.get("geometry_tiles") or {}).get("measured", {})
        for r, val in measured.items():
            if r not in metrics:
                errors.append(f"{cid}: geometry_tiles.measured.{r} sem sala para medir")
                continue
            now = {k: metrics[r][k] for k in val}
            if now != val:
                diff = {k: (val[k], now.get(k)) for k in val if now.get(k) != val[k]}
                errors.append(f"{cid}: geometry_tiles.measured.{r} divergente do template (declarado, medido): {diff}")
        for r in sorted(actual - set(measured)):
            if d.get("status") != "PLANEJADO":
                errors.append(f"{cid}: sala {r} sem geometria medida (geometry_tiles.measured.{r})")
        summary[cid] = {"rooms": sorted(actual | rooms), "status": d.get("status")}
    return errors, {"challenges": summary, "levels": metrics}


def cmd_challenges(a) -> int:
    for k in ("levels", "challenges"):
        if not Path(getattr(a, k)).is_dir():
            print(f"erro de uso: --{k} não é diretório", file=sys.stderr)
            return 2
    errors, rep = check_challenges(Path(a.levels), Path(a.challenges))
    for e in errors:
        print(f"FAIL {e}")
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps({"tool": "level_metrics", "command": "challenges", "result": "FAIL" if errors else "PASS",
                                            "errors": errors, **rep}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if errors:
        print(f"FAIL level_metrics challenges: {len(errors)} erro(s)")
        return 1
    n = len(rep["challenges"])
    print(f"PASS level_metrics challenges: {n} desafios coerentes com {len(rep['levels'])} salas (rooms recíprocos, geometria medida igual ao template)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="level_metrics", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("measure")
    m.add_argument("levels", nargs="+")
    m.add_argument("--json")
    c = sub.add_parser("challenges")
    c.add_argument("--levels", default=str(ROOT / "levels"))
    c.add_argument("--challenges", default=str(ROOT / "data" / "challenges"))
    c.add_argument("--json")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    return cmd_measure(a) if a.cmd == "measure" else cmd_challenges(a)


if __name__ == "__main__":
    sys.exit(main())
