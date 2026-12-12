#!/usr/bin/env python3
"""route_engine — prova no ENGINE as rotas do solver: level_lab solve -> autopiloto Godot -> replay gravado.

Para cada nível: (1) resolve no level_lab (rota em grade); (2) executa a rota no engine com o autopiloto
(entrada SCRIPTED, mesmo código do jogador) até disparar a saída; (3) grava as entradas e reexecuta o
replay gravado, exigindo o mesmo resultado (determinismo). Sem rota de combate ainda (G4).

Uso: route_engine.py LEVELS... [--out reports/level_validation/engine_routes.json] [--budget 30]
Exit 0 PASS, 1 FAIL/NOT_RUN, 2 uso/ambiente.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import godot_bin, ROOT, Level, env_info, rel, write_json  # noqa: E402
import level_lab  # noqa: E402


def godot(args: list[str], timeout: int = 180) -> tuple[int, str]:
    cmd = [godot_bin() or "godot", "--headless", "--path", str(ROOT / "game"), "--audio-driver", "Dummy", "--"] + args
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, "TIMEOUT"
    out = p.stdout + p.stderr
    errs = [l for l in out.splitlines() if "SCRIPT ERROR" in l]
    return p.returncode, out if not errs else out + "\nSCRIPT ERROR"


def run_one(path: Path, workdir: Path, budget: float) -> dict:
    lv, errs = level_lab.load_checked(path)
    if lv is None:
        return {"level": rel(path), "status": "FAIL", "reason": "schema", "errors": errs}
    res = level_lab.solve_level(lv, budget)
    if res["status"] != "PASS" or "route" not in res:
        return {"level": lv.id, "status": "FAIL" if res["status"] == "FAIL" else "NOT_RUN",
                "reason": f"solver {res['status']}: {res.get('reason')}"}
    if any(a.startswith("assume") for a in res["route"]):
        return {"level": lv.id, "status": "NOT_RUN", "reason": "rota depende de combate suposto (autopiloto de combate: G4)"}
    route_file = workdir / f"{lv.id}.route.json"
    route_file.write_text(json.dumps({"level": rel(path), "route": res["route"]}))
    rec = workdir / f"{lv.id}.engine.replay.json"
    ev = workdir / f"{lv.id}.events.json"
    code, out = godot(["--level", lv.id, "--entry", lv.data["spawn"], "--autopilot", "--route", str(route_file),
                       "--record", str(rec), "--events", str(ev)])
    line = next((l for l in out.splitlines() if l.startswith("AUTOPILOT")), "AUTOPILOT ?")
    item = {"level": lv.id, "route_len": len(res["route"]), "solver_states": res.get("states"), "autopilot": line,
            "autopilot_exit": code}
    if code != 0 or "SCRIPT ERROR" in out or not line.startswith("AUTOPILOT PASS"):
        item.update(status="FAIL", reason="rota do solver não reproduz no engine")
        return item
    m = re.search(r"ticks=(\d+)", line)
    item["ticks"] = int(m.group(1)) if m else None
    # replay gravado: precisa terminar na mesma saída (expect: evento de transição) — determinismo
    d = json.loads(rec.read_text())
    d["start"] = {"level": lv.id, "entry": lv.data["spawn"], "seed": 1, "flags": []}
    d["expect"] = {"area": lv.id, "events": ["transition"]}
    rec.write_text(json.dumps(d))
    code2, out2 = godot(["--replay", str(rec)])
    line2 = next((l for l in out2.splitlines() if l.startswith("REPLAY")), "REPLAY ?")
    item["replay"] = line2
    item["status"] = "PASS" if code2 == 0 and line2.startswith("REPLAY PASS") else "FAIL"
    if item["status"] == "FAIL":
        item["reason"] = "replay gravado do autopiloto não reproduz o resultado"
    return item


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="route_engine", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("levels", nargs="+")
    ap.add_argument("--out", default="reports/level_validation/engine_routes.json")
    ap.add_argument("--budget", type=float, default=30.0)
    ap.add_argument("--keep", default="reports/level_validation/engine_routes")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if not godot_bin():
        print("NOT_RUN: godot ausente (PATH ou $GODOT)")
        return 2
    work = ROOT / a.keep
    work.mkdir(parents=True, exist_ok=True)
    results = [run_one(Path(p), work, a.budget) for p in a.levels]
    for r in results:
        print(f"{r['status']} {r['level']}: {r.get('autopilot', '')} | {r.get('replay', '')} {r.get('reason', '')}".rstrip())
    passed = sum(r["status"] == "PASS" for r in results)
    status = "PASS" if passed == len(results) else "FAIL"
    write_json(ROOT / a.out, {"tool": "route_engine", "env": env_info(), "results": results,
                              "summary": {"total": len(results), "pass": passed}, "status": status})
    print(f"{status} route_engine {passed}/{len(results)} -> {a.out}")
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
