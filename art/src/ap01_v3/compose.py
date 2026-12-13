"""AP01 V3.0 — protagonista de jogo derivado da concept art CA01 homologada (método híbrido).

Etapas: máscara de recorte da CA01 → estilização na resolução nativa (cor chapada + máscara de tinta)
→ reproporção modular (cabeça 1:1, corpo reduzido e alargado) → tinta de espessura uniforme → contorno externo.
Nenhum pixel de terceiros é usado; Ditto serve só de comparação visual.

Uso (ambiente de arte separado, ver reports/visual_audit/AP01_V3/AP01_V3_relatorio.md):
    .venv-art/bin/python art/src/ap01_v3/compose.py art/specs/AP01_V3
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize, remove_small_objects

ROOT = Path(__file__).resolve().parents[3]
OUTD = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "art/specs/AP01_V3"
# parâmetros homologáveis: corpo ×0,56 na altura e ×0,68 na largura; tinta interna 11 px e contorno 25 px na escala da CA01
K_BODY, IN_R, OUT_R, KX = 0.56, 11, 25, 0.68
INK = np.array([36, 28, 34], np.uint8)
src = np.array(Image.open(ROOT / "references/CA/CA01.png").convert("RGB"))
a = np.array(Image.open(ROOT / "art/specs/AP01_V3/ca01_alpha.png").convert("L")).astype(np.float32)
H, W = a.shape
m = (a > 110).astype(np.uint8)
sw = Image.new("L", (W, H), 0); d = ImageDraw.Draw(sw)
d.polygon([(780, 770), (985, 600), (1018, 590), (1005, 628), (805, 800)], fill=1)
d.polygon([(760, 740), (800, 725), (885, 830), (860, 850)], fill=1)
d.polygon([(700, 880), (760, 860), (770, 930), (715, 940)], fill=1)
m = np.maximum(m, np.array(sw))
m[1200:1310, 560:830] = np.maximum(m[1200:1310, 560:830], (a[1200:1310, 560:830] > 25).astype(np.uint8))
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))

# 1) estilização nativa: cor chapada + máscara de tinta
flat = cv2.pyrMeanShiftFiltering(src, 18, 32)
flat = cv2.bilateralFilter(flat, 9, 50, 9)
Z = flat[m > 0].reshape(-1, 3).astype(np.float32)
_, lab, cen = cv2.kmeans(Z, 13, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5), 3, cv2.KMEANS_PP_CENTERS)
cen = cen.astype(np.uint8)
q = flat.copy(); q[m > 0] = cen[lab.flatten()]
q = cv2.medianBlur(cv2.medianBlur(q, 17), 11)
# branco dos olhos e lâmina: tons puros (não se fundem com o creme da túnica)
lumsrc = src.astype(np.float32).mean(2)
eyes = np.zeros((H, W), bool); eyes[300:420, 480:700] = True
q[eyes & (lumsrc > 200) & (m > 0)] = (250, 248, 244)
blade = np.array(sw) > 0
q[blade & (lumsrc > 150)] = (226, 230, 232)
q[blade & (lumsrc <= 150) & (lumsrc > 95) & (np.abs(src[..., 0].astype(int) - src[..., 2].astype(int)) < 30)] = (160, 168, 176)
cen = np.vstack([cen, np.array([(250, 248, 244), (226, 230, 232), (160, 168, 176)], np.uint8)])
lum = cv2.medianBlur(src, 5).astype(np.float32).mean(2)
ink = remove_small_objects((lum < 68) & (m > 0), max_size=140, connectivity=2)
# alisa a máscara de tinta sem apagar linhas finas (boca, dedos)
ink = (cv2.GaussianBlur(ink.astype(np.float32), (0, 0), 1.2) > 0.38).astype(np.uint8)
ink = remove_small_objects(ink > 0, max_size=140, connectivity=2).astype(np.uint8)

def snap(img, mask):
    """reprojeta cada pixel no tom mais próximo da paleta (mantém cor chapada após reescala)."""
    px = img[mask > 0].astype(np.int32)
    dd = ((px[:, None, :] - cen[None, :, :].astype(np.int32)) ** 2).sum(2)
    out = img.copy(); out[mask > 0] = cen[dd.argmin(1)]
    return out

yy = np.arange(H)[:, None]
CW, CH, OX = 1400, 1500, 150
AX, AY = 575.0, 522.0
def layer(sel, k):
    kx, ky = (k, k) if not isinstance(k, tuple) else k
    al = (m * sel).astype(np.uint8) * 255
    col = Image.fromarray(np.dstack([q, al]), "RGBA")
    ik = Image.fromarray((ink * sel * 255).astype(np.uint8), "L")
    if (kx, ky) != (1.0, 1.0):
        sz = (round(W * kx), round(H * ky))
        col = col.resize(sz, Image.LANCZOS); ik = ik.resize(sz, Image.BOX)
    pos = (round(OX + AX - AX * kx), round(AY - AY * ky))
    C = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); C.alpha_composite(col, pos)
    I = Image.new("L", (CW, CH), 0); I.paste(ik, pos)
    return np.array(C), np.array(I)

cb, ib = layer((yy >= 500).astype(np.uint8), (KX, K_BODY))
ch, ih = layer((yy < 515).astype(np.uint8), 1.0)
# cabeça sobre o corpo
ah = ch[..., 3:4].astype(np.float32) / 255
comp = (ch[..., :3] * ah + cb[..., :3] * (1 - ah)).astype(np.uint8)
alpha = np.maximum(ch[..., 3], cb[..., 3])
mk = (alpha > 127).astype(np.uint8)
inkm = np.where(ch[..., 3] > 127, ih > 100, ib > 60) & (mk > 0)
comp = snap(comp, mk)
# tinta uniforme: esqueleto + traço de raio fixo; massas escuras (pupilas) ficam cheias
sk = remove_small_objects(skeletonize(inkm), max_size=60, connectivity=2)
inkw = cv2.dilate(sk.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (IN_R, IN_R)))
# massas escuras cheias só na cabeça (pupilas, sombra do cabelo); no corpo viram salpicos
solid = cv2.morphologyEx(inkm.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (IN_R + 6, IN_R + 6)))
solid = solid * (ch[..., 3] > 127)
# massas pretas só nos olhos (pupilas); sombra escura do cabelo vira tom de cabelo, não tinta
eyebox = np.zeros_like(solid); eyebox[300:420, OX + 480:OX + 700] = 1
hairdark = (solid > 0) & (eyebox == 0)
solid = solid * eyebox
# sem rabisco de esqueleto dentro das massas de sombra do cabelo
inkw[cv2.erode(hairdark.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0] = 0
inkall = ((inkw > 0) | (solid > 0)) & (mk > 0)
ring = cv2.dilate(mk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (OUT_R, OUT_R)))
# bordas suaves (antisserrilhado) na tinta e no contorno externo
soft = cv2.GaussianBlur((inkall | ((ring > 0) & (mk == 0))).astype(np.float32), (0, 0), 1.1)
fill = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 1.1)
col = comp.astype(np.float32) * (1 - soft[..., None]) + INK.astype(np.float32) * soft[..., None]
ra = cv2.GaussianBlur((ring > 0).astype(np.float32), (0, 0), 1.1)
comp = np.clip(col, 0, 255).astype(np.uint8)
HAIR_D = np.array([92, 52, 40], np.uint8)
hd = hairdark & ~(inkw > 0)
comp[hd] = HAIR_D
comp[(ring > 0) & (mk == 0)] = INK
out = Image.fromarray(np.dstack([comp, (np.maximum(ra, fill) * 255).astype(np.uint8)]), "RGBA")
out = out.crop(out.getbbox())
OUTD.mkdir(parents=True, exist_ok=True)
out.save(OUTD / "hero_v3_full.png")
h = 120; w = round(out.width * h / out.height)            # 120 px de altura em 1920×1080
one = out.resize((w, h), Image.LANCZOS); one.save(OUTD / "hero_v3_1x.png")
al = np.array(one.getchannel("A")); ys, xs = np.nonzero(al[-12:] > 128)
try:   # vetor editável (curvas Bézier orgânicas) a partir do render final
    import vtracer
    vtracer.convert_file(str(OUTD / "hero_v3_full.png"), str(OUTD / "hero_v3.svg"),
                         vtracer.Config(filter_speckle=6, color_precision=7, layer_difference=12, corner_threshold=60,
                                        length_threshold=4.0, splice_threshold=45, path_precision=3))
except ImportError:
    print("vtracer ausente: SVG não gerado")
print({"full": out.size, "1x": (w, h), "pivot_1x": (int(xs.mean()), h - 2)})
