"""AP01 V4.0 — animações do protagonista (poses-chave do rig, por direção).

Cada quadro é uma pose do esqueleto (rig.py). Tempos em ticks de 60 Hz, iguais aos do combate
(data/controller_params.json): slash1 = 5 + 5 + 12, slash2 = 6 + 5 + 14, dano 14, esquiva 24, poder 18, queda 90.
Direções: side (direita; esquerda = espelho), front (baixo), back (cima).
"""
from __future__ import annotations

import copy
import math
from dataclasses import fields

from rig import Pose, rest_back, rest_front, rest_side

TAU = math.tau


# ------------------------------------------------------------------ interpolação de poses
def _mix(a, b, t):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return a + (b - a) * t
    if isinstance(a, tuple):
        return tuple(_mix(x, y, t) for x, y in zip(a, b))
    return a if t < 0.5 else b


def blend(p: Pose, q: Pose, t: float) -> Pose:
    r = copy.deepcopy(p)
    for f in fields(Pose):
        if f.name in ("view", "extras"):
            continue
        setattr(r, f.name, _mix(getattr(p, f.name), getattr(q, f.name), t))
    r.extras = dict(p.extras if t < 0.5 else q.extras)
    return r


def ease(t):
    return t * t * (3 - 2 * t)


def P(base: Pose, **kw) -> Pose:
    r = copy.deepcopy(base)
    for k, v in kw.items():
        if k in ("arm_s_front",):
            r.extras = dict(r.extras); r.extras[k] = v
        else:
            setattr(r, k, v)
    return r


def rest(view):
    return {"side": rest_side, "front": rest_front, "back": rest_back}[view]()


# ------------------------------------------------------------------ AN01 idle (8 quadros + 1 de piscada)
IDLE_TICKS = 9


def idle(view):
    b = rest(view)
    frames = []
    for i in range(8):
        ph = TAU * i / 8
        br = 0.5 - 0.5 * math.cos(ph)               # respiração 0..1..0
        lag = 0.5 - 0.5 * math.cos(ph - 0.9)         # cabeça e braços acompanham com atraso
        s1, e, f = b.arm_s
        n1, ne, nf = b.arm_n
        sgn = -1 if view == "back" else 1
        p = P(b,
              body=(0.0, 2.0 * br),
              squash=1.0 + 0.022 * br,
              head=(0.0, 3.5 * lag - 1.0),
              head_rot=1.2 * math.sin(ph - 0.6) if view != "back" else 0.0,
              arm_s=(s1 - 3.0 * lag * sgn, e + 5.0 * lag * sgn, f),
              arm_n=(n1 + 2.5 * lag * (1 if view == "side" else -sgn), ne + 3.0 * lag, nf),
              sword=b.sword - 4.0 * lag * sgn,
              cape_wind=0.0, cape_phase=ph, cape_lift=-3.0 * br,
              bag_swing=1.5 * math.sin(ph - 1.2),
              leg_n=(0.0, 4.0 * br, 0.0, 0.0), leg_f=(0.0, 4.0 * br, 0.0, 0.0))
        frames.append(p)
    blink = P(frames[5], face="blink") if view != "back" else copy.deepcopy(frames[5])
    return frames + [blink], [IDLE_TICKS] * 9


# ------------------------------------------------------------------ AN02 run (10 quadros, por distância)
RUN_CYCLE_PX = 96.0        # distância (px de jogo) de um ciclo completo = 2 passos


def _leg_side(phi):
    """perna na corrida de perfil: φ=0 contato à frente, π/2 recepção, π impulsão atrás, 3π/2 passagem com joelho alto."""
    keys = [  # (φ, coxa, joelho, pé (absoluto, + = bico para baixo), levantamento)
        (0.00, 40.0, 10.0, -16.0, 0.0),
        (0.25, 8.0, 34.0, 0.0, 0.0),
        (0.50, -40.0, 16.0, 36.0, 0.0),
        (0.75, 34.0, 112.0, 64.0, 12.0),
    ]
    u = (phi / TAU) % 1.0
    for k in range(4):
        a, b = keys[k], keys[(k + 1) % 4]
        ua, ub = a[0], (b[0] if k < 3 else 1.0)
        if ua <= u < ub:
            t = ease((u - ua) / (ub - ua))
            return tuple(a[j] + (b[j] - a[j]) * t for j in range(1, 5))
    return keys[0][1:]


def run(view):
    b = rest(view)
    frames = []
    for i in range(10):
        ph = TAU * i / 10
        bob = math.cos(2 * ph - 0.6)                 # dois passos por ciclo: baixo após o contato
        if view == "side":
            ln, lf = _leg_side(ph), _leg_side(ph + math.pi)
            sw = math.sin(ph)                         # braço livre vai com a perna distante
            p = P(b, body=(6.0, 11.0 * bob + 2.0), lean=10.0, hip_dx=0.56,
                  leg_n=ln, leg_f=lf,
                  arm_n=(-6.0 - 36.0 * sw, 72.0 + 12.0 * max(0.0, -sw), 0.0),
                  arm_s=(22.0 + 26.0 * sw, 48.0 + 10.0 * max(0.0, sw), 0.0),
                  sword=116.0 + 12.0 * sw,
                  head=(3.0, 4.0 * math.cos(2 * ph - 1.4)), head_rot=2.0 * math.sin(2 * ph),
                  cape_wind=1.0, cape_phase=2.0 * ph, cape_lift=6.0 * bob,
                  bag_swing=12.0 * math.sin(ph - 1.0), squash=1.0 - 0.015 * bob)
        else:
            back = view == "back"
            sgn = -1 if back else 1
            la, lb = math.sin(ph), math.sin(ph + math.pi)
            # perna levanta na fase de balanço; joelho dobra para a câmera
            def leg(s):
                lift = 30.0 * max(0.0, s)
                return (0.0, 70.0 * max(0.0, s), 0.0, lift)
            sw = math.sin(ph)
            p = P(b, body=(0.0, 8.0 * bob + 2.0), lean=0.0, hip_dx=0.9,
                  leg_n=leg(la), leg_f=leg(lb),
                  arm_n=(-14.0 * sgn * (1 if not back else -1) - 16.0 * sw * sgn, -30.0 * sgn - 25.0 * max(0.0, sw) * sgn, 0.5 * sw),
                  arm_s=(14.0 * sgn + 16.0 * sw * sgn, 40.0 * sgn + 20.0 * max(0.0, -sw) * sgn, -0.5 * sw),
                  sword=(150.0 if not back else 215.0) + 10.0 * sw * sgn,
                  head=(0.0, 4.0 * math.cos(2 * ph - 1.4)), head_rot=1.5 * math.sin(ph),
                  cape_wind=1.0, cape_phase=2.0 * ph, cape_lift=(10.0 if back else 4.0) + 5.0 * bob,
                  bag_swing=10.0 * math.sin(ph - 1.0), squash=1.0 - 0.015 * bob)
        frames.append(p)
    return frames, None


# ------------------------------------------------------------------ AN03 ataques
def _seq(keys, durations):
    """keys: lista de poses-chave já no quadro; durations em ticks."""
    return keys, durations


def attack1(view):
    """slash1 (22 ticks): preparação 5 (q0–q1), golpe ativo 5 (q2 transição, q3 impacto, q4 continuação), recuperação 12."""
    b = rest(view)
    if view == "side":
        # corte horizontal: espada recolhida para trás (sobre a capa), varre para a frente na altura da cintura
        k_ant = P(b, body=(-12.0, 8.0), lean=-8.0, leg_n=(-8.0, 22.0, 0.0, 0.0), leg_f=(12.0, 18.0, -6.0, 0.0),
                  arm_s=(-62.0, -48.0, 0.0), sword=-96.0, arm_s_front=False, sword_back=True,
                  arm_n=(26.0, 40.0, 0.0), head=(-4.0, 2.0), head_rot=-3.0, cape_wind=0.15, cape_phase=0.4)
        k_top = P(k_ant, body=(-16.0, 10.0), lean=-12.0, arm_s=(-84.0, -40.0, 0.0), sword=-112.0,
                  arm_n=(34.0, 50.0, 0.0), head_rot=-4.0, cape_phase=0.9)
        k_swing = P(b, body=(6.0, 8.0), lean=4.0, leg_n=(-14.0, 16.0, 6.0, 0.0), leg_f=(22.0, 14.0, -10.0, 0.0),
                    arm_s=(52.0, -40.0, 0.0), sword=150.0, sword_len=0.5, arm_n=(-10.0, 30.0, 0.0), head=(4.0, 3.0),
                    cape_wind=0.45, cape_phase=1.6, cape_lift=10.0)
        k_hit = P(b, body=(22.0, 12.0), lean=13.0, leg_n=(-24.0, 20.0, 14.0, 0.0), leg_f=(30.0, 26.0, -16.0, 0.0),
                  arm_s=(84.0, -4.0, 0.0), sword=98.0, arm_n=(-42.0, 50.0, 0.0), head=(8.0, 6.0), head_rot=3.0,
                  cape_wind=0.75, cape_phase=2.3, cape_lift=16.0, bag_swing=-14.0, squash=0.975)
        k_thru = P(k_hit, body=(24.0, 13.0), lean=12.0, arm_s=(56.0, 16.0, 0.0), sword=138.0, sword_len=0.8, arm_n=(-46.0, 46.0, 0.0),
                   cape_wind=0.6, cape_phase=2.9, bag_swing=-18.0)
        k_hold = P(k_thru, body=(22.0, 11.0), lean=10.0, arm_s=(34.0, 22.0, 0.0), sword=164.0, sword_len=1.0, cape_wind=0.4, cape_phase=3.4,
                   bag_swing=-8.0, squash=1.0)
    elif view == "front":
        k_ant = P(b, body=(0.0, 6.0), squash=0.98, leg_n=(-6.0, 20.0, 0.0, 0.0), leg_f=(6.0, 20.0, 0.0, 0.0),
                  arm_s=(128.0, 30.0, 0.0), sword=24.0, arm_n=(-30.0, -40.0, 0.0), head=(-4.0, 2.0), head_rot=-3.0,
                  cape_wind=0.15)
        k_top = P(k_ant, body=(4.0, 8.0), arm_s=(166.0, 24.0, 0.0), sword=48.0, arm_n=(-36.0, -46.0, 0.0),
                  head_rot=-5.0, cape_phase=0.6)
        k_swing = P(b, body=(0.0, 8.0), arm_s=(100.0, 10.0, 0.5), sword=118.0, arm_n=(-20.0, -26.0, 0.0), head=(0.0, 4.0),
                    cape_wind=0.4, cape_phase=1.4)
        k_hit = P(b, body=(-6.0, 18.0), squash=0.97, leg_n=(-10.0, 30.0, 0.0, 0.0), leg_f=(10.0, 10.0, 0.0, 0.0),
                  arm_s=(18.0, -8.0, 1.0), sword=196.0, sword_len=0.9, arm_n=(12.0, 20.0, 0.0), head=(-4.0, 8.0),
                  head_rot=3.0, cape_wind=0.6, cape_phase=2.2, cape_lift=10.0, bag_swing=10.0)
        k_thru = P(k_hit, body=(-8.0, 18.0), arm_s=(-16.0, -10.0, 0.8), sword=228.0, cape_phase=2.8)
        k_hold = P(k_thru, body=(-6.0, 15.0), arm_s=(-24.0, -4.0, 0.5), sword=236.0, cape_wind=0.3, cape_phase=3.3, squash=1.0)
    else:  # back: espada na mão à esquerda da imagem; golpe sobe para longe da câmera
        k_ant = P(b, body=(0.0, 6.0), squash=0.98, arm_s=(-40.0, -30.0, 0.0), sword=-130.0, arm_n=(30.0, 30.0, 0.0),
                  leg_n=(-6.0, 20.0, 0.0, 0.0), leg_f=(6.0, 20.0, 0.0, 0.0), cape_wind=0.15)
        k_top = P(k_ant, body=(-6.0, 8.0), arm_s=(-70.0, -40.0, 0.0), sword=-160.0, arm_n=(36.0, 40.0, 0.0), cape_phase=0.6)
        k_swing = P(b, body=(0.0, 2.0), arm_s=(-150.0, -20.0, -0.6), sword=-40.0, arm_n=(20.0, 24.0, 0.0), cape_wind=0.4,
                    cape_phase=1.4)
        k_hit = P(b, body=(4.0, -12.0), squash=1.02, arm_s=(-162.0, 14.0, -1.0), sword=-28.0, sword_len=1.0,
                  arm_n=(-10.0, -20.0, 0.0), leg_n=(-8.0, 10.0, 0.0, 0.0), leg_f=(8.0, 30.0, 0.0, 0.0), head=(0.0, -4.0),
                  cape_wind=0.7, cape_phase=2.2, cape_lift=14.0)
        k_thru = P(k_hit, body=(6.0, -12.0), arm_s=(-128.0, 10.0, -0.8), sword=-70.0, cape_phase=2.8)
        k_hold = P(k_thru, body=(4.0, -10.0), arm_s=(-104.0, 6.0, -0.5), sword=-96.0, cape_wind=0.3, cape_phase=3.3, squash=1.0)
    rec = [blend(k_hold, b, ease(t)) for t in (0.18, 0.4, 0.62, 0.82, 1.0)]
    rec[-1] = P(rec[-1], cape_phase=4.2)
    frames = [k_ant, k_top, k_swing, k_hit, k_thru, k_hold] + rec
    ticks = [2, 3, 1, 2, 2, 3, 2, 2, 2, 2, 1]
    assert sum(ticks) == 22 and len(frames) == 11
    return frames, ticks


def attack2(view):
    """slash2 (25 ticks): revés em sentido oposto — preparação 6 (q0–q1), ativo 5 (q2–q4), recuperação 14 (q5–q11)."""
    b = rest(view)
    if view == "side":
        k_ant = P(b, body=(8.0, 10.0), lean=6.0, leg_n=(-18.0, 18.0, 10.0, 0.0), leg_f=(24.0, 22.0, -10.0, 0.0),
                  arm_s=(18.0, 30.0, 0.0), sword=196.0, arm_n=(-20.0, -36.0, 0.0), head=(4.0, 4.0), cape_wind=0.3, cape_phase=3.6)
        k_low = P(k_ant, body=(4.0, 14.0), lean=4.0, arm_s=(-24.0, 40.0, 0.0), sword=226.0, arm_n=(-6.0, -40.0, 0.0),
                  squash=0.97, cape_phase=4.0)
        k_swing = P(b, body=(14.0, 4.0), lean=8.0, arm_s=(70.0, -30.0, 0.0), sword=96.0, arm_n=(-30.0, -36.0, 0.0),
                    leg_n=(-20.0, 16.0, 10.0, 0.0), leg_f=(26.0, 18.0, -10.0, 0.0), cape_wind=0.5, cape_phase=4.6)
        k_hit = P(b, body=(26.0, 0.0), lean=6.0, arm_s=(124.0, -36.0, 0.0), sword=40.0, arm_n=(-48.0, -40.0, 0.0),
                  leg_n=(-26.0, 22.0, 14.0, 0.0), leg_f=(30.0, 16.0, -14.0, 0.0), head=(8.0, -2.0), head_rot=-3.0,
                  cape_wind=0.8, cape_phase=5.2, cape_lift=18.0, bag_swing=-16.0, squash=1.03)
        k_thru = P(k_hit, body=(26.0, -2.0), arm_s=(150.0, -40.0, 0.0), sword=4.0, sword_back=True, arm_s_front=False,
                   cape_phase=5.8)
        k_hold = P(k_thru, body=(24.0, 0.0), arm_s=(156.0, -30.0, 0.0), sword=-14.0, cape_wind=0.5, cape_phase=6.3, squash=1.0)
    elif view == "front":
        k_ant = P(b, body=(-6.0, 14.0), arm_s=(-20.0, -6.0, 0.6), sword=232.0, arm_n=(12.0, 20.0, 0.0), squash=0.98,
                  cape_wind=0.3, cape_phase=3.6)
        k_low = P(k_ant, body=(-10.0, 16.0), arm_s=(-36.0, -14.0, 0.6), sword=250.0, cape_phase=4.0)
        k_swing = P(b, body=(0.0, 12.0), arm_s=(60.0, -10.0, 0.8), sword=150.0, arm_n=(-20.0, -26.0, 0.0), cape_wind=0.5,
                    cape_phase=4.6)
        k_hit = P(b, body=(8.0, 20.0), squash=0.97, arm_s=(118.0, -20.0, 0.6), sword=104.0, arm_n=(-36.0, -40.0, 0.0),
                  leg_n=(-10.0, 10.0, 0.0, 0.0), leg_f=(10.0, 30.0, 0.0, 0.0), head=(4.0, 8.0), cape_wind=0.7,
                  cape_phase=5.2, cape_lift=10.0, bag_swing=-10.0)
        k_thru = P(k_hit, body=(10.0, 18.0), arm_s=(146.0, -10.0, 0.3), sword=60.0, cape_phase=5.8)
        k_hold = P(k_thru, body=(8.0, 15.0), arm_s=(150.0, 0.0, 0.2), sword=40.0, cape_wind=0.4, cape_phase=6.3, squash=1.0)
    else:
        k_ant = P(b, body=(6.0, -10.0), arm_s=(150.0, 24.0, -0.5), sword=70.0, arm_n=(-10.0, -20.0, 0.0), cape_wind=0.3,
                  cape_phase=3.6)
        k_low = P(k_ant, body=(10.0, -8.0), arm_s=(130.0, 30.0, -0.4), sword=96.0, cape_phase=4.0)
        k_swing = P(b, body=(0.0, -12.0), arm_s=(-170.0, 10.0, -0.8), sword=-10.0, sword_back=True, arm_n=(16.0, 20.0, 0.0),
                    cape_wind=0.5, cape_phase=4.6)
        k_hit = P(b, body=(-8.0, -16.0), squash=1.02, arm_s=(-128.0, -10.0, -0.9), sword=-64.0, sword_back=True,
                  arm_n=(30.0, 30.0, 0.0), leg_n=(-8.0, 30.0, 0.0, 0.0), leg_f=(8.0, 10.0, 0.0, 0.0), cape_wind=0.7,
                  cape_phase=5.2, cape_lift=14.0)
        k_thru = P(k_hit, body=(-10.0, -14.0), arm_s=(-90.0, -20.0, -0.6), sword=-110.0, sword_back=False, cape_phase=5.8)
        k_hold = P(k_thru, body=(-8.0, -12.0), arm_s=(-70.0, -20.0, -0.4), sword=-128.0, cape_wind=0.4, cape_phase=6.3, squash=1.0)
    rec = [blend(k_hold, b, ease(t)) for t in (0.12, 0.28, 0.44, 0.6, 0.76, 0.9, 1.0)]
    frames = [k_ant, k_low, k_swing, k_hit, k_thru] + [k_hold] + rec[:6]
    ticks = [3, 3, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2]
    assert sum(ticks) == 25 and len(frames) == 12
    return frames, ticks


# ------------------------------------------------------------------ AN05 reações
def hurt(view):
    b = rest(view)
    if view == "side":
        k0 = P(b, body=(-18.0, 4.0), lean=-14.0, head=(-8.0, 2.0), head_rot=-8.0, face="hurt",
               arm_n=(40.0, -60.0, 0.0), arm_s=(60.0, 40.0, 0.0), sword=150.0, leg_n=(-14.0, 20.0, 0.0, 0.0),
               leg_f=(18.0, 10.0, 0.0, 0.0), cape_wind=0.5, cape_lift=-10.0, bag_swing=14.0)
    else:
        sgn = -1 if view == "back" else 1
        k0 = P(b, body=(0.0, -14.0 * sgn), squash=0.96, head=(0.0, -6.0 * sgn), head_rot=-6.0,
               face="hurt" if view == "front" else "", arm_n=(-40.0 * sgn, -30.0 * sgn, 0.0),
               arm_s=(40.0 * sgn, 50.0 * sgn, 0.0), sword=b.sword + 30 * sgn, cape_wind=0.4, cape_lift=-8.0)
    k1 = blend(k0, b, 0.3); k1.face = k0.face
    k2 = blend(k0, b, 0.7); k2.face = k0.face
    return [k0, k1, k2], [3, 5, 6]


def cast(view):
    b = rest(view)
    sgn = -1 if view == "back" else 1
    if view == "side":
        k1 = P(b, arm_n=(150.0, 20.0, 0.0), body=(0.0, -4.0), head=(0.0, -4.0), head_rot=-4.0, squash=1.02, cape_lift=10.0)
    else:
        k1 = P(b, arm_n=(-170.0 * sgn, -10.0 * sgn, 0.0), body=(0.0, -4.0), head=(0.0, -4.0), squash=1.02, cape_lift=10.0)
    k0 = blend(b, k1, 0.55)
    k2 = blend(k1, b, 0.55)
    return [k0, k1, k2], [4, 8, 6]


def dodge(view):
    """rolamento: mergulho, 4 quadros enrolado (bola gira 90° por quadro), desenrola, levanta."""
    b = rest(view)
    if view == "side":
        dive = P(b, body=(20.0, 40.0), lean=34.0, head=(10.0, 10.0), arm_n=(70.0, -20.0, 0.0), arm_s=(90.0, -10.0, 0.0),
                 sword=150.0, leg_n=(-30.0, 40.0, 30.0, 0.0), leg_f=(20.0, 60.0, 0.0, 0.0), cape_wind=0.8, cape_lift=20.0)
        land = P(b, body=(-6.0, 34.0), lean=20.0, leg_n=(20.0, 70.0, 0.0, 0.0), leg_f=(-10.0, 60.0, 10.0, 0.0),
                 arm_n=(30.0, -40.0, 0.0), arm_s=(60.0, 10.0, 0.0), sword=130.0, cape_wind=0.6, cape_lift=-10.0, squash=0.94)
    else:
        sgn = -1 if view == "back" else 1
        dive = P(b, body=(0.0, 36.0 * sgn), squash=0.9, leg_n=(0.0, 60.0, 0.0, 0.0), leg_f=(0.0, 60.0, 0.0, 0.0),
                 arm_n=(-40.0 * sgn, -40.0 * sgn, 0.0), arm_s=(40.0 * sgn, 40.0 * sgn, 0.0), cape_wind=0.8, cape_lift=10.0)
        land = P(b, body=(0.0, 24.0), squash=0.93, leg_n=(-10.0, 50.0, 0.0, 0.0), leg_f=(10.0, 50.0, 0.0, 0.0), cape_lift=-8.0)
    balls = [P(b, extras={"ball": True, "ball_rot": 90.0 * i}) for i in range(4)]
    rise = blend(land, b, 0.55)
    return [dive] + balls + [land, rise], [2, 4, 4, 4, 4, 3, 3]


def dead(view="side"):
    b = rest("side")
    k0 = P(b, body=(-14.0, 6.0), lean=-12.0, head_rot=-8.0, face="hurt", arm_n=(30.0, -50.0, 0.0), arm_s=(50.0, 40.0, 0.0),
           sword=150.0, cape_wind=0.4)
    k1 = P(b, body=(-6.0, 70.0), lean=10.0, head=(0.0, 6.0), head_rot=10.0, face="hurt", leg_n=(70.0, 150.0, 20.0, 0.0),
           leg_f=(-20.0, 110.0, 50.0, 0.0), arm_n=(20.0, -10.0, 0.0), arm_s=(40.0, 10.0, 0.0), sword=170.0, squash=0.96)
    k2 = P(k1, extras={"fall": 50.0}, face="blink")
    k3 = P(b, extras={"fall": 90.0}, face="blink", arm_n=(30.0, 0.0, 0.0), arm_s=(20.0, 10.0, 0.0), sword=180.0,
           leg_n=(10.0, 10.0, 0.0, 0.0), leg_f=(-6.0, 16.0, 0.0, 0.0))
    return [k0, k1, k2, k3], [6, 6, 6, 72]


ANIMS = {
    "idle": idle, "run": run, "attack1": attack1, "attack2": attack2,
    "hurt": hurt, "dodge": dodge, "cast": cast,
}
