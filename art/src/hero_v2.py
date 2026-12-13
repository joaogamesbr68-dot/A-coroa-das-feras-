"""hero_v2 — AP01 V2.1: pose-base estática do protagonista em perspectiva real de jogo (para homologação).

Linguagem-alvo (análise das referências de The Swords of Ditto fornecidas pelo proprietário; nada copiado ou decalcado):
cabeça ≈ metade da altura vista de cima em 3/4, rosto baixo na cabeça, olhos grandes brancos com pupila preta,
contorno escuro grosso e uniforme (silhueta mais grossa que linhas internas), massas arredondadas e chapadas com uma
sombra recortada, membros curtos com mãos-luva redondas, botas grandes. Identidade CA01 preservada: cabelo castanho
bagunçado, capa verde com barra rasgada e broche, túnica creme, cinto, bolsa a tiracolo, luvas, botas com punho,
espada; olhar determinado com meio sorriso.

Unidades = px em 1x (1920×1080, grade 64). Origem (0, 0) = contato dos pés com o chão. Altura total ~98 px.
Uso: python art/src/hero_v2.py OUT_DIR   (gera hero_v2.svg, hero_v2_1x.png, hero_v2_4x.png)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgkit import Svg, blob, document, f, xform  # noqa: E402

INK = "#2B2329"
OUT_W = 2.5     # contorno da silhueta (px 1x)
IN_W = 1.75     # linhas internas
EYE_W = 1.15    # aro dos olhos: fino, como nas referências de jogo
C = {
    "skin": "#F2B98C", "skin_d": "#DA9468", "blush": "#EE8F7A",
    "hair": "#8C5434", "hair_d": "#653A23", "hair_l": "#A96B45",
    "tunic": "#F3E4C0", "tunic_d": "#D9C298",
    "cape": "#4F8C69", "cape_d": "#3B6F53", "cape_in": "#2F5944", "cape_l": "#6CA883",
    "belt": "#6B4029", "buckle": "#EAD9A6",
    "bag": "#B47445", "bag_d": "#8E5633",
    "glove": "#8C5737", "glove_d": "#6A3F26",
    "pants": "#6B4733", "pants_d": "#533629",
    "boot": "#9C6039", "boot_d": "#784629", "cuff": "#BA7D4D",
    "blade": "#E3E8E8", "blade_d": "#AEB9BE", "gold": "#EDBB4C", "gold_d": "#B98A2E", "grip": "#6B4029",
    "eye": "#FFFFFF", "pupil": "#2B2329",
}

# ---------------------------------------------------------------- formas (pose-base: idle olhando para baixo, 3/4 à direita)
BOOT_L = [(-16.5, -10), (-3, -10.5), (-2, -4), (-2.5, 0.5), (-9, 1.8), (-16, 1.2), (-17.8, -3.5)]
BOOT_R = [(2.5, -11.5), (15.5, -11), (17, -5), (16.5, -0.6), (10, 0.6), (3.5, -0.2), (1.8, -5)]
CUFF_L = [(-17.5, -14.5), (-2.2, -14.8), (-2, -9), (-17.8, -8.8)]
CUFF_R = [(1.8, -15.8), (16.4, -15.4), (16.8, -9.6), (2, -10)]
LEG_L = [(-15, -22), (-3, -22), (-3.5, -13), (-15.5, -13)]
LEG_R = [(2, -22), (14, -22), (14.5, -14), (2.5, -14)]
TORSO = [(-14, -47), (13, -47.5), (17.5, -38), (19, -24), (17, -18.5), (7, -17.2), (4.5, -20.5, "s"), (2, -17.2),
         (-15, -17.5), (-18.5, -22), (-18, -38)]
BELT = [(-18.6, -31.5), (18.6, -31.5), (19, -25.5), (-19, -25.5)]
BUCKLE = [(1, -32.6), (8.2, -32.6), (8.2, -24.4), (1, -24.4)]
STRAP = [(12.5, -46), (16, -44), (-11, -27.5), (-14.5, -30)]
BAG = [(-25, -32), (-11, -32.5), (-10, -21), (-12.5, -17.5), (-22.5, -17.5), (-25.8, -21)]
BAG_FLAP = [(-25.8, -33), (-10.4, -33.5), (-10.4, -25.6), (-17.5, -23.2), (-25.8, -25.6)]
CAPE_BACK = [(-17, -48), (16, -48.5), (23, -38), (27.5, -14), (21, -8.5, "s"), (16, -12.5), (9, -9.5, "s"),
             (-12, -10.5), (-22, -7, "s"), (-29, -11.5), (-36.5, -6.5, "s"), (-38, -20), (-32, -33), (-24, -42)]
COLLAR = [(-22, -41), (-17, -50.5), (0, -53.5), (17, -51), (21.5, -41.5), (12, -37.5), (1, -40.5), (-11, -37.5)]
ARM_L = [(-16.5, -44), (-23, -36), (-25.5, -29)]   # braço livre (lado esquerdo da tela)
ARM_R = [(16, -44), (22.5, -37), (24.5, -30)]      # braço da espada (o herói é canhoto, como na CA01)
FIST_L = (-26, -26.5)
FIST_R = (25, -27.5)
HEAD_SKIN = [(-21.5, -70), (-21, -60), (-16.5, -51.5), (-6, -46.5), (8, -46.2), (18.5, -51), (23, -60), (22.5, -71),
             (12, -84), (-10, -85)]
EAR = (-21.2, -61.5)

import math  # noqa: E402

HC = (1.0, -70.0)
# franja acima dos olhos com uma faixa de pele (pontas sobre os olhos liam como aro de óculos em 1x)
FRINGE = [(23.6, -57.5, "s"), (20, -64.5), (17, -73.5), (14.2, -69.6, "s"), (8.8, -75.4), (3.4, -70.4, "s"), (-1.6, -76),
          (-6.8, -70.9, "s"), (-11.4, -75), (-16, -65.5), (-21.6, -56.5, "s")]
# mechas: (ângulo central em graus, largura angular, raio relativo da ponta) — varridas no sentido horário
CLUMPS = [(168, 30, 1.10), (196, 30, 1.14), (224, 30, 1.16), (252, 30, 1.18), (281, 30, 1.17), (310, 30, 1.14),
          (338, 30, 1.10), (365, 30, 1.06)]
RX, RY = 25.0, 26.5


def hair_outline():
    """Contorno do cabelo: mechas com ombro arredondado e ponta curta varrida + franja na testa."""
    P = []
    for (ac, w, tip) in CLUMPS:
        for (da, rr, sharp) in ((-w / 2, 0.93, True), (-w / 6, 1.06, False), (w * 0.24, 1.0 + (tip - 1.0) * 0.72, True)):
            a = math.radians(ac + da)
            P.append((HC[0] + math.cos(a) * RX * rr, HC[1] + math.sin(a) * RY * rr, "s" if sharp else ""))
    P = [(x, y, t) if t else (x, y) for x, y, t in P]
    path = blob_open(P)
    return path + "L" + "L".join(f"{f(x)},{f(y)}" for x, y in _fringe_pts([P[0], P[-1]])) + "Z"


def blob_open(points) -> str:
    """Como blob(), mas aberto: começa no primeiro ponto e termina no último (pontas mantidas)."""
    Pp = [(p[0], p[1], len(p) > 2 and p[2] == "s") for p in points]
    d = [f"M{f(Pp[0][0])},{f(Pp[0][1])}"]
    for i in range(1, len(Pp)):
        x, y, sharp = Pp[i]
        px, py, _ = Pp[i - 1]
        mx, my = (px + x) / 2, (py + y) / 2
        if sharp or i == len(Pp) - 1:
            d.append(f"L{f(x)},{f(y)}")
        else:
            nx, ny, _ = Pp[i + 1]
            d.append(f"Q{f(x)},{f(y)} {f((x + nx) / 2)},{f((y + ny) / 2)}")
    return "".join(d)


def _fringe_pts(arc):
    """Amostra a franja (curva suave com pontas) entre o fim e o início do arco."""
    P = [(arc[-1][0], arc[-1][1], True)] + [(p[0], p[1], len(p) > 2) for p in FRINGE[1:-1]] + [(arc[0][0], arc[0][1], True)]
    out = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        # bezier quadrática com controle empurrado para cima (mecha côncava) entre pontas
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - (2.2 if (a[2] or b[2]) else 0.0)
        for k in range(1, 9):
            t = k / 8
            x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * mx + t * t * b[0]
            y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * my + t * t * b[1]
            out.append((x, y))
    return out


def sword(s: Svg, at) -> None:
    """Espada segura pela mão direita da tela, lâmina apontando para baixo-direita (repouso)."""
    g = Svg("sw")
    blade = [(5, -4.4), (27, -4.2), (34.5, 0, "s"), (27, 4.2), (5, 4.4)]
    g.path(blob([(-6.5, -2.4), (4, -2.4), (4, 2.4), (-6.5, 2.4)]), C["grip"], INK, IN_W)
    g.circle((-8.2, 0), 2.9, C["gold"], INK, IN_W)
    d = blob(blade)
    g.path(d, C["blade"])
    cid = g.clip(d)
    g.path(blob([(0, 0.2), (40, 0.2), (40, 6), (0, 6)]), C["blade_d"], clip=cid)
    g.path(d, stroke=INK, sw=IN_W + 0.4)
    g.path(blob([(3, -9.4, "s"), (6.2, -8.4), (6.2, 8.4), (3, 9.4, "s"), (1.4, 0)]), C["gold"], INK, IN_W)
    g.path("M4.4,-6L4.4,6", stroke=C["gold_d"], sw=1.0, op=0.8)
    s.group(g, f"translate({f(at[0])} {f(at[1])}) rotate(58)")


def shaded(s: Svg, d: str, base: str, shade: list | None = None, shade_col: str | None = None, line: float = IN_W,
           extra: list | None = None) -> None:
    s.path(d, base)
    if shade or extra:
        cid = s.clip(d)
        if shade:
            s.path(blob(shade), shade_col, clip=cid)
        for (pts, col, op) in (extra or []):
            s.path(blob(pts), col, op=op, clip=cid)
    s.path(d, stroke=INK, sw=line)


def silhouette(s: Svg, shapes: list[str], limbs: list[tuple[list, float]], circles: list[tuple[tuple, float]]) -> None:
    """Contorno externo único e mais grosso: tudo desenhado em tinta, alargado, por baixo das cores."""
    for d in shapes:
        s.path(d, INK, INK, OUT_W * 2)
    for pts, w in limbs:
        s.path("M" + "L".join(f"{f(x)},{f(y)}" for x, y in pts), stroke=INK, sw=w + OUT_W * 2)
    for c, r in circles:
        s.circle(c, r + OUT_W, INK)


def limb(s: Svg, pts, w: float, col: str, shade: str | None = None) -> None:
    d = "M" + "L".join(f"{f(x)},{f(y)}" for x, y in pts)
    s.path(d, stroke=INK, sw=w + IN_W * 2)
    s.path(d, stroke=col, sw=w)
    if shade:
        s.path(d, stroke=shade, sw=w * 0.38, extra='transform="translate(1.4 0.6)"', op=0.85)


BXS = 0.86   # estreita o corpo: em Ditto o corpo é mais estreito que a cabeça
HEAD_K = 1.1  # cabeça um pouco maior (≈56% da altura)
GAME_SCALE = 1.15  # render 1x do jogo


def X(pts, k: float = BXS):
    return [(p[0] * k, p[1]) + ((p[2],) if len(p) > 2 else ()) for p in pts]


def hero() -> Svg:
    s = Svg("p")
    cape, torso, belt, buckle = X(CAPE_BACK, 0.8), X(TORSO), X(BELT), X(BUCKLE)
    strap, bag, flap, collar = X(STRAP), X(BAG, 0.9), X(BAG_FLAP, 0.9), X(COLLAR, 0.92)
    legs = [X(LEG_L, 0.95), X(LEG_R, 0.95)]
    boots = [(X(BOOT_L, 0.95), X(CUFF_L, 0.95)), (X(BOOT_R, 0.95), X(CUFF_R, 0.95))]
    arm_l, arm_r = X(ARM_L, 0.84), X(ARM_R, 0.84)
    fist_l, fist_r = (FIST_L[0] * 0.83, FIST_L[1]), (FIST_R[0] * 0.83, FIST_R[1])
    shapes = [blob(cape)] + [blob(b) for b, _ in boots] + [blob(c) for _, c in boots] + [blob(l) for l in legs] + \
             [blob(torso), blob(bag), blob(collar)]
    silhouette(s, shapes, [(arm_l, 9.0), (arm_r, 9.0)], [(fist_l, 6.2), (fist_r, 6.2)])
    # capa (vista pelos lados; avesso escuro + barra rasgada)
    shaded(s, blob(cape), C["cape_d"], X([(8, -50), (32, -40), (30, -4), (10, -6)], 0.8), C["cape_in"],
           extra=[(X([(-40, -22), (-30, -38), (-21, -40), (-20, -24), (-26, -6)], 0.8), C["cape"], 1.0)])
    # pernas e botas
    for leg in legs:
        shaded(s, blob(leg), C["pants"], [(leg[0][0] + 7, -24), (leg[1][0] + 3, -24), (leg[1][0] + 3, -10), (leg[0][0] + 7, -10)], C["pants_d"])
    for b, cuff in boots:
        x0 = b[0][0]
        shaded(s, blob(b), C["boot"], [(x0 + 8.5, -13), (x0 + 22, -13), (x0 + 22, 4), (x0 + 8.5, 4)], C["boot_d"])
        shaded(s, blob(cuff), C["cuff"], [(x0 + 9.5, -17), (x0 + 22, -17), (x0 + 22, -8), (x0 + 9.5, -8)], C["boot"])
    # túnica, cinto, alça e bolsa (poucos detalhes: leitura em 1x)
    shaded(s, blob(torso), C["tunic"], X([(6, -49), (21, -40), (21, -14), (6, -14)]), C["tunic_d"])
    shaded(s, blob(belt), C["belt"], None, None)
    shaded(s, blob(buckle), C["buckle"], None, None)
    shaded(s, blob(strap), C["belt"], None, None)
    shaded(s, blob(bag), C["bag"], X([(-17, -34), (-9, -34), (-9, -15), (-17, -15)], 0.9), C["bag_d"])
    shaded(s, blob(flap), C["bag_d"], None, None)
    # braços com manga creme até o punho; luvas marrons
    limb(s, arm_l, 9.2, C["tunic"])
    sword(s, fist_r)
    limb(s, arm_r, 9.2, C["tunic"])
    for (c, fl) in ((fist_l, -1), (fist_r, 1)):
        fist = [(c[0] - 6, c[1] - 1), (c[0] - 4, c[1] - 5.6), (c[0] + 3.6, c[1] - 5.8), (c[0] + 6.1, c[1] - 1),
                (c[0] + 4.8, c[1] + 4.7), (c[0] - 4.5, c[1] + 4.9)]
        shaded(s, blob(fist), C["glove"], [(c[0] + 1.5, c[1] - 8), (c[0] + 8, c[1] - 8), (c[0] + 8, c[1] + 8), (c[0] + 1.5, c[1] + 8)], C["glove_d"])
        s.path(f"M{f(c[0] - 3.2 * fl)},{f(c[1] - 1.2)}Q{f(c[0] - 0.6 * fl)},{f(c[1] + 1.8)} {f(c[0] + 2.6 * fl)},{f(c[1] + 0.6)}", stroke=INK, sw=1.2)
    # gola da capa e broche
    shaded(s, blob(collar), C["cape"], X([(5, -56), (24, -48), (22, -36), (4, -38)], 0.92), C["cape_d"])
    s.circle((1.3, -42.4), 4.0, C["gold"], INK, IN_W)
    s.path("M1.3,-44.6Q2.9,-42.4 1.3,-40.2Q-0.3,-42.4 1.3,-44.6Z", C["cape_d"])

    # cabeça (grupo próprio, ampliado HEAD_K em torno do pescoço)
    h = Svg("hd")
    hair_d = hair_outline()
    silhouette(h, [blob(HEAD_SKIN), hair_d], [], [(EAR, 5.0)])
    h.ellipse(EAR, 5.0, 6.0, C["skin"], INK, IN_W)
    h.path(f"M{f(EAR[0] + 1.6)},{f(EAR[1] - 3)}Q{f(EAR[0] - 1.6)},{f(EAR[1])} {f(EAR[0] + 1.4)},{f(EAR[1] + 3)}", stroke=C["skin_d"], sw=1.4)
    shaded(h, blob(HEAD_SKIN), C["skin"], [(12, -80), (26, -70), (24, -48), (10, -44), (17, -56)], C["skin_d"])
    # olhos grandes de pupila preta lisa (sem brilho), quase encostados
    for (ex, ey, rx, ry, px) in ((-4.4, -60.0, 6.1, 7.3, 1.7), (10.5, -60.2, 5.6, 7.0, 1.5)):
        # aro fino (o aro grosso + sobrancelha liam como óculos em 1x — autoavaliação V2.1)
        h.ellipse((ex, ey), rx, ry, C["eye"], INK, EYE_W)
        h.ellipse((ex + px, ey + 1.0), 3.7, 4.6, C["pupil"])
    h.ellipse((-12.4, -53.2), 3.0, 1.6, C["blush"], op=0.38)
    h.path("M3.8,-56.4Q7.0,-55.8 5.6,-53.4", stroke=C["skin_d"], sw=1.8)
    h.path("M0.6,-50.8Q4.4,-48.6 8.6,-51.8", stroke=INK, sw=1.8)
    h.path("M8.0,-52.8Q9.2,-51.8 8.9,-50.6", stroke=INK, sw=1.3)
    shaded(h, hair_d, C["hair"], [(8, -106), (36, -90), (34, -54), (20, -57), (21, -75), (12, -80)], C["hair_d"],
           extra=[([(-34, -76), (-26, -80), (-19, -68), (-24, -55)], C["hair_d"], 0.85)])
    for (ac, w, tip) in CLUMPS[2:-2]:
        a = math.radians(ac - w / 2)
        x0, y0 = HC[0] + math.cos(a) * RX * 0.93, HC[1] + math.sin(a) * RY * 0.93
        a2 = math.radians(ac - w / 2 + 14)
        x1, y1 = HC[0] + math.cos(a2) * RX * 0.74, HC[1] + math.sin(a2) * RY * 0.74
        h.path(f"M{f(x0)},{f(y0)}Q{f((x0 + x1) / 2 + 1)},{f((y0 + y1) / 2)} {f(x1)},{f(y1)}", stroke=INK, sw=IN_W)
    s.group(h, f"translate(1 -46) scale({HEAD_K}) translate(-1 46)")
    return s


def render(out_dir: Path) -> dict:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    from asset_forge import svg_to_png_bytes  # noqa: E402
    W, H, PX, PY = 128, 128, 62, 117
    body = Svg("r")
    body.group(hero(), f"translate({PX} {PY})")
    svg = document(W, H, body.body())
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "hero_v2.svg").write_text(svg, encoding="utf-8")
    # escala de jogo: 1,15 → herói ≈ 120 px em 1920×1080 (presença na tela comparável às referências)
    (out_dir / "hero_v2_1x.png").write_bytes(svg_to_png_bytes(svg, GAME_SCALE, 4))
    (out_dir / "hero_v2_4x.png").write_bytes(svg_to_png_bytes(svg, 4.0, 2))
    return {"size": [round(W * GAME_SCALE), round(H * GAME_SCALE)], "pivot": [round(PX * GAME_SCALE), round(PY * GAME_SCALE)],
            "height_px": round(104 * GAME_SCALE)}


def build(ctx):
    W, H, PX, PY = 128, 128, 62, 117
    body = Svg("r")
    body.group(hero(), f"translate({PX} {PY})")
    return {"hero_v2": {"svg": document(W, H, body.body()), "meta": {"ss": 4, "pivot": [PX, PY]}}}


if __name__ == "__main__":
    print(render(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
