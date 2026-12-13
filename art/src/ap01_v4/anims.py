"""AP01 V4.0 — animações do protagonista (poses-chave do rig, por direção).

Cada quadro é uma pose do esqueleto (rig.py). Tempos em ticks de 60 Hz, iguais aos do combate
(data/controller_params.json): slash1 = 5 + 5 + 12, slash2 = 6 + 5 + 14, dano 14, esquiva 24, poder 18, queda 90.
Direções: side (direita; esquerda = espelho), front (baixo), back (cima).
"""
from __future__ import annotations

import copy
import math
from dataclasses import fields

from rig import K1, FB, SIDE, Pose, rest_back, rest_front, rest_side

TAU = math.tau


# ------------------------------------------------------------------ interpolação de poses
def _mix(a, b, t):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return a + (b - a) * t
    if isinstance(a, tuple):
        return tuple(_mix(x, y, t) for x, y in zip(a, b))
    return a if t < 0.5 else b


def short_angle(a, b):
    """destino b reescrito para ficar a no máximo 180° de a (a espada gira pelo caminho curto)."""
    return a + ((b - a + 180.0) % 360.0) - 180.0


def blend(p: Pose, q: Pose, t: float) -> Pose:
    r = copy.deepcopy(p)
    for f in fields(Pose):
        if f.name in ("view", "extras"):
            continue
        a, b = getattr(p, f.name), getattr(q, f.name)
        if f.name == "sword":
            b = short_angle(a, b)
        setattr(r, f.name, _mix(a, b, t))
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
# O quadro é escolhido pela distância percorrida (hero_visual.gd): um ciclo = RUN_CYCLE_PX px de jogo, então cada
# quadro corresponde a STEP = RUN_CYCLE_PX / 10 px de chão. No contato o pé de apoio recua exatamente STEP por quadro
# (fica parado no mundo); entre os apoios há fase aérea (os dois pés no ar, corpo mais alto).
RUN_CYCLE_PX = 64.0
STEP_U = RUN_CYCLE_PX / 10.0 / K1          # chão por quadro, em u
GROUND_ANKLE_Y = -38.0                     # tornozelo apoiado (pé no chão)
# perna de perfil por quadro: (x do tornozelo em relação ao quadril, em STEPs; altura do pé em u; ângulo do pé)
RUN_SIDE = [(1.0, 0.0, -8.0), (0.0, 0.0, 0.0), (-1.0, 0.0, 22.0),          # contato: recua 1 STEP por quadro
            (-1.3, 26.0, 50.0), (-1.35, 46.0, 64.0), (-0.6, 58.0, 48.0),     # impulsão, fase aérea, passagem
            (0.3, 58.0, 24.0), (1.0, 46.0, 4.0), (1.45, 26.0, -8.0), (1.3, 8.0, -12.0)]   # joelho alto, recepção
RUN_BODY_Y = [10.0, 16.0, 8.0, -4.0, -2.0, 10.0, 16.0, 8.0, -4.0, -2.0]      # mais baixo no meio do apoio
# frente/costas: (alcance do pé em STEPs — + = mais perto da câmera; levantamento; flexão do joelho)
RUN_FB = [(1.0, 0.0, 0.0), (0.0, 0.0, 6.0), (-1.0, 0.0, 12.0),
          (-1.25, 26.0, 40.0), (-1.05, 48.0, 58.0), (-0.4, 60.0, 68.0),
          (0.35, 56.0, 60.0), (0.95, 42.0, 42.0), (1.3, 24.0, 22.0), (1.2, 8.0, 8.0)]


def ik_leg(hip, target, thigh, shin):
    """2 ossos, joelho para a frente: devolve (ângulo da coxa, flexão do joelho) no padrão do rig (0 = para baixo)."""
    dx, dy = target[0] - hip[0], target[1] - hip[1]
    L = min(math.hypot(dx, dy), thigh + shin - 0.5)
    phi = math.degrees(math.atan2(dx, dy))
    al = math.degrees(math.acos(max(-1.0, min(1.0, (thigh * thigh + L * L - shin * shin) / (2 * thigh * L)))))
    be = math.degrees(math.acos(max(-1.0, min(1.0, (shin * shin + L * L - thigh * thigh) / (2 * shin * L)))))
    return phi + al, al + be


def run(view):
    b = rest(view)
    frames = []
    for i in range(10):
        ph = TAU * i / 10
        by = RUN_BODY_Y[i]
        # perna próxima à frente no quadro ~8,5: o braço do mesmo lado vai para trás, o outro para a frente
        c = math.cos(TAU * (i - 8.5) / 10)
        if view == "side":
            hx, bx = 0.56, 6.0
            pel = (SIDE["pelvis"][0] + bx, SIDE["pelvis"][1] + by)
            legs = []
            for key, j in (("hip_n", i), ("hip_f", (i + 5) % 10)):
                hip = (pel[0] + (SIDE[key][0] - SIDE["pelvis"][0]) * hx, SIDE[key][1] + by)
                rx, up, fdeg = RUN_SIDE[j]
                a1, a2 = ik_leg(hip, (hip[0] + rx * STEP_U, GROUND_ANKLE_Y - up), SIDE["thigh"], SIDE["shin"])
                legs.append((a1, a2, fdeg, 0.0))
            p = P(b, body=(bx, by), lean=9.0, hip_dx=hx, leg_n=legs[0], leg_f=legs[1],
                  arm_n=(-10.0 - 40.0 * c, 70.0 + 16.0 * max(0.0, c), 0.0),
                  arm_s=(22.0 + 28.0 * c, 46.0 + 12.0 * max(0.0, -c), 0.0),
                  sword=116.0 + 14.0 * c,
                  head=(3.0, 0.35 * by), head_rot=2.0 * math.sin(2 * ph),
                  cape_wind=1.0, cape_phase=2.0 * ph, cape_lift=6.0 + 0.5 * by,
                  bag_swing=12.0 * math.sin(ph - 1.0), squash=1.0 - 0.0012 * by)
        else:
            back = view == "back"
            sgn = -1 if back else 1
            def leg(j):
                r, up, bend = RUN_FB[j]
                # andando para baixo (frente) o chão sobe na tela; para cima (costas), desce
                return (0.0, bend, r * STEP_U * sgn, up)
            p = P(b, body=(0.0, by), lean=0.0, hip_dx=0.9,
                  leg_n=leg(i), leg_f=leg((i + 5) % 10),
                  arm_n=(-14.0 * sgn * (1 if not back else -1) - 16.0 * c * sgn, -30.0 * sgn - 25.0 * max(0.0, c) * sgn, 0.5 * c),
                  arm_s=(14.0 * sgn + 16.0 * c * sgn, 40.0 * sgn + 20.0 * max(0.0, -c) * sgn, -0.5 * c),
                  sword=(150.0 if not back else 215.0) + 10.0 * c * sgn,
                  head=(0.0, 0.35 * by), head_rot=1.5 * math.sin(ph),
                  cape_wind=1.0, cape_phase=2.0 * ph, cape_lift=(10.0 if back else 4.0) + 0.4 * by,
                  bag_swing=10.0 * math.sin(ph - 1.0), squash=1.0 - 0.0012 * by)
        frames.append(p)
    return frames, None


# ------------------------------------------------------------------ AN03 ataques
def _seq(keys, durations):
    """keys: lista de poses-chave já no quadro; durations em ticks."""
    return keys, durations


def attack1(view):
    """slash1 (22 ticks): preparação 5 (q0 antecipação, q1 topo, q2 arranque de 1 tick), golpe ativo 5 (q3 impacto,
    q4 continuação) e recuperação 12 (q5 sustentação, q6–q10 volta ao repouso). O impacto começa no 1º tick ativo,
    então o congelamento de acerto (hitstop) mostra o quadro de impacto. Sentido horário na tela em todas as vistas,
    o mesmo do arco de efeito (HeroSlashFX)."""
    b = rest(view)
    if view == "side":
        # corte por cima do ombro: espada recolhida atrás da cabeça, desce pela frente até a cintura
        k_ant = P(b, body=(-12.0, 8.0), lean=-8.0, leg_n=(-8.0, 22.0, 0.0, 0.0), leg_f=(12.0, 18.0, -6.0, 0.0),
                  arm_s=(-56.0, -74.0, 0.0), sword=-84.0, arm_s_front=True, sword_back=False,
                  arm_n=(26.0, 40.0, 0.0), head=(-4.0, 2.0), head_rot=-3.0, cape_wind=0.15, cape_phase=0.4)
        k_top = P(k_ant, body=(-16.0, 10.0), lean=-12.0, arm_s=(-70.0, -80.0, 0.0), sword=-72.0,
                  arm_n=(34.0, 50.0, 0.0), head_rot=-4.0, cape_phase=0.9)
        k_swing = P(b, body=(6.0, 6.0), lean=4.0, leg_n=(-14.0, 16.0, 6.0, 0.0), leg_f=(22.0, 14.0, -10.0, 0.0),
                    arm_s=(150.0, -24.0, 0.0), sword=36.0, arm_n=(-10.0, 30.0, 0.0), head=(4.0, 3.0),
                    cape_wind=0.45, cape_phase=1.6, cape_lift=10.0)
        k_hit = P(b, body=(22.0, 12.0), lean=13.0, leg_n=(-24.0, 20.0, 14.0, 0.0), leg_f=(30.0, 26.0, -16.0, 0.0),
                  arm_s=(84.0, -4.0, 0.0), sword=98.0, arm_n=(-42.0, 50.0, 0.0), head=(8.0, 6.0), head_rot=3.0,
                  cape_wind=0.75, cape_phase=2.3, cape_lift=16.0, bag_swing=-14.0, squash=0.975)
        k_thru = P(k_hit, body=(24.0, 13.0), lean=12.0, arm_s=(56.0, 16.0, 0.0), sword=138.0, sword_len=0.8,
                   arm_n=(-46.0, 46.0, 0.0), cape_wind=0.6, cape_phase=2.9, bag_swing=-18.0)
        k_hold = P(k_thru, body=(22.0, 11.0), lean=10.0, arm_s=(34.0, 22.0, 0.0), sword=164.0, sword_len=1.0,
                   cape_wind=0.4, cape_phase=3.4, bag_swing=-8.0, squash=1.0)
    elif view == "front":
        # corte diagonal diante do corpo: espada sobe à direita, cruza para baixo e sai à esquerda, fora da silhueta
        k_ant = P(b, body=(6.0, 8.0), lean=5.0, twist=0.45, squash=0.98, leg_n=(-6.0, 20.0, -8.0, 0.0),
                  leg_f=(8.0, 22.0, 4.0, 0.0), arm_s=(148.0, 34.0, 0.0), sword=62.0, arm_n=(-34.0, -30.0, 0.0),
                  head=(-2.0, 2.0), head_rot=-3.0, cape_wind=0.15)
        k_top = P(k_ant, body=(10.0, 6.0), lean=8.0, twist=0.75, arm_s=(168.0, 44.0, 0.0), sword=78.0,
                  arm_n=(-44.0, -40.0, 0.0), head_rot=-5.0, cape_phase=0.6)
        k_swing = P(b, body=(0.0, 12.0), lean=0.0, twist=0.15, arm_s=(92.0, 14.0, 0.3), sword=138.0,
                    arm_n=(-26.0, -20.0, 0.0), head=(0.0, 4.0), leg_n=(-6.0, 18.0, 12.0, 0.0),
                    leg_f=(8.0, 22.0, 0.0, 0.0), cape_wind=0.4, cape_phase=1.4)
        k_hit = P(b, body=(-14.0, 22.0), lean=-9.0, twist=-0.7, squash=0.97, leg_n=(-8.0, 18.0, 34.0, 0.0),
                  leg_f=(10.0, 28.0, -6.0, 0.0), arm_s=(-50.0, -20.0, 0.4), sword=240.0, sword_len=1.0,
                  arm_n=(28.0, 36.0, 0.3), head=(-6.0, 8.0), head_rot=3.0, cape_wind=0.6, cape_phase=2.2,
                  cape_lift=10.0, bag_swing=12.0)
        k_thru = P(k_hit, body=(-16.0, 22.0), lean=-10.0, twist=-0.8, arm_s=(-66.0, -22.0, 0.4), sword=256.0,
                   cape_phase=2.8)
        k_hold = P(k_thru, body=(-12.0, 18.0), lean=-7.0, twist=-0.6, arm_s=(-72.0, -12.0, 0.3), sword=264.0,
                   cape_wind=0.3, cape_phase=3.3, squash=1.0)
    else:  # back: espada na mão à esquerda da imagem; o golpe varre por cima, diante do herói (para longe da câmera)
        k_ant = P(b, body=(-6.0, 6.0), lean=-6.0, twist=-0.5, squash=0.98, arm_s=(-62.0, -30.0, 0.0), sword=232.0,
                  arm_n=(30.0, 30.0, 0.0), leg_n=(-6.0, 20.0, 4.0, 0.0), leg_f=(6.0, 20.0, -6.0, 0.0), cape_wind=0.15)
        k_top = P(k_ant, body=(-10.0, 6.0), lean=-8.0, twist=-0.75, arm_s=(-96.0, -30.0, 0.0), sword=250.0,
                  arm_n=(36.0, 40.0, 0.0), cape_phase=0.6)
        k_swing = P(b, body=(0.0, -4.0), twist=-0.1, arm_s=(-150.0, -10.0, 0.5), sword=318.0,
                    arm_n=(20.0, 24.0, 0.0), leg_n=(-6.0, 16.0, -14.0, 0.0), leg_f=(6.0, 22.0, 0.0, 0.0),
                    cape_wind=0.4, cape_phase=1.4)
        k_hit = P(b, body=(12.0, -16.0), lean=8.0, twist=0.6, squash=1.03, arm_s=(-160.0, -6.0, 0.2), sword=345.0,
                  sword_len=1.0, arm_n=(-10.0, -20.0, 0.0), leg_n=(-8.0, 22.0, -30.0, 0.0), leg_f=(8.0, 28.0, 6.0, 0.0),
                  head=(4.0, -4.0), cape_wind=0.7, cape_phase=2.2, cape_lift=14.0)
        k_thru = P(k_hit, body=(14.0, -14.0), lean=10.0, twist=0.75, arm_s=(122.0, -10.0, 0.3), sword=68.0,
                   cape_phase=2.8)
        k_hold = P(k_thru, body=(10.0, -10.0), lean=7.0, twist=0.55, arm_s=(104.0, -10.0, 0.3), sword=100.0,
                   cape_wind=0.3, cape_phase=3.3, squash=1.0)
    rec = [blend(k_hold, b, ease(t)) for t in (0.18, 0.4, 0.62, 0.82, 1.0)]
    rec[-1] = P(rec[-1], cape_phase=4.2)
    frames = [k_ant, k_top, k_swing, k_hit, k_thru, k_hold] + rec
    ticks = [2, 2, 1, 2, 3, 3, 2, 2, 2, 2, 1]
    assert sum(ticks) == 22 and len(frames) == 11
    return frames, ticks


def attack2(view):
    """slash2 (25 ticks): revés em sentido anti-horário — preparação 6 (q0–q2), ativo 5 (q3 impacto, q4 continuação),
    recuperação 14 (q5–q11)."""
    b = rest(view)
    if view == "side":
        k_ant = P(b, body=(8.0, 10.0), lean=6.0, leg_n=(-18.0, 18.0, 10.0, 0.0), leg_f=(24.0, 22.0, -10.0, 0.0),
                  arm_s=(18.0, 30.0, 0.0), sword=196.0, arm_n=(-20.0, -36.0, 0.0), head=(4.0, 4.0), cape_wind=0.3, cape_phase=3.6)
        k_low = P(k_ant, body=(4.0, 14.0), lean=4.0, arm_s=(-24.0, 40.0, 0.0), sword=226.0, arm_n=(-6.0, -40.0, 0.0),
                  squash=0.97, cape_phase=4.0)
        k_swing = P(b, body=(14.0, 4.0), lean=8.0, arm_s=(56.0, -24.0, 0.0), sword=140.0, arm_n=(-30.0, -36.0, 0.0),
                    leg_n=(-20.0, 16.0, 10.0, 0.0), leg_f=(26.0, 18.0, -10.0, 0.0), cape_wind=0.5, cape_phase=4.6)
        k_hit = P(b, body=(26.0, 0.0), lean=6.0, arm_s=(124.0, -36.0, 0.0), sword=40.0, arm_n=(-48.0, -40.0, 0.0),
                  leg_n=(-26.0, 22.0, 14.0, 0.0), leg_f=(30.0, 16.0, -14.0, 0.0), head=(8.0, -2.0), head_rot=-3.0,
                  cape_wind=0.8, cape_phase=5.2, cape_lift=18.0, bag_swing=-16.0, squash=1.03)
        k_thru = P(k_hit, body=(26.0, -2.0), arm_s=(150.0, -40.0, 0.0), sword=4.0, sword_back=True, arm_s_front=False,
                   cape_phase=5.8)
        k_hold = P(k_thru, body=(24.0, 0.0), arm_s=(156.0, -30.0, 0.0), sword=-14.0, cape_wind=0.5, cape_phase=6.3, squash=1.0)
    elif view == "front":
        # revés: parte da esquerda (onde o 1º golpe terminou), varre por baixo e sai à direita
        k_ant = P(b, body=(-12.0, 16.0), lean=-7.0, twist=-0.6, squash=0.98, arm_s=(-60.0, -16.0, 0.4), sword=248.0,
                  arm_n=(24.0, 30.0, 0.3), leg_n=(-8.0, 18.0, 16.0, 0.0), leg_f=(10.0, 24.0, -4.0, 0.0),
                  cape_wind=0.3, cape_phase=3.6)
        k_low = P(k_ant, body=(-16.0, 18.0), lean=-9.0, twist=-0.8, arm_s=(-72.0, -10.0, 0.4), sword=236.0,
                  cape_phase=4.0)
        k_swing = P(b, body=(0.0, 16.0), twist=0.0, arm_s=(24.0, -12.0, 0.6), sword=165.0, sword_len=0.85,
                    arm_n=(-20.0, -26.0, 0.0), leg_n=(-8.0, 20.0, 4.0, 0.0), leg_f=(10.0, 20.0, 10.0, 0.0),
                    cape_wind=0.5, cape_phase=4.6)
        k_hit = P(b, body=(14.0, 20.0), lean=8.0, twist=0.7, squash=0.97, arm_s=(92.0, -8.0, 0.2), sword=100.0,
                  sword_len=1.0, arm_n=(-36.0, -40.0, 0.0), leg_n=(-10.0, 26.0, -6.0, 0.0), leg_f=(10.0, 18.0, 32.0, 0.0),
                  head=(6.0, 8.0), head_rot=-3.0, cape_wind=0.7, cape_phase=5.2, cape_lift=10.0, bag_swing=-10.0)
        k_thru = P(k_hit, body=(16.0, 20.0), lean=9.0, twist=0.8, arm_s=(112.0, -16.0, 0.2), sword=66.0,
                   cape_phase=5.8)
        k_hold = P(k_thru, body=(12.0, 16.0), lean=6.0, twist=0.55, arm_s=(110.0, -6.0, 0.1), sword=50.0,
                   cape_wind=0.4, cape_phase=6.3, squash=1.0)
    else:
        # revés de costas: parte da direita (onde o 1º golpe terminou), passa por cima e sai à esquerda
        k_ant = P(b, body=(10.0, -8.0), lean=6.0, twist=0.55, arm_s=(150.0, -6.0, 0.3), sword=112.0,
                  arm_n=(-10.0, -20.0, 0.0), leg_n=(-8.0, 20.0, -8.0, 0.0), leg_f=(8.0, 22.0, 4.0, 0.0),
                  cape_wind=0.3, cape_phase=3.6)
        k_low = P(k_ant, body=(14.0, -6.0), lean=8.0, twist=0.75, arm_s=(140.0, -4.0, 0.3), sword=126.0,
                  cape_phase=4.0)
        k_swing = P(b, body=(0.0, -12.0), twist=0.1, arm_s=(-176.0, 4.0, 0.5), sword=24.0, sword_back=True,
                    arm_n=(16.0, 20.0, 0.0), cape_wind=0.5, cape_phase=4.6)
        k_hit = P(b, body=(-12.0, -16.0), lean=-8.0, twist=-0.65, squash=1.03, arm_s=(-140.0, -8.0, 0.3), sword=312.0,
                  sword_len=1.0, arm_n=(30.0, 30.0, 0.0), leg_n=(-8.0, 28.0, 6.0, 0.0), leg_f=(8.0, 22.0, -30.0, 0.0),
                  head=(-4.0, -4.0), cape_wind=0.7, cape_phase=5.2, cape_lift=14.0)
        k_thru = P(k_hit, body=(-14.0, -14.0), lean=-10.0, twist=-0.8, arm_s=(-120.0, -10.0, 0.3), sword=278.0,
                   cape_phase=5.8)
        k_hold = P(k_thru, body=(-10.0, -12.0), lean=-7.0, twist=-0.55, arm_s=(-104.0, -12.0, 0.2), sword=262.0,
                   cape_wind=0.4, cape_phase=6.3, squash=1.0)
    rec = [blend(k_hold, b, ease(t)) for t in (0.12, 0.28, 0.44, 0.6, 0.76, 0.9, 1.0)]
    frames = [k_ant, k_low, k_swing, k_hit, k_thru] + [k_hold] + rec[:6]
    ticks = [3, 2, 1, 2, 3, 2, 2, 2, 2, 2, 2, 2]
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
