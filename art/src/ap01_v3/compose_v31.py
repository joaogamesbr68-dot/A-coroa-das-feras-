"""AP01 V3.1 — refinamento da V3.0 (direção aprovada pelo proprietário em 2026-12-13).

Mesmo método da V3.0 (derivado da CA01 homologada). A V3.0 continua reproduzível por art/src/ap01_v3/compose.py.
Ajustes pedidos e onde são feitos:
  1. cabeça levemente menor ............ KH (0,90) e tronco mais alto/largo (KT)
  2. olhos integrados ao estilo de jogo  aro de tinta fechado em volta do branco, branco levemente quente
  3. mãos/luvas/antebraços simples ..... luvas em dois tons, sem linhas internas
  4. espada elegante ................... espada redesenhada em vetor (lâmina reta de dois tons, guarda e pomo dourados)
  5. pernas e botas naturais ........... pernas em camada própria (KL): mais juntas e mais curtas
  6. detalhes internos simplificados ... medalhão liso, sem costuras em "x" nem marcas pequenas no corpo
  7. leitura top-down .................. pernas encurtadas (escorço visto de cima) e pés assentados na linha do chão
Uso:  .venv-art/bin/python art/src/ap01_v3/compose_v31.py art/specs/AP01_V31
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from skimage.morphology import remove_small_objects, skeletonize

ROOT = Path(__file__).resolve().parents[3]
OUTD = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "art/specs/AP01_V31"
IN_R, OUT_R = 11, 25
KH = 0.90                 # cabeça (V3.0: 1,0)
KT = (0.70, 0.62)         # tronco: largura, altura (V3.0: 0,68 × 0,56)
KL = (0.62, 0.52)         # pernas: largura, altura — mais curtas que o tronco (escorço top-down)
INK = np.array([36, 28, 34], np.uint8)
EYE_W = (244, 238, 228)
STEEL_L, STEEL_D = (222, 228, 232), (174, 184, 196)
GOLD, GOLD_D, GRIP = (226, 178, 72), (178, 128, 52), (104, 62, 44)

src = np.array(Image.open(ROOT / "references/CA/CA01.png").convert("RGB"))
a = np.array(Image.open(ROOT / "art/specs/AP01_V3/ca01_alpha.png").convert("L")).astype(np.float32)
H, W = a.shape
lumsrc = src.astype(np.float32).mean(2)


def poly_mask(pts):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon([tuple(map(float, p)) for p in pts], fill=1)
    return np.array(im).astype(bool)


def disc(c, r):
    yy, xx = np.ogrid[:H, :W]
    return (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r


def edge(mask, w=5):
    mk = mask.astype(np.uint8)
    return (mk - cv2.erode(mk, np.ones((w, w), np.uint8))) > 0


m = (a > 110).astype(np.uint8)
m[1200:1310, 560:830] = np.maximum(m[1200:1310, 560:830], (a[1200:1310, 560:830] > 25).astype(np.uint8))
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))

# geometria da espada da CA01 (coordenadas nativas)
G = np.array([823.0, 787.0]); T = np.array([1019.0, 585.0]); POM = np.array([727.0, 903.0])
u = (T - G) / np.linalg.norm(T - G); n = np.array([-u[1], u[0]])
if n[0] < 0: n = -n
FIST = [(694, 776), (782, 779), (842, 804), (846, 862), (802, 887), (731, 887), (690, 849)]
GLOVE_L = [(260, 785), (300, 770), (345, 775), (367, 805), (375, 865), (365, 905), (335, 950), (295, 947), (270, 905), (262, 840)]
fist = poly_mask(FIST)

def rect(p0, p1, hw):
    return [p0 - n * hw, p1 - n * hw, p1 + n * hw, p0 + n * hw]

old_sword = (poly_mask(rect(G - u * 20, T + u * 18, 44))
             | poly_mask([G - n * 78 - u * 28, G + n * 78 - u * 28, G + n * 78 + u * 28, G - n * 78 + u * 28])
             | disc(POM, 27) | poly_mask(rect(POM, G, 18)))
m[old_sword & ~fist] = 0

# 1) estilização nativa (igual à V3.0)
flat = cv2.pyrMeanShiftFiltering(src, 18, 32)
flat = cv2.bilateralFilter(flat, 9, 50, 9)
Z = flat[m > 0].reshape(-1, 3).astype(np.float32)
_, lab, cen = cv2.kmeans(Z, 13, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5), 3, cv2.KMEANS_PP_CENTERS)
cen = cen.astype(np.uint8)
q = flat.copy(); q[m > 0] = cen[lab.flatten()]
q = cv2.medianBlur(cv2.medianBlur(q, 17), 11)
lum = cv2.medianBlur(src, 5).astype(np.float32).mean(2)
ink = remove_small_objects((lum < 68) & (m > 0), max_size=140, connectivity=2)
ink = (cv2.GaussianBlur(ink.astype(np.float32), (0, 0), 1.2) > 0.38)
ink = remove_small_objects(ink, max_size=140, connectivity=2)
extra = [EYE_W, STEEL_L, STEEL_D, GOLD, GOLD_D, GRIP]

# 2) olhos: branco quente com aro de tinta fechado (a CA01 deixa o branco encostar na pele)
eyebox = np.zeros((H, W), bool); eyebox[300:420, 480:700] = True
E = (eyebox & (lumsrc > 200) & (m > 0)).astype(np.uint8)
E = cv2.morphologyEx(cv2.morphologyEx(E, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
q[E] = EYE_W
ink |= edge(E, 7)

def two_tone(pm, ref, tol, pct, smooth, dark=0.74, clear_ink=None):
    """Material em dois tons chapados (base + uma sombra), sem manchas de textura."""
    gl = pm & (np.abs(q.astype(np.int32) - np.asarray(ref)).sum(2) < tol)
    gl = cv2.morphologyEx(gl.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    thr = np.percentile(lumsrc[gl], pct)
    sh = cv2.medianBlur(((lumsrc < thr) & gl).astype(np.uint8) * 255, smooth) > 127
    base = tuple(int(v) for v in np.median(q[gl & ~sh].reshape(-1, 3), axis=0))
    shade = tuple(int(v * dark) for v in base)
    q[gl] = base; q[gl & sh] = shade; extra.extend([base, shade])
    if clear_ink:
        ink[cv2.erode(gl.astype(np.uint8), np.ones((clear_ink, clear_ink), np.uint8)) > 0] = False
    return gl

# 3) luvas: dois tons chapados, sem linhas internas
for P in (GLOVE_L, FIST):
    pm = poly_mask(P) & (m > 0)
    core = cv2.erode(pm.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
    two_tone(pm, np.median(q[core].reshape(-1, 3), axis=0), 120, 38, 21, clear_ink=15)

# túnica e calça: dois tons (a textura de sujeira da CA01 virava manchas em 1x)
band = (m > 0) & (np.mgrid[:H, :W][0] >= 540)
two_tone(band & (np.mgrid[:H, :W][0] < 1000), (236, 220, 184), 110, 22, 45, dark=0.86)
two_tone(band & (np.mgrid[:H, :W][0] >= 960) & (np.mgrid[:H, :W][0] < 1110), (112, 66, 50), 90, 40, 25, dark=0.78)

# 4) medalhão liso (o emblema some em 1x) e dourado de volta
MED_C, MED_R = (550, 870), 38
md = disc(MED_C, MED_R)
q[md] = GOLD
q[md & ~disc((MED_C[0] - 8, MED_C[1] - 8), MED_R)] = GOLD_D
ink[disc(MED_C, MED_R + 12)] = False; ink |= edge(md, 6); m[md] = 1
q[disc(MED_C, MED_R + 12) & ~md & (np.abs(q.astype(np.int32) - (236, 220, 184)).sum(2) < 160)] = q[MED_C[1] - MED_R - 20, MED_C[0]]

# 5) espada nova (vetor supersampled): punho e pomo sob o punho fechado; guarda e lâmina por cima
SS = 4
def raster(draw_fn):
    im = Image.new("L", (W * SS, H * SS), 0); draw_fn(ImageDraw.Draw(im), SS)
    return np.array(im.resize((W, H), Image.BOX)) > 127

L, HW, TAPER = 296.0, 23.0, 70.0
def blade_pts(side):
    p0, p1, tip = G + u * 12, G + u * (L - TAPER), G + u * L
    if side == "all": return [p0 - n * HW, p1 - n * HW, tip, p1 + n * HW, p0 + n * HW]
    if side == "+": return [p0, p1, tip, p1 + n * HW, p0 + n * HW]
    return [p0 - n * HW, p1 - n * HW, tip, p1, p0]
poly = lambda pts: (lambda d, s: d.polygon([(float(x * s), float(y * s)) for x, y in pts], fill=255))
grip = raster(poly(rect(G - u * 128, G - u * 4, 9.5)))
pomo = raster(lambda d, s: d.ellipse([(POM[0] - 14.5) * s, (POM[1] - 14.5) * s, (POM[0] + 14.5) * s, (POM[1] + 14.5) * s], fill=255))
GH, GT = 54.0, 13.0
guard = raster(poly([G - n * GH - u * GT, G + n * GH - u * GT, G + n * GH + u * GT, G - n * GH + u * GT]))
guard |= raster(lambda d, s: [d.ellipse([(c[0] - GT) * s, (c[1] - GT) * s, (c[0] + GT) * s, (c[1] + GT) * s], fill=255) for c in (G - n * GH, G + n * GH)])
blade = raster(poly(blade_pts("all")))
blade_dark = raster(poly(blade_pts("+")))
under = (grip | pomo) & ~fist
q[under & grip] = GRIP; q[pomo & ~fist] = GOLD
q[guard] = GOLD; q[guard & (np.einsum("ijk,k->ij", np.dstack(np.mgrid[:H, :W][::-1]).astype(np.float32) - G, n) > GH * 0.35)] = GOLD_D
q[blade] = STEEL_L; q[blade & blade_dark] = STEEL_D
sword = under | guard | blade
m[sword] = 1
ink[sword & ~fist] = False
# contorno interno só onde a espada encosta no próprio personagem; contra o fundo, o contorno externo basta
near_bg = cv2.dilate((m == 0).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
ink |= (edge(blade, 6) | edge(guard, 6) | (edge(pomo, 6) & ~fist) | (edge(grip, 6) & ~fist)) & ~near_bg

cen = np.vstack([cen, np.array(extra, np.uint8)])
def snap(img, mask):
    px = img[mask > 0].astype(np.int32)
    dd = ((px[:, None, :] - cen[None, :, :].astype(np.int32)) ** 2).sum(2)
    out = img.copy(); out[mask > 0] = cen[dd.argmin(1)]
    return out

# 6) reproporção modular em três camadas: pernas → tronco → cabeça
yy, xx = np.mgrid[:H, :W]
NECK = np.array([575.0, 522.0]); HIP = np.array([575.0, 990.0])
CW, CH, OX = 1400, 1500, 150
NECK_C = np.array([OX + NECK[0], NECK[1]])
HIP_C = NECK_C + (HIP - NECK) * np.array(KT)
legs_sel = (yy >= 985) & ((xx >= 300) | (yy >= 1085))   # a bota esquerda vai até x≈280: inteira na camada das pernas
tail_sel = (yy >= 985) & ~legs_sel           # ponta da capa: acompanha o escorço das pernas
torso_sel = (yy >= 500) & ~legs_sel & ~tail_sel
head_sel = yy < 515

def layer(sel, kx, ky, anc_n, anc_c):
    al = (m * sel).astype(np.uint8) * 255
    col = Image.fromarray(np.dstack([q, al]), "RGBA")
    ik = Image.fromarray((ink & sel).astype(np.uint8) * 255, "L")
    if (kx, ky) != (1.0, 1.0):
        sz = (round(W * kx), round(H * ky))
        col = col.resize(sz, Image.LANCZOS); ik = ik.resize(sz, Image.BOX)
    pos = (round(anc_c[0] - anc_n[0] * kx), round(anc_c[1] - anc_n[1] * ky))
    C = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); C.alpha_composite(col, pos)
    I = Image.new("L", (CW, CH), 0); I.paste(ik, pos)
    return np.array(C), np.array(I)

cl, il = layer(legs_sel, KL[0], KL[1], HIP, HIP_C)
cc, ic = layer(tail_sel, KT[0], KL[1], HIP, HIP_C)
ct, it = layer(torso_sel, KT[0], KT[1], NECK, NECK_C)
ch, ih = layer(head_sel, KH, KH, NECK, NECK_C)
comp = np.zeros((CH, CW, 3), np.float32)
for c in (cc, cl, ct, ch):
    al = (c[..., 3:4] > 127).astype(np.float32)   # alfa duro entre camadas: sem costura escura na emenda
    comp = c[..., :3] * al + comp * (1 - al)
comp = comp.astype(np.uint8)
alpha = np.maximum.reduce([cc[..., 3], cl[..., 3], ct[..., 3], ch[..., 3]])
mk = (alpha > 127).astype(np.uint8)
top_h, top_t = ch[..., 3] > 127, ct[..., 3] > 127
top_l = cl[..., 3] > 127
inkm = np.where(top_h, ih > 100, np.where(top_t, it > 60, np.where(top_l, il > 60, ic > 60))) & (mk > 0)
comp = snap(comp, mk)

# tinta uniforme; no corpo, marcas pequenas (costuras em "x", rasgos miúdos) somem
sk = skeletonize(inkm)
sk = remove_small_objects(sk, max_size=60, connectivity=2)
lab_n, lab_im = cv2.connectedComponents(sk.astype(np.uint8), connectivity=8)
sizes = np.bincount(lab_im.ravel())
small_body = (sizes[lab_im] < 95) & ~top_h & sk
sk = sk & ~small_body
inkw = cv2.dilate(sk.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (IN_R, IN_R)))
solid = cv2.morphologyEx(inkm.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (IN_R + 6, IN_R + 6)))
solid = solid * top_h
ex0, ey0 = NECK_C + (np.array([480, 300]) - NECK) * KH
ex1, ey1 = NECK_C + (np.array([700, 420]) - NECK) * KH
eyeb = np.zeros_like(solid); eyeb[int(ey0):int(ey1), int(ex0):int(ex1)] = 1
hairdark = (solid > 0) & (eyeb == 0)
solid = solid * eyeb
inkw[cv2.erode(hairdark.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0] = 0
inkall = ((inkw > 0) | (solid > 0)) & (mk > 0)
ring = cv2.dilate(mk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (OUT_R, OUT_R)))
soft = cv2.GaussianBlur((inkall | ((ring > 0) & (mk == 0))).astype(np.float32), (0, 0), 1.1)
fill = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 1.1)
col = comp.astype(np.float32) * (1 - soft[..., None]) + INK.astype(np.float32) * soft[..., None]
ra = cv2.GaussianBlur((ring > 0).astype(np.float32), (0, 0), 1.1)
comp = np.clip(col, 0, 255).astype(np.uint8)
comp[hairdark & ~(inkw > 0)] = (92, 52, 40)
comp[(ring > 0) & (mk == 0)] = INK
out = Image.fromarray(np.dstack([comp, (np.maximum(ra, fill) * 255).astype(np.uint8)]), "RGBA")
out = out.crop(out.getbbox())
OUTD.mkdir(parents=True, exist_ok=True)
out.save(OUTD / "hero_v31_full.png")
h = 120; w = round(out.width * h / out.height)            # 120 px de altura em 1920×1080
one = out.resize((w, h), Image.LANCZOS); one.save(OUTD / "hero_v31_1x.png")
al1 = np.array(one.getchannel("A")); ys, xs = np.nonzero(al1[-12:] > 128)
try:
    import vtracer
    vtracer.convert_file(str(OUTD / "hero_v31_full.png"), str(OUTD / "hero_v31.svg"),
                         vtracer.Config(filter_speckle=6, color_precision=7, layer_difference=12, corner_threshold=60,
                                        length_threshold=4.0, splice_threshold=45, path_precision=3))
except ImportError:
    print("vtracer ausente: SVG não gerado")
print({"full": out.size, "1x": (w, h), "pivot_1x": (int(xs.mean()), h - 2)})
