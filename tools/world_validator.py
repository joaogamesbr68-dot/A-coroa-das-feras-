#!/usr/bin/env python3
"""world_validator — progressão do mundo fixo (grafo de áreas + travas por flags).

Uso: check data/world_graph.json --out reports/level_validation/world.json
Verifica: (1) objetivo (P01) bloqueado antes da Insígnia; (2) alcançável depois;
(3) nenhum requisito circular (todo nó alcançável no ponto fixo); (4) retorno à vila de
qualquer nó; (5) save/reload (serialização JSON das flags) preserva vitória e alcance;
(6) recompensa final não exigida pela rota obrigatória anterior; (7) recompensa final concedida
SOMENTE no nó declarado em reward_node (Insígnia só após a libertação), que não pode ser o início
nem alcançável sem nenhuma trava vencida. Estrutura validada por schemas/world_graph.schema.json.
Limite: (5) modela a persistência das flags; o save real é testado no engine (save_roundtrip_and_backup).
Exit: 0 PASS, 1 FAIL (inclui grafo malformado), 2 uso/arquivo ilegível.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import ROOT, env_info, read_json, write_json  # noqa: E402


def adj(g: dict) -> dict:
    a: dict[str, list] = {n: [] for n in g["nodes"]}
    for e in g["edges"]:
        a[e["from"]].append((e["to"], set(e.get("requires", []))))
        if e.get("bidirectional", True):
            a[e["to"]].append((e["from"], set(e.get("requires", []))))
    return a


def reach(g: dict, start: str, flags: set, collect: bool = True) -> tuple[set, set]:
    """Ponto fixo: visita nós; ao visitar, coleta grants (se collect)."""
    A = adj(g)
    grants = g.get("grants", {})
    flags = set(flags)
    seen: set = set()
    changed = True
    while changed:
        changed = False
        q = deque([start])
        seen = {start}
        while q:
            n = q.popleft()
            if collect:
                for f in grants.get(n, []):
                    if f not in flags:
                        flags.add(f)
                        changed = True
            for m, req in A[n]:
                if m not in seen and req <= flags:
                    seen.add(m)
                    q.append(m)
    return seen, flags


def schema_errors(g) -> list[str]:
    try:
        import jsonschema
    except ImportError:
        return ["jsonschema ausente (instale requirements.txt)"]
    schema = read_json(ROOT / "schemas/world_graph.schema.json")
    v = jsonschema.Draft202012Validator(schema)
    return [f"{'/'.join(str(x) for x in e.path) or '(raiz)'}: {e.message}" for e in v.iter_errors(g)]


def check(g: dict) -> dict:
    start = g.get("start", g["nodes"][0])
    goal = g.get("goal", "P01")
    final_flag = g.get("final_reward", "insignia_passagem")
    res: dict = {"start": start, "goal": goal, "checks": {}}
    errs = []
    nodes = set(g["nodes"])
    for e in g["edges"]:
        if e["from"] not in nodes or e["to"] not in nodes:
            errs.append(f"aresta com nó inexistente: {e}")
    for n in g.get("grants", {}):
        if n not in nodes:
            errs.append(f"grant em nó inexistente: {n}")
    if errs:
        return {"status": "FAIL", "errors": errs}
    # (1) antes: todos os grants menos a recompensa final
    g_before = dict(g)
    g_before["grants"] = {n: [f for f in fs if f != final_flag] for n, fs in g.get("grants", {}).items()}
    seen_before, flags_before = reach(g_before, start, set())
    res["checks"]["goal_blocked_before"] = goal not in seen_before
    # (2) depois
    seen_after, flags_after = reach(g, start, set())
    res["checks"]["goal_reachable_after"] = goal in seen_after
    res["reachable_before"] = sorted(seen_before)
    res["reachable_after"] = sorted(seen_after)
    res["flags_after"] = sorted(flags_after)
    # (3) circularidade: todo nó alcançável no ponto fixo e todo grant obtido
    unreachable = sorted(nodes - seen_after)
    missing = sorted({f for fs in g.get("grants", {}).values() for f in fs} - flags_after)
    res["checks"]["no_circular_requirement"] = not unreachable and not missing
    res["unreachable"] = unreachable
    res["grants_missing"] = missing
    # (4) retorno à vila de qualquer nó, com flags finais
    ret_ok = []
    for n in seen_after:
        s, _ = reach(g, n, flags_after, collect=False)
        if start not in s:
            ret_ok.append(n)
    res["checks"]["return_to_start"] = not ret_ok
    res["no_return_from"] = sorted(ret_ok)
    # (5) save/reload
    blob = json.dumps({"version": 1, "flags": sorted(flags_after), "node": goal})
    loaded = json.loads(blob)
    s2, _ = reach(g, start, set(loaded["flags"]), collect=False)
    res["checks"]["save_reload_keeps_victory"] = final_flag in loaded["flags"] and goal in s2
    # (6) recompensa final não exigida antes de ser obtida
    reward_node = next((n for n, fs in g.get("grants", {}).items() if final_flag in fs), None)
    if reward_node:
        s3, _ = reach(g_before, start, set())
        res["checks"]["reward_node_reachable_without_reward"] = reward_node in s3
    # (7) recompensa final só no nó de libertação declarado, atrás de pelo menos uma trava
    givers = sorted(n for n, fs in g.get("grants", {}).items() if final_flag in fs)
    rn = g.get("reward_node")
    res["reward_givers"] = givers
    g_free = dict(g)
    g_free["grants"] = {}
    s_free, _ = reach(g_free, start, set(), collect=False)
    res["checks"]["reward_only_at_liberation"] = givers == [rn] and rn != start and rn not in s_free
    res["status"] = "PASS" if all(res["checks"].values()) else "FAIL"
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="world_validator", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("graph"); c.add_argument("--out")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        g = read_json(a.graph)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    errs = schema_errors(g)
    if errs:
        print(f"FAIL {a.graph}: grafo malformado")
        for e in errs:
            print(f"  ERROR {e}")
        return 1
    res = check(g)
    res["env"] = env_info()
    if a.out:
        write_json(a.out, res)
    print(f"{res['status']} {a.graph}")
    for k, v in res.get("checks", {}).items():
        print(f"  {'PASS' if v else 'FAIL'} {k}")
    for e in res.get("errors", []):
        print(f"  ERROR {e}")
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
