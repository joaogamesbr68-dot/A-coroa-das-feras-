#!/usr/bin/env python3
"""movement_lab — modelo de referência do controlador do herói + medição a partir de traces da engine.

Comandos:
  scenarios --level levels/lab/LAB01.lvl.json --out tests/routes/lab     gera replays de medição (JSON)
  trace --inputs R --level L --out CSV [--params P]                      simula o replay no modelo Python
  compare --a A.csv --b B.csv [--tol 0.0001]                             paridade tick a tick (x,y,vx,vy,state)
  measure --traces DIR --params P --out data/mechanics_profile.json      mede a partir de traces REAIS da engine
Exit 0 PASS, 1 FAIL, 2 uso.

O modelo espelha game/player/player.gd + game/loader/room.gd (move_box com sub-passos de 16 px,
quina assistida, esquiva, ataques). Empurrar blocos não é modelado (erro explícito).
"""
from __future__ import annotations

import argparse
import csv
import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import ROOT, Level, env_info, read_json, rel, write_json  # noqa: E402
import numpy as np  # noqa: E402

T = 64
DT = 1.0 / 60.0
B_ATTACK, B_DODGE, B_INTERACT, B_POWER = 1, 2, 4, 8
R2 = 0.70710678
DIR8 = [(1, 0), (R2, R2), (0, 1), (-R2, R2), (-1, 0), (-R2, -R2), (0, -1), (R2, -R2)]
SOLID_KINDS = {"lever", "reset", "chest", "checkpoint", "npc", "sign", "seal", "block", "statue"}


def roundi(x: float) -> int:  # meio para longe do zero (GDScript)
    return int(math.floor(x + 0.5)) if x >= 0 else -int(math.floor(-x + 0.5))


def posmod(a: int, b: int) -> int:
    return a % b


class Grid:
    def __init__(self, lv: Level):
        self.lv = lv
        self.dyn = set()
        for e in lv.entities:
            if e["type"] in SOLID_KINDS or e["type"] in ("door", "root_gate"):
                if e["type"] == "door" and e.get("params", {}).get("open"):
                    continue
                self.dyn.add((e["x"], e["y"]))
                for c in e.get("params", {}).get("cells", []):
                    self.dyn.add((c[0], c[1]))
        self.blocks = {(e["x"], e["y"]) for e in lv.entities if e["type"] == "block"}

    def blocked(self, x: int, y: int) -> bool:
        if not self.lv.in_bounds(x, y):
            return True
        if self.lv.static_solid(x, y):
            return True
        if self.lv.is_water(x, y):
            return True
        return (x, y) in self.dyn

    def step(self, px, py, hx, hy, dx, dy):
        hit_x = hit_y = False
        nx, ny = px, py
        if dx != 0.0:
            nx = px + dx
            top = math.floor((ny - hy) / T)
            bot = math.floor((ny + hy - 0.0001) / T)
            if dx > 0.0:
                cx = math.floor((nx + hx - 0.0001) / T)
                for cy in range(top, bot + 1):
                    if self.blocked(cx, cy):
                        nx = cx * T - hx
                        hit_x = True
                        break
            else:
                cx2 = math.floor((nx - hx) / T)
                for cy in range(top, bot + 1):
                    if self.blocked(cx2, cy):
                        nx = (cx2 + 1) * T + hx
                        hit_x = True
                        break
        if dy != 0.0:
            ny = py + dy
            left = math.floor((nx - hx) / T)
            right = math.floor((nx + hx - 0.0001) / T)
            if dy > 0.0:
                cy3 = math.floor((ny + hy - 0.0001) / T)
                for cx in range(left, right + 1):
                    if self.blocked(cx, cy3):
                        ny = cy3 * T - hy
                        hit_y = True
                        break
            else:
                cy4 = math.floor((ny - hy) / T)
                for cx in range(left, right + 1):
                    if self.blocked(cx, cy4):
                        ny = (cy4 + 1) * T + hy
                        hit_y = True
                        break
        return nx, ny, hit_x, hit_y

    def move_box(self, px, py, hx, hy, dx, dy):
        n = max(1, math.ceil(max(abs(dx), abs(dy)) / 16.0))
        if n == 1:
            return self.step(px, py, hx, hy, dx, dy)
        cx, cy, hxx, hyy = px, py, False, False
        sx, sy = dx / n, dy / n
        for _ in range(n):
            r = self.step(cx, cy, hx, hy, 0.0 if hxx else sx, 0.0 if hyy else sy)
            cx, cy = r[0], r[1]
            hxx = hxx or r[2]
            hyy = hyy or r[3]
        return cx, cy, hxx, hyy

    def box_free(self, px, py, hx, hy):
        for cy in range(math.floor((py - hy) / T), math.floor((py + hy - 0.0001) / T) + 1):
            for cx in range(math.floor((px - hx) / T), math.floor((px + hx - 0.0001) / T) + 1):
                if self.blocked(cx, cy):
                    return False
        return True


class PlayerModel:
    NORMAL, ATTACK, DODGE = "NORMAL", "ATTACK", "DODGE"

    def __init__(self, grid: Grid, P: dict, x: float, y: float):
        self.g, self.P = grid, P
        self.hx, self.hy = P["collider"][0] / 2.0, P["collider"][1] / 2.0
        self.px, self.py, self.vx, self.vy = float(x), float(y), 0.0, 0.0
        self.state, self.st_t, self.facing8 = self.NORMAL, 0, 2
        self.dodge_cd = self.power_cd = self.invuln = 0
        self.attack_idx, self.attack_buffer = 0, False
        self.ddx = self.ddy = 0.0
        self.bits = self.prev_bits = 0
        self.mx = self.my = 0.0

    def pressed(self, m):
        return (self.bits & m) != 0 and (self.prev_bits & m) == 0

    def set_state(self, s):
        self.state, self.st_t = s, 0

    @staticmethod
    def dir8_index(x, y):
        return posmod(roundi(math.atan2(y, x) / (math.pi / 4.0)), 8)

    @staticmethod
    def move_toward(cx, cy, tx, ty, step):
        ddx, ddy = tx - cx, ty - cy
        d = math.sqrt(ddx * ddx + ddy * ddy)
        if d <= step or d == 0.0:
            return tx, ty
        return cx + ddx / d * step, cy + ddy / d * step

    def friction(self, rate):
        self.vx, self.vy = self.move_toward(self.vx, self.vy, 0.0, 0.0, rate * DT)

    def move(self, corner=False):
        nx, ny, hx_, hy_ = self.g.move_box(self.px, self.py, self.hx, self.hy, self.vx * DT, self.vy * DT)
        nudged = False
        if corner:
            if hx_ and abs(self.vy) < 1.0 and self.vx != 0.0:
                n = self.nudge(nx, ny, math.copysign(1.0, self.vx), True)
                ny += n
                nudged = n != 0.0
            elif hy_ and abs(self.vx) < 1.0 and self.vy != 0.0:
                n = self.nudge(nx, ny, math.copysign(1.0, self.vy), False)
                nx += n
                nudged = n != 0.0
        if hx_ and not nudged:
            self.vx = 0.0
        if hy_ and not nudged:
            self.vy = 0.0
        self.px, self.py = nx, ny

    def nudge(self, nx, ny, s, horizontal):
        for k in range(2, 20, 2):
            for sg in (-1.0, 1.0):
                ox = nx + (s * 2.0 if horizontal else sg * k)
                oy = ny + (sg * k if horizontal else s * 2.0)
                if self.g.box_free(ox, oy, self.hx, self.hy):
                    step = min(4.0, float(k))
                    tx = nx + (0.0 if horizontal else sg * step)
                    ty = ny + (sg * step if horizontal else 0.0)
                    if self.g.box_free(tx, ty, self.hx, self.hy):
                        return sg * step
                    return 0.0
        return 0.0

    def locomotion(self, dx, dy):
        sp = float(self.P["speed"])
        moving = dx != 0.0 or dy != 0.0
        rate = float(self.P["accel"]) if moving else float(self.P["friction"])
        self.vx, self.vy = self.move_toward(self.vx, self.vy, dx * sp, dy * sp, rate * DT)
        self.move(True)

    def check_push(self, dx, dy):
        d = None
        if abs(dx) > 0.7 and abs(dy) < 0.3:
            d = (int(math.copysign(1, dx)), 0)
        elif abs(dy) > 0.7 and abs(dx) < 0.3:
            d = (0, int(math.copysign(1, dy)))
        if d is None:
            return
        probe = (self.px + d[0] * (self.hx + 3.0), self.py + d[1] * (self.hy + 3.0))
        c = (math.floor(probe[0] / T), math.floor(probe[1] / T))
        if c in self.g.blocks:
            raise NotImplementedError("empurrar bloco não é modelado no movement_lab")

    def start_attack(self, i, dx, dy):
        self.attack_idx, self.attack_buffer = i, False
        if dx != 0.0 or dy != 0.0:
            self.facing8 = self.dir8_index(f32(dx), f32(dy))
        self.set_state(self.ATTACK)
        self.st_t = 1  # primeiro quadro no mesmo tick do aperto
        self.tick_attack(dx, dy)

    def start_dodge(self, dx, dy):
        # Godot: Vector2 é float32; normalized() calculado em float32
        if dx == 0.0 and dy == 0.0:
            d = tuple(f32(v) for v in DIR8[self.facing8])
        else:
            x, y = np.float32(dx), np.float32(dy)
            l = np.sqrt(x * x + y * y)
            d = (float(x / l), float(y / l))
            self.facing8 = self.dir8_index(d[0], d[1])
        self.ddx, self.ddy = d
        self.dodge_cd = int(self.P.get("dodge_cooldown_frames", 36))
        self.set_state(self.DODGE)
        self.st_t = 1
        self.tick_dodge()

    def tick(self, mx, my, bits):
        self.prev_bits, self.bits, self.mx, self.my = self.bits, bits, mx, my
        if self.invuln > 0:
            self.invuln -= 1
        if self.dodge_cd > 0:
            self.dodge_cd -= 1
        if self.power_cd > 0:
            self.power_cd -= 1
        self.st_t += 1
        l = math.sqrt(mx * mx + my * my)
        dx = dy = 0.0
        if l > 0.0:
            s = 1.0 / l if l > 1.0 else 1.0
            dx, dy = mx * s, my * s
        if self.state == self.NORMAL:
            if self.pressed(B_DODGE) and self.dodge_cd == 0:
                self.start_dodge(dx, dy)
            elif self.pressed(B_ATTACK):
                self.start_attack(0, dx, dy)
            if self.state == self.NORMAL:
                self.locomotion(dx, dy)
                if l > 0.2:
                    self.facing8 = self.dir8_index(f32(dx), f32(dy))
                self.check_push(dx, dy)
        elif self.state == self.ATTACK:
            self.tick_attack(dx, dy)
        elif self.state == self.DODGE:
            self.tick_dodge()

    def tick_attack(self, dx, dy):
        a = self.P["attacks"][self.attack_idx]
        su, ac, rc = int(a["startup"]), int(a["active"]), int(a["recovery"])
        f = self.st_t - 1
        if self.pressed(B_ATTACK) and self.attack_idx == 0 and f >= 2:
            self.attack_buffer = True
        if self.pressed(B_DODGE) and self.dodge_cd == 0 and f >= su + ac:
            self.start_dodge(dx, dy)
            return
        if su <= f < su + ac:
            lunge = 2.4 if self.attack_idx == 0 else 3.0
            fx, fy = DIR8[self.facing8]
            # componente float32 do Vector2 promovida a float64 no GDScript
            self.vx = f32(fx) * lunge * 60.0
            self.vy = f32(fy) * lunge * 60.0
            self.move()
        else:
            self.friction(float(self.P["friction"]) * 2.0)
            self.move()
        if self.attack_buffer and self.attack_idx == 0 and f >= su + ac + 3:
            self.start_attack(1, dx, dy)
            return
        if f >= su + ac + rc - 1:
            self.set_state(self.NORMAL)

    def tick_dodge(self):
        frames = int(self.P.get("dodge_frames", 24))
        spd = float(self.P.get("dodge_distance", 160)) / frames * 60.0
        self.vx, self.vy = self.ddx * spd, self.ddy * spd
        self.move()
        if self.st_t >= frames:
            self.vx = self.ddx * float(self.P["speed"]) * 0.5
            self.vy = self.ddy * float(self.P["speed"]) * 0.5
            self.set_state(self.NORMAL)

def f32(v: float) -> float:
    return struct.unpack("f", struct.pack("f", v))[0]


def run_trace(lv: Level, replay: dict, P: dict) -> list[list]:
    st = replay.get("start", {})
    sp = lv.by_id[st.get("entry", lv.data["spawn"])]
    pm = PlayerModel(Grid(lv), P, (sp["x"] + 0.5) * T, (sp["y"] + 0.5) * T)
    frames = replay["frames"]
    end = int(frames[-1][0]) + 1 if frames else 0
    idx = 0
    rows = []
    for k in range(end + 1):
        while idx + 1 < len(frames) and int(frames[idx + 1][0]) <= k:
            idx += 1
        mx = my = 0.0
        bits = 0
        if frames and int(frames[idx][0]) <= k:
            mx, my, bits = frames[idx][1] / 100.0, frames[idx][2] / 100.0, int(frames[idx][3])
        pm.tick(mx, my, bits)
        rows.append([k + 1, lv.id, pm.px, pm.py, pm.vx, pm.vy, pm.state, pm.facing8])
    return rows


def write_csv(path: Path, rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        f.write("tick,area,x,y,vx,vy,state,facing8\n")
        for r in rows:
            f.write("%d,%s,%.4f,%.4f,%.4f,%.4f,%s,%d\n" % tuple(r))


def read_csv(path: Path) -> list[dict]:
    with open(path) as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------ cenários
def seg(frames: list, t: int, mx: int, my: int, bits: int = 0):
    frames.append([t, mx, my, bits])


def _settle(lv: Level, P: dict, entry: str, mx: float, my: float, k: int) -> tuple[float, float]:
    """Posição final (modelo) após k ticks de direcional e 40 ticks parado."""
    sp = lv.by_id[entry]
    pm = PlayerModel(Grid(lv), P, (sp["x"] + 0.5) * T, (sp["y"] + 0.5) * T)
    for i in range(k + 40):
        pm.tick(mx if i < k else 0.0, my if i < k else 0.0, 0)
    return pm.px, pm.py


def _find_offset(lv: Level, P: dict, entry: str, axis: str, sign: int, lo: float, hi: float) -> tuple[int, int]:
    """Procura (k, magnitude%) cujo repouso cai em [lo, hi] no eixo dado. Determinístico."""
    for mag in (100, 60, 40, 25):
        for k in range(1, 90):
            x, y = _settle(lv, P, entry, sign * mag / 100.0 if axis == "x" else 0.0, sign * mag / 100.0 if axis == "y" else 0.0, k)
            v = x if axis == "x" else y
            if lo <= v <= hi:
                return k, mag
    raise RuntimeError(f"sem posicionamento para {entry} {axis} em [{lo},{hi}]")


def scenarios(level_rel: str, P: dict | None = None) -> dict[str, dict]:
    S = {}
    lv = Level.load(level_rel)
    P = P or read_json(ROOT / "data/controller_params.json")
    hx, hy = P["collider"][0] / 2.0, P["collider"][1] / 2.0
    def mk(name, entry, segs, expect=None, flags=None):
        fr = []
        for s in segs:
            seg(fr, *s)
        S[name] = {"version": 1, "scenario": name, "start": {"level": "LAB01", "entry": entry, "seed": 1, "flags": flags or []},
                   "frames": fr, "expect": expect or {"area": "LAB01"}}
    # 1 corrida cardinal: 90 ticks à direita, solta 40
    mk("walk_right", "spawn", [(0, 100, 0, 0), (90, 0, 0, 0), (130, 0, 0, 0)])
    # 2 diagonal: 60 ticks direita+baixo, solta 40
    mk("walk_diag", "spawn", [(0, 100, 100, 0), (60, 0, 0, 0), (100, 0, 0, 0)])
    # 3 analógico parcial (50%)
    mk("walk_half", "spawn", [(0, 50, 0, 0), (60, 0, 0, 0), (90, 0, 0, 0)])
    # 4 esquiva em campo aberto (direita), parado antes
    mk("dodge_open", "spawn", [(0, 0, 0, 0), (10, 100, 0, B_DODGE), (11, 0, 0, 0), (60, 0, 0, 0)])
    # 5 esquiva contra a parede (cima) — limitada por colisão
    mk("dodge_wall", "spawn", [(0, 0, 0, 0), (10, 0, -100, B_DODGE), (11, 0, 0, 0), (60, 0, 0, 0)])
    # 6 esquivas seguidas: testa cooldown (segunda aperta no tick 30, terceira no 50)
    mk("dodge_cooldown", "spawn", [(0, 0, 0, 0), (10, 100, 0, B_DODGE), (11, 0, 0, 0), (30, 100, 0, B_DODGE), (31, 0, 0, 0),
                                    (50, 100, 0, B_DODGE), (51, 0, 0, 0), (100, 0, 0, 0)])
    # 7 combo de 2 golpes parado (virado à direita)
    mk("attack_combo", "spawn", [(0, 100, 0, 0), (2, 0, 0, 0), (10, 0, 0, B_ATTACK), (11, 0, 0, 0), (16, 0, 0, B_ATTACK),
                                  (17, 0, 0, 0), (80, 0, 0, 0)])
    # 8 golpe único
    mk("attack_single", "spawn", [(0, 100, 0, 0), (2, 0, 0, 0), (10, 0, 0, B_ATTACK), (11, 0, 0, 0), (60, 0, 0, 0)])
    # 9 quina assistida horizontal: abertura de 1 tile na parede vertical (x=21, y=4).
    #   Herói desce do spawn e para com a caixa invadindo 6..10 px a quina superior da abertura
    #   (topo da caixa = py-hy; borda da parede = 4*T). Depois corre à direita: deve passar.
    k, mag = _find_offset(lv, P, "spawn", "y", 1, 4 * T + hy - 10, 4 * T + hy - 6)
    t0 = k + 40
    mk("corner_slide", "spawn", [(0, 0, mag, 0), (k, 0, 0, 0), (t0, 100, 0, 0), (t0 + 280, 0, 0, 0), (t0 + 290, 0, 0, 0)])
    # 10 quina assistida vertical: abertura de 1 tile na parede horizontal (x=16, y=10).
    #   Herói anda à direita a partir de spawn_combat e para com a caixa invadindo 6..10 px a quina
    #   esquerda da abertura (borda = 16*T); depois sobe: deve atravessar.
    k2, mag2 = _find_offset(lv, P, "spawn_combat", "x", 1, 16 * T + hx - 10, 16 * T + hx - 6)
    t1 = k2 + 40
    mk("corridor", "spawn_combat", [(0, mag2, 0, 0), (k2, 0, 0, 0), (t1, 0, -100, 0), (t1 + 70, 0, 0, 0), (t1 + 80, 0, 0, 0)])
    # 11 recuperação cancelada por esquiva
    mk("attack_dodge_cancel", "spawn", [(0, 100, 0, 0), (2, 0, 0, 0), (10, 0, 0, B_ATTACK), (11, 0, 0, 0),
                                         (21, 0, 100, B_DODGE), (22, 0, 0, 0), (70, 0, 0, 0)])
    return S


# ------------------------------------------------------------ medição
def measure(traces: Path, P: dict) -> dict:
    def load(n):
        p = traces / f"{n}.engine.csv"
        if not p.exists():
            raise FileNotFoundError(p)
        return read_csv(p)
    out = {}
    wr = load("walk_right")
    vxs = [float(r["vx"]) for r in wr]
    top = max(vxs)
    t_top = next(i for i, v in enumerate(vxs) if v >= top - 1e-6) + 1
    rel_tick = 90
    x_release = float(wr[rel_tick - 1]["x"])
    stop_idx = next(i for i in range(rel_tick, len(wr)) if float(wr[i]["vx"]) == 0.0)
    out["speed"] = {"value": round(top, 3), "unit": "px/s", "method": "walk_right: vx máximo no trace da engine"}
    out["accel_time"] = {"value": t_top, "unit": "frames", "method": "ticks até vx máximo partindo do repouso"}
    out["stop_distance"] = {"value": round(float(wr[stop_idx]["x"]) - x_release, 3), "unit": "px",
                            "method": "deslocamento após soltar o direcional até vx=0"}
    out["stop_time"] = {"value": stop_idx - rel_tick + 1, "unit": "frames", "method": "ticks após soltar até parar"}
    wd = load("walk_diag")
    vd = max(math.hypot(float(r["vx"]), float(r["vy"])) for r in wd)
    out["diagonal_speed"] = {"value": round(vd, 3), "unit": "px/s", "method": "walk_diag: |v| máximo (normalização)"}
    out["diagonal_normalized"] = {"value": abs(vd - top) < 0.01, "unit": "bool", "method": "|v diag| == v cardinal"}
    wh = load("walk_half")
    out["analog_half_speed"] = {"value": round(max(float(r["vx"]) for r in wh), 3), "unit": "px/s", "method": "stick 50%"}
    do = load("dodge_open")
    x0 = float(do[9]["x"])
    dodge_rows = [r for r in do if r["state"] == "DODGE"]
    x_end = float(do[9 + int(P["dodge_frames"])]["x"])
    out["dodge_distance"] = {"value": round(x_end - x0, 3), "unit": "px", "method": "dodge_open: x ao fim da esquiva - x inicial"}
    moving = [i for i in range(9, len(do)) if abs(float(do[i]["x"]) - float(do[i - 1]["x"])) > 6.0]
    run = 0
    for i in range(10, len(do)):
        if abs(float(do[i]["x"]) - float(do[i - 1]["x"])) > 6.0:
            run += 1
        elif run:
            break
    out["dodge_frames"] = {"value": run, "unit": "frames", "method": "ticks consecutivos com deslocamento de esquiva a partir do aperto (o trace registra o estado pós-tick)"}
    out["dodge_state_ticks"] = {"value": len(dodge_rows), "unit": "frames", "method": "ticks cujo estado pós-tick é DODGE (o último quadro já devolve NORMAL)"}
    out["dodge_input_latency"] = {"value": moving[0] - 10 if moving else -1, "unit": "frames", "method": "ticks entre o aperto (tick 11) e o primeiro deslocamento rápido; 0 = imediato"}
    dw = load("dodge_wall")
    out["dodge_wall_limited"] = {"value": round(float(dw[9]["y"]) - min(float(r["y"]) for r in dw), 3), "unit": "px",
                                 "method": "dodge_wall: deslocamento até a parede (colisão limita)"}
    dc = load("dodge_cooldown")
    starts = [int(r["tick"]) for i, r in enumerate(dc) if r["state"] == "DODGE" and (i == 0 or dc[i - 1]["state"] != "DODGE")]
    out["dodge_starts"] = {"value": starts, "unit": "ticks", "method": "dodge_cooldown: pressões em 10/30/50 -> apenas as permitidas"}
    ac = load("attack_combo")
    att = [r for r in ac if r["state"] == "ATTACK"]
    first = int(att[0]["tick"])
    lastt = int(att[-1]["tick"])
    out["combo_total_frames"] = {"value": lastt - first + 2, "unit": "frames", "method": "attack_combo: do aperto ao último quadro de recuperação do golpe 2 (estado pós-tick ATTACK + quadro final)"}
    asg = load("attack_single")
    att1 = [r for r in asg if r["state"] == "ATTACK"]
    out["slash1_total_frames"] = {"value": len(att1) + 1, "unit": "frames", "method": "attack_single: ticks com estado pós-tick ATTACK + quadro final de recuperação (esperado startup+active+recovery)"}
    out["slash1_lunge"] = {"value": round(max(float(r["x"]) for r in asg) - float(asg[9]["x"]), 3), "unit": "px", "method": "avanço do golpe 1"}
    cs = load("corner_slide")
    hy = P["collider"][1] / 2.0
    hx = P["collider"][0] / 2.0
    start_cs = next(r for r in cs if float(r["vx"]) > 0.0)
    out["corner_slide_overlap"] = {"value": round(4 * T - (float(start_cs["y"]) - hy), 3), "unit": "px",
                                   "method": "corner_slide: invasão da caixa na quina antes de correr"}
    out["corner_slide_passed"] = {"value": float(cs[-1]["x"]) > 22 * T + hx, "unit": "bool",
                                  "method": "atravessa a abertura de 1 tile (x=21,y=4) desalinhado, com quina assistida"}
    co = load("corridor")
    start_co = next(r for r in co if float(r["vy"]) < 0.0)
    out["corridor_overlap"] = {"value": round(16 * T - (float(start_co["x"]) - hx), 3), "unit": "px",
                               "method": "corridor: invasão da caixa na quina antes de subir"}
    out["corridor_1tile_passed"] = {"value": float(co[-1]["y"]) < 10 * T - hy, "unit": "bool",
                                    "method": "atravessa a abertura de 1 tile (x=16,y=10) desalinhado, com quina assistida"}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="movement_lab", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scenarios"); s.add_argument("--level", default="levels/lab/LAB01.lvl.json"); s.add_argument("--out", default="tests/routes/lab")
    t = sub.add_parser("trace"); t.add_argument("--inputs", required=True); t.add_argument("--level", required=True)
    t.add_argument("--out", required=True); t.add_argument("--params", default="data/controller_params.json")
    c = sub.add_parser("compare"); c.add_argument("--a", required=True); c.add_argument("--b", required=True); c.add_argument("--tol", type=float, default=0.0001)
    m = sub.add_parser("measure"); m.add_argument("--traces", default="reports/mechanics/traces"); m.add_argument("--params", default="data/controller_params.json")
    m.add_argument("--out", default="data/mechanics_profile.json")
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
        print(f"PASS {len(sc)} cenários em {a.out}")
        return 0
    if a.cmd == "trace":
        lv = Level.load(a.level)
        P = read_json(ROOT / a.params)
        try:
            rows = run_trace(lv, read_json(a.inputs), P)
        except NotImplementedError as e:
            print(f"FAIL: {e}")
            return 1
        write_csv(Path(a.out), rows)
        print(f"PASS trace {len(rows)} ticks -> {a.out}")
        return 0
    if a.cmd == "compare":
        A, B = read_csv(Path(a.a)), read_csv(Path(a.b))
        n = min(len(A), len(B))
        worst = 0.0
        first_bad = None
        for i in range(n):
            ra, rb = A[i], B[i]
            for k in ("x", "y", "vx", "vy"):
                d = abs(float(ra[k]) - float(rb[k]))
                if d > worst:
                    worst = d
                if d > a.tol and first_bad is None:
                    first_bad = (int(ra["tick"]), k, ra[k], rb[k])
            if ra["state"] != rb["state"] and first_bad is None:
                first_bad = (int(ra["tick"]), "state", ra["state"], rb["state"])
        ok = first_bad is None and abs(len(A) - len(B)) <= 1
        print(f"{'PASS' if ok else 'FAIL'} compare ticks={n} (a={len(A)} b={len(B)}) max_diff={worst:.6f} tol={a.tol} first_bad={first_bad}")
        return 0 if ok else 1
    if a.cmd == "measure":
        P = read_json(ROOT / a.params)
        try:
            res = measure(ROOT / a.traces, P)
        except FileNotFoundError as e:
            print(f"FAIL: trace da engine ausente: {e}")
            return 1
        prof = read_json(ROOT / a.out) if (ROOT / a.out).exists() else {}
        prof["controller_version"] = "player.gd/2"
        prof["tick_rate"] = 60
        import datetime
        prof["measured_at"] = datetime.date.today().isoformat()
        fields = prof.get("fields", {})
        for k, v in res.items():
            fields[k] = {"value": v["value"], "unit": v["unit"], "source": "measured",
                         "method": "Trace da engine Godot (60 Hz, " + rel(ROOT / a.traces) + "): " + v["method"]}
        for k in ("accel", "friction", "dodge_iframes", "attack_reach", "collider"):
            if k in fields:
                fields[k]["source"] = "code"
                fields[k]["method"] = "Parâmetro de data/controller_params.json aplicado pela engine; efeito medido nos campos 'measured'."
        prof["fields"] = fields
        prof["env"] = env_info()
        prof["traces"] = rel(ROOT / a.traces)
        write_json(ROOT / a.out, prof)
        for k, v in res.items():
            print(f"  {k}: {v['value']} {v['unit']}")
        print(f"PASS measure -> {a.out}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
