#!/usr/bin/env python3
"""combat_lab — laboratório de combate G2: cenários de replay executados na ENGINE Godot e verificados por eventos.

Comandos:
  scenarios [--level levels/lab/LAB01.lvl.json] [--out tests/routes/combat]   gera replays (JSON)
  run [--out reports/mechanics/combat] [--only NOME]                          roda cada replay na engine
                                                                              (--events/--trace) e verifica
Exit 0 PASS, 1 FAIL, 2 uso/ambiente.

Propriedades verificadas (todas na engine real, nunca no modelo):
  * 1 acerto por golpe; acerto só dentro da janela ativa; segurar o botão não repete golpe
  * combo: 2 golpes = 2 acertos em ticks distintos, janela ativa do golpe 2
  * fora do alcance / de costas: 0 acertos
  * hitstop após acerto (quadros congelados no trace)
  * espinhos: andar machuca; esquiva iniciada até 16 px antes atravessa sem dano (i-frames);
    esquiva iniciada cedo demais termina sobre os espinhos e machuca (i-frames finitos)
  * Insígnia: enraíza inimigo menor, não enraíza chefe; bloqueada sem Insígnia; cooldown
  * morte barata: queda -> respawn no checkpoint com vida cheia; tempo até retomar controle
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import ROOT, Level, env_info, read_json, rel, write_json  # noqa: E402
from movement_lab import T, _find_offset  # noqa: E402

A, D, I, PW = 1, 2, 4, 8


def _mk(name, entry, segs, flags=None, extra=None):
    st = {"level": "LAB01", "entry": entry, "seed": 1, "flags": flags or []}
    st.update(extra or {})
    return {"version": 1, "scenario": name, "start": st, "frames": [list(s) for s in segs], "expect": {"area": "LAB01"}}


def scenarios(level_rel: str) -> dict[str, dict]:
    lv = Level.load(level_rel)
    P = read_json(ROOT / "data/controller_params.json")
    S = {}
    tap_r = [(0, 100, 0, 0), (2, 0, 0, 0)]
    S["single_hit"] = _mk("single_hit", "spawn_dummy", tap_r + [(10, 0, 0, A), (11, 0, 0, 0), (60, 0, 0, 0)])
    S["combo_hits"] = _mk("combo_hits", "spawn_dummy", tap_r + [(10, 0, 0, A), (11, 0, 0, 0), (16, 0, 0, A), (17, 0, 0, 0), (80, 0, 0, 0)])
    # combo no alcance máximo do golpe 1: pés do herói 138..134 px do centro do dummy_a (x=18.5*T)
    ke, me = _find_offset(lv, P, "spawn_edge", "x", 1, 18.5 * T - 138, 18.5 * T - 134)
    te = ke + 40
    S["combo_edge"] = _mk("combo_edge", "spawn_edge", [(0, me, 0, 0), (ke, 0, 0, 0), (te, 0, 0, A), (te + 1, 0, 0, 0),
                                                       (te + 6, 0, 0, A), (te + 7, 0, 0, 0), (te + 70, 0, 0, 0)])
    S["hold_no_repeat"] = _mk("hold_no_repeat", "spawn_dummy", tap_r + [(10, 0, 0, A), (90, 0, 0, 0), (100, 0, 0, 0)])
    S["whiff_back"] = _mk("whiff_back", "spawn_dummy", [(0, -100, 0, 0), (2, 0, 0, 0), (10, 0, 0, A), (11, 0, 0, 0), (60, 0, 0, 0)])
    S["out_of_reach"] = _mk("out_of_reach", "spawn_combat", tap_r + [(10, 0, 0, A), (11, 0, 0, 0), (60, 0, 0, 0)])
    S["spikes_walk"] = _mk("spikes_walk", "spawn_hazard", [(0, 100, 0, 0), (70, 0, 0, 0), (100, 0, 0, 0)])
    # esquiva com i-frames: para com os pés 4..12 px antes da linha de espinhos (x = 6*T)
    k, mag = _find_offset(lv, P, "spawn_hazard", "x", 1, 6 * T - 12, 6 * T - 4)
    t0 = k + 40
    S["spikes_dodge_iframes"] = _mk("spikes_dodge_iframes", "spawn_hazard",
                                    [(0, mag, 0, 0), (k, 0, 0, 0), (t0, 100, 0, D), (t0 + 1, 0, 0, 0), (t0 + 60, 0, 0, 0)])
    # esquiva cedo demais: pés 44..52 px antes -> último quadro sem i-frame ainda sobre os espinhos
    k2, mag2 = _find_offset(lv, P, "spawn_hazard", "x", 1, 6 * T - 52, 6 * T - 44)
    t1 = k2 + 40
    S["spikes_dodge_late"] = _mk("spikes_dodge_late", "spawn_hazard",
                                 [(0, mag2, 0, 0), (k2, 0, 0, 0), (t1, 100, 0, D), (t1 + 1, 0, 0, 0), (t1 + 60, 0, 0, 0)])
    S["root_minor"] = _mk("root_minor", "spawn_dummy", tap_r + [(10, 0, 0, PW), (11, 0, 0, 0), (60, 0, 0, 0)], flags=["insignia"])
    S["root_boss"] = _mk("root_boss", "spawn_boss", tap_r + [(10, 0, 0, PW), (11, 0, 0, 0), (60, 0, 0, 0)], flags=["insignia"])
    S["power_locked"] = _mk("power_locked", "spawn_dummy", tap_r + [(10, 0, 0, PW), (11, 0, 0, 0), (60, 0, 0, 0)])
    cd = int(P.get("root_cooldown_frames", 360))
    S["power_cooldown"] = _mk("power_cooldown", "spawn_dummy",
                              tap_r + [(10, 0, 0, PW), (11, 0, 0, 0), (100, 0, 0, PW), (101, 0, 0, 0),
                                       (10 + cd + 2, 0, 0, PW), (10 + cd + 3, 0, 0, 0), (10 + cd + 40, 0, 0, 0)],
                              flags=["insignia"])
    S["death_respawn"] = _mk("death_respawn", "spawn_hazard", [(0, 100, 0, 0), (40, 0, 0, 0), (260, 0, 0, 0)],
                             extra={"hp_max": 1, "checkpoint": {"level": "LAB01", "entry": "spawn_hazard"}})
    return S


# ------------------------------------------------------------------ execução
def _godot() -> str | None:
    from acf_common import godot_bin
    return godot_bin()


def run_engine(replay: Path, outdir: Path) -> tuple[int, str, list, list]:
    n = replay.name.replace(".replay.json", "")
    ev = outdir / f"{n}.events.json"
    tr = outdir / f"{n}.engine.csv"
    cmd = [_godot(), "--headless", "--path", str(ROOT / "game"), "--", "--replay", str(replay.resolve()),
           "--events", str(ev.resolve()), "--trace", str(tr.resolve())]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    line = next((l for l in p.stdout.splitlines() if l.startswith("REPLAY")), "REPLAY ?")
    errs = [l for l in (p.stdout + p.stderr).splitlines() if "SCRIPT ERROR" in l or "ERROR:" in l]
    if errs:
        line += " | " + " / ".join(errs[:3])
    events = json.loads(ev.read_text()) if ev.exists() else []
    rows = list(csv.DictReader(open(tr))) if tr.exists() else []
    return p.returncode, line, events, rows


def _ev(events, name, **kw):
    out = []
    for e in events:
        if e.get("ev") != name:
            continue
        if all(e.get(k) == v for k, v in kw.items()):
            out.append(e)
    return out


def check(name: str, events: list, rows: list, P: dict, replay: dict) -> tuple[bool, dict]:
    a1, a2 = P["attacks"][0], P["attacks"][1]
    su1, ac1 = int(a1["startup"]), int(a1["active"])
    su2, ac2 = int(a2["startup"]), int(a2["active"])
    hits = _ev(events, "hit")
    hurts = _ev(events, "player_hurt")
    m: dict = {}
    ok = True
    if name == "single_hit":
        press = 11
        m["hits"] = len(hits)
        m["hit_ticks"] = [h["tick"] for h in hits]
        m["active_window"] = [press + su1, press + su1 + ac1 - 1]
        ok = len(hits) == 1 and hits[0]["target"] == "dummy_a" and m["active_window"][0] <= hits[0]["tick"] <= m["active_window"][1]
        # hitstop: quadros consecutivos idênticos (x,y,state) logo após o acerto
        if ok and rows:
            th = hits[0]["tick"]
            idx = next(i for i, r in enumerate(rows) if int(r["tick"]) == th)
            frozen = 0
            for j in range(idx + 1, min(idx + 12, len(rows))):
                if (rows[j]["x"], rows[j]["y"], rows[j]["state"]) == (rows[idx]["x"], rows[idx]["y"], rows[idx]["state"]):
                    frozen += 1
                else:
                    break
            m["hitstop_frames"] = frozen
            ok = ok and frozen >= 2
    elif name == "combo_hits":
        m["hits"] = len(hits)
        m["hit_ticks"] = [h["tick"] for h in hits]
        chain = 11 + su1 + ac1 + 3
        m["w1"] = [11 + su1, 11 + su1 + ac1 - 1]
        # o hitstop do 1º acerto atrasa o golpe 2 por alguns ticks: aceita a janela deslocada até +6
        m["w2_nominal"] = [chain + su2, chain + su2 + ac2 - 1]
        ok = (len(hits) == 2 and m["w1"][0] <= hits[0]["tick"] <= m["w1"][1]
              and m["w2_nominal"][0] <= hits[1]["tick"] <= m["w2_nominal"][1] + 6 and hits[1]["dmg"] == int(a2["damage"]))
    elif name == "combo_edge":
        st = next((r for r in rows if r["state"] == "ATTACK"), None)
        m["start_x"] = float(st["x"]) if st else None
        m["hits"] = len(hits)
        m["hit_ticks"] = [h["tick"] for h in hits]
        ok = len(hits) == 2
    elif name == "hold_no_repeat":
        m["hits"] = len(hits)
        starts = sum(1 for i, r in enumerate(rows) if r["state"] == "ATTACK" and (i == 0 or rows[i - 1]["state"] != "ATTACK"))
        m["swings"] = starts
        ok = len(hits) == 1 and starts == 1
    elif name in ("whiff_back", "out_of_reach"):
        m["hits"] = len(hits)
        ok = len(hits) == 0
    elif name == "spikes_walk":
        m["hurts"] = len(hurts)
        m["srcs"] = sorted({h["src"] for h in hurts})
        ok = len(hurts) >= 1 and m["srcs"] == ["hazard"]
    elif name == "spikes_dodge_iframes":
        m["hurts"] = len(hurts)
        st = next((r for r in rows if r["state"] == "DODGE"), None)
        m["dodge_start_x"] = float(st["x"]) if st else None
        m["crossed"] = float(rows[-1]["x"]) > 7 * T if rows else False
        ok = len(hurts) == 0 and m["crossed"]
    elif name == "spikes_dodge_late":
        m["hurts"] = len(hurts)
        ok = len(hurts) >= 1
    elif name == "root_minor":
        pw = _ev(events, "power")
        m["power"] = pw
        # dummy_a (menor) no centro da área; dummy_b também está no raio de 120 px (correto)
        ok = len(pw) == 1 and "dummy_a" in pw[0].get("ids", []) and "dummy_boss" not in pw[0].get("ids", [])
    elif name == "root_boss":
        pw = _ev(events, "power")
        m["power"] = pw
        ok = len(pw) == 1 and "dummy_boss" not in pw[0].get("ids", [])
    elif name == "power_locked":
        pw = _ev(events, "power")
        m["power"] = len(pw)
        ok = len(pw) == 0
    elif name == "power_cooldown":
        pw = _ev(events, "power")
        m["power_ticks"] = [p["tick"] for p in pw]
        cd = int(P.get("root_cooldown_frames", 360))
        ok = len(pw) == 2 and pw[1]["tick"] - pw[0]["tick"] >= cd
    elif name == "death_respawn":
        down = _ev(events, "player_down")
        rs = _ev(events, "respawn")
        ent = [e for e in _ev(events, "enter") if e["tick"] > (rs[0]["tick"] if rs else 10 ** 9)]
        m["down_tick"] = down[0]["tick"] if down else None
        m["respawn_tick"] = rs[0]["tick"] if rs else None
        m["reenter_tick"] = ent[0]["tick"] if ent else None
        if down and ent:
            m["death_to_control_frames"] = ent[0]["tick"] - down[0]["tick"]
            m["death_to_control_s"] = round(m["death_to_control_frames"] / 60.0, 2)
        last = rows[-1] if rows else {}
        m["final_hp"] = int(last.get("hp", -1))
        ok = len(down) == 1 and len(rs) == 1 and bool(ent) and m["final_hp"] == 1
    else:
        return False, {"error": "cenário sem verificação"}
    return ok, m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="combat_lab", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scenarios"); s.add_argument("--level", default="levels/lab/LAB01.lvl.json"); s.add_argument("--out", default="tests/routes/combat")
    r = sub.add_parser("run"); r.add_argument("--routes", default="tests/routes/combat"); r.add_argument("--out", default="reports/mechanics/combat")
    r.add_argument("--only", default=None)
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if a.cmd == "scenarios":
        out = ROOT / a.out
        out.mkdir(parents=True, exist_ok=True)
        sc = scenarios(a.level)
        for n, d in sc.items():
            write_json(out / f"{n}.replay.json", d)
        print(f"PASS {len(sc)} cenários de combate em {a.out}")
        return 0
    if a.cmd == "run":
        if not _godot():
            print("NOT_RUN: godot ausente (PATH ou $GODOT)")
            return 2
        P = read_json(ROOT / "data/controller_params.json")
        outdir = ROOT / a.out
        outdir.mkdir(parents=True, exist_ok=True)
        results = {}
        fails = 0
        for rp in sorted((ROOT / a.routes).glob("*.replay.json")):
            n = rp.name.replace(".replay.json", "")
            if a.only and n != a.only:
                continue
            code, line, events, rows = run_engine(rp, outdir)
            ok, m = check(n, events, rows, P, read_json(rp))
            ok = ok and code == 0 and "ERROR" not in line
            fails += 0 if ok else 1
            results[n] = {"pass": ok, "engine": line, "exit": code, "metrics": m}
            print(f"{'PASS' if ok else 'FAIL'} {n}: {json.dumps(m, ensure_ascii=False)} [{line}]")
        rep = {"tool": "combat_lab", "env": env_info(), "routes": a.routes, "results": results,
               "summary": {"total": len(results), "fail": fails}}
        write_json(outdir / "combat_lab.json", rep)
        print(f"{'PASS' if fails == 0 else 'FAIL'} combat_lab {len(results) - fails}/{len(results)} -> {rel(outdir / 'combat_lab.json')}")
        return 0 if fails == 0 and results else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
