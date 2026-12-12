#!/usr/bin/env python3
"""enemy_catalog — lint do catálogo de inimigos e das regras de encontro (G3).

Comandos:
  lint  [--enemies DIR] [--levels DIR] [--rules F] [--params F] [--json OUT]
        Valida data/enemies/*.json contra o schema e contra as regras de design:
          - telegrafia dentro da faixa do tier (data/encounter_rules.json);
          - todo ataque evitável pelas opções que declara, com o herói MEDIDO
            (data/controller_params.json: velocidade, aceleração, esquiva, i-frames, colisor)
            e um tempo de reação humano (reaction_frames);
          - perseguição mais lenta que o herói; chefes com >= 2 fases, >= 3 padrões e
            libertação; raiz não afeta mini-chefe nem chefe; inimigo básico cai em <= N combos;
          - cada enemy/boss das salas existe no catálogo, com tier coerente, used_in recíproco
            e distância mínima (Chebyshev) das entradas da sala.
  table [--enemies DIR] [--params F] [--rules F]
        Tabela Markdown do catálogo com a folga de fuga por ataque (para docs/level_plan.md).

Exit: 0 PASS, 1 FAIL de validação, 2 erro de uso. Só lê arquivos; não escreve nada além de --json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:  # pragma: no cover
    print("instale requirements.txt no .venv", file=sys.stderr)
    sys.exit(2)

ROOT = Path(__file__).resolve().parents[1]
TILE = 64


def _read(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def walk_px(frames: float, params: dict) -> float:
    """Distância percorrida a partir do repouso em `frames` quadros, com aceleração constante até a velocidade máxima."""
    v = float(params["speed"])
    a = float(params["accel"])
    t = max(0.0, frames) / float(params.get("tick_rate", 60))
    ta = v / a
    if t <= ta:
        return 0.5 * a * t * t
    return v * t - v * ta / 2.0


def hero_half(params: dict) -> float:
    return max(params["collider"]) / 2.0


def need_px(atk: dict, params: dict) -> float:
    """Deslocamento mínimo para sair da área de perigo no pior caso (herói no centro da área)."""
    h = hero_half(params)
    shape = atk["shape"]
    if shape in ("line", "lines"):
        return atk.get("width_px", TILE) / 2.0 + h
    if shape in ("circle", "projectile"):
        return atk.get("radius_px", 0) + h
    raise ValueError(f"forma desconhecida: {shape}")


def avoid_checks(atk: dict, params: dict, rules: dict) -> list[dict]:
    """Avalia cada opção de fuga declarada. Usa a menor telegrafia (ataques encadeados)."""
    reaction = int(rules.get("reaction_frames", 15))
    tele = min(atk["telegraph_frames"], atk.get("chain_telegraph_frames", atk["telegraph_frames"]))
    window = tele - reaction
    need = need_px(atk, params)
    walk = walk_px(window, params)
    out = []
    for opt in atk["avoid"]:
        if opt in ("sidestep", "retreat", "safe_lane"):
            have = walk
            ok = window > 0 and have >= need
            detail = f"anda {have:.0f}px em {window}q >= {need:.0f}px"
        elif opt == "dodge":
            have = walk + float(params["dodge_distance"])
            ok = window >= 0 and have >= need
            detail = f"anda+esquiva {have:.0f}px >= {need:.0f}px"
        elif opt == "dodge_through":
            have = float(params["dodge_iframes"])
            ok = atk["active_frames"] <= params["dodge_iframes"]
            detail = f"ativo {atk['active_frames']}q <= i-frames {params['dodge_iframes']}q"
        else:
            ok, have, detail = False, 0, f"opção desconhecida {opt}"
        if opt == "safe_lane":
            gap = atk.get("safe_gap_tiles", 0) * TILE
            lane_ok = gap >= 2 * hero_half(params) + 8
            ok = ok and lane_ok
            detail += f"; faixa segura {gap:.0f}px >= {2 * hero_half(params) + 8:.0f}px"
        out.append({"option": opt, "ok": bool(ok), "margin_px": round(have - need, 1) if opt != "dodge_through" else None, "detail": detail})
    return out


def lint(enemies_dir: Path, levels_dir: Path, rules_path: Path, params_path: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warns: list[str] = []
    schema = _read(ROOT / "schemas" / "enemy_spec.schema.json")
    validator = jsonschema.Draft202012Validator(schema)
    rules = _read(rules_path)
    params = _read(params_path)
    combo_dmg = sum(a["damage"] for a in params.get("attacks", [])) or 1
    cat: dict[str, dict] = {}
    report: dict = {"enemies": {}, "levels": {}}
    files = sorted(enemies_dir.glob("*.json"))
    if not files:
        errors.append(f"catálogo vazio: {enemies_dir}")
    for p in files:
        d = _read(p)
        errs = sorted(validator.iter_errors(d), key=lambda e: list(e.path))
        if errs:
            for e in errs:
                errors.append(f"{p.name}: schema: {'/'.join(map(str, e.path))}: {e.message}")
            continue
        eid = d["id"]
        if p.stem != eid:
            errors.append(f"{p.name}: id '{eid}' difere do nome do arquivo")
        if eid in cat:
            errors.append(f"{p.name}: id duplicado {eid}")
        cat[eid] = d
        tier = d["tier"]
        lo, hi = rules["telegraph_frames"][tier]
        ids = [a["id"] for a in d["attacks"]]
        if len(set(ids)) != len(ids):
            errors.append(f"{eid}: ids de ataque duplicados")
        ent = {"tier": tier, "attacks": {}}
        for atk in d["attacks"]:
            tf = atk["telegraph_frames"]
            ctf = atk.get("chain_telegraph_frames")
            for label, val in (("telegraph_frames", tf), ("chain_telegraph_frames", ctf)):
                if val is not None and not (lo <= val <= hi):
                    errors.append(f"{eid}.{atk['id']}: {label}={val} fora da faixa {lo}–{hi} do tier {tier}")
            checks = avoid_checks(atk, params, rules)
            ent["attacks"][atk["id"]] = checks
            if atk["damage"] > 0:
                bad = [c for c in checks if not c["ok"]]
                for c in bad:
                    errors.append(f"{eid}.{atk['id']}: fuga declarada '{c['option']}' impossível ({c['detail']})")
                if not any(c["ok"] for c in checks):
                    errors.append(f"{eid}.{atk['id']}: ataque inevitável")
        hero_v = float(params["speed"])
        for k in ("patrol", "chase"):
            if d["speeds_px_s"][k] >= hero_v:
                errors.append(f"{eid}: speeds_px_s.{k}={d['speeds_px_s'][k]} >= velocidade do herói {hero_v:.0f}")
        if d["aggression_cost"] > rules["aggression_tokens"]:
            errors.append(f"{eid}: aggression_cost {d['aggression_cost']} > fichas {rules['aggression_tokens']}")
        if tier in ("miniboss", "boss") and d["rootable"]:
            errors.append(f"{eid}: raiz não pode afetar {tier} (GDD)")
        if tier == "basic":
            if not d["rootable"]:
                warns.append(f"{eid}: básico não enraizável (GDD: raiz afeta inimigos menores)")
            combos = -(-d["hp"] // combo_dmg)
            if combos > rules["basic_max_combos_to_defeat"]:
                errors.append(f"{eid}: hp {d['hp']} exige {combos} combos (> {rules['basic_max_combos_to_defeat']})")
        if tier in ("miniboss", "boss"):
            ph = d.get("phases", [])
            if len(ph) < 2:
                errors.append(f"{eid}: {tier} precisa de >= 2 fases")
            hp_seq = [x["hp_from"] for x in ph]
            if ph and (hp_seq[0] != d["hp"] or hp_seq != sorted(hp_seq, reverse=True) or len(set(hp_seq)) != len(hp_seq)):
                errors.append(f"{eid}: fases devem começar no hp total e descer estritamente: {hp_seq}")
            used = set()
            for x in ph:
                used |= set(x["attacks"])
                if not set(x["attacks"]) <= set(ids):
                    errors.append(f"{eid}: fase {x['index']} usa ataque inexistente {sorted(set(x['attacks']) - set(ids))}")
                if min(x["pause_frames"]) < 30:
                    errors.append(f"{eid}: fase {x['index']} com pausa < 30 q")
            if tier == "boss":
                if len(used) < 3:
                    errors.append(f"{eid}: chefe precisa de >= 3 padrões; tem {sorted(used)}")
                if d["defeat"] != "liberate":
                    errors.append(f"{eid}: chefe é libertado, não morto (defeat=liberate)")
        report["enemies"][eid] = ent

    # Salas: tipos, tier, used_in e distância de entrada
    min_d = rules["min_spawn_distance_tiles"]
    used_by: dict[str, set] = {}
    level_ids = set()
    for p in sorted(levels_dir.rglob("*.lvl.json")):
        lv = _read(p)
        lid = lv["id"]
        level_ids.add(lid)
        entries = []
        sp = lv.get("spawn")
        if isinstance(sp, dict):
            entries += [tuple(v) for v in sp.values()]
        elif isinstance(sp, (list, tuple)) and len(sp) == 2:
            entries.append(tuple(sp))
        for v in (lv.get("sockets") or {}).values():
            entries.append(tuple(v))
        for e in lv.get("entities", []):
            if e.get("type") not in ("enemy", "boss"):
                continue
            kind = (e.get("params") or {}).get("kind")
            if kind == "dummy" and "lab" in p.parts:
                continue
            if kind not in cat:
                errors.append(f"{lid}: {e['id']} usa kind '{kind}' fora do catálogo")
                continue
            tier = cat[kind]["tier"]
            if e["type"] == "boss" and tier != "boss":
                errors.append(f"{lid}: {e['id']} é boss mas '{kind}' tem tier {tier}")
            if e["type"] == "enemy" and tier == "boss":
                errors.append(f"{lid}: {e['id']} é enemy mas '{kind}' é chefe")
            used_by.setdefault(kind, set()).add(lid)
            for (ex, ey) in entries:
                dch = max(abs(e["x"] - ex), abs(e["y"] - ey))
                if dch < min_d:
                    errors.append(f"{lid}: {e['id']} a {dch} tiles (Chebyshev) da entrada ({ex},{ey}); mínimo {min_d}")
            report["levels"].setdefault(lid, []).append({"id": e["id"], "kind": kind, "cost": cat[kind]["aggression_cost"]})
    for eid, d in cat.items():
        declared = set(d["used_in"])
        actual = used_by.get(eid, set())
        for lid in sorted(actual - declared):
            errors.append(f"{eid}: usado em {lid} mas used_in não declara")
        for lid in sorted(declared - actual):
            if lid in level_ids:
                errors.append(f"{eid}: used_in declara {lid}, mas a sala não o usa")
            else:
                warns.append(f"{eid}: used_in declara {lid}, sala ainda não construída")
    return errors, warns, report


def cmd_lint(a) -> int:
    errors, warns, report = lint(Path(a.enemies), Path(a.levels), Path(a.rules), Path(a.params))
    for w in warns:
        print(f"WARN {w}")
    for e in errors:
        print(f"FAIL {e}")
    n = len(report["enemies"])
    if a.json:
        out = {"tool": "enemy_catalog", "command": "lint", "result": "FAIL" if errors else "PASS",
               "errors": errors, "warnings": warns, **report}
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if errors:
        print(f"FAIL enemy_catalog lint: {len(errors)} erro(s) em {n} ficha(s)")
        return 1
    print(f"PASS enemy_catalog lint: {n} fichas, {sum(len(v) for v in report['levels'].values())} inimigos em {len(report['levels'])} salas, {len(warns)} aviso(s)")
    return 0


def cmd_table(a) -> int:
    rules = _read(Path(a.rules))
    params = _read(Path(a.params))
    print("| Inimigo | Tier | HP | Papel | Ataque | Telegrafia (q) | Ativo (q) | Fuga (folga) |")
    print("|---|---|---|---|---|---|---|---|")
    for p in sorted(Path(a.enemies).glob("*.json")):
        d = _read(p)
        for i, atk in enumerate(d["attacks"]):
            checks = avoid_checks(atk, params, rules)
            fuga = ", ".join(f"{c['option']}" + (f" ({c['margin_px']:+.0f}px)" if c["margin_px"] is not None else "") + ("" if c["ok"] else " ✗") for c in checks)
            tele = str(atk["telegraph_frames"]) + (f"/{atk['chain_telegraph_frames']}" if "chain_telegraph_frames" in atk else "")
            head = f"{d['name']} | {d['tier']} | {d['hp']} | {d['role']}" if i == 0 else " | | | "
            print(f"| {head} | {atk['id']} | {tele} | {atk['active_frames']} | {fuga} |")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="enemy_catalog", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("lint", "table"):
        s = sub.add_parser(name)
        s.add_argument("--enemies", default=str(ROOT / "data" / "enemies"))
        s.add_argument("--rules", default=str(ROOT / "data" / "encounter_rules.json"))
        s.add_argument("--params", default=str(ROOT / "data" / "controller_params.json"))
        if name == "lint":
            s.add_argument("--levels", default=str(ROOT / "levels"))
            s.add_argument("--json")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    for k in ("enemies", "rules", "params") + (("levels",) if a.cmd == "lint" else ()):
        if not Path(getattr(a, k)).exists():
            print(f"erro de uso: --{k} não existe: {getattr(a, k)}", file=sys.stderr)
            return 2
    return cmd_lint(a) if a.cmd == "lint" else cmd_table(a)


if __name__ == "__main__":
    sys.exit(main())
