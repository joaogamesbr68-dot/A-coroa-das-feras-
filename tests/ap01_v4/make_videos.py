"""Monta os vídeos E01–E05 do AP01 V4.0 a partir de gravações REAIS do jogo (Godot --write-movie).

Nada aqui desenha o herói: os quadros vêm das gravações 1920×1080 do jogo rodando os replays
(tests/ap01_v4/*.replay.json). Este script só recorta, rotula, junta painéis e codifica (ffmpeg).
Nos painéis "1:1" cada pixel é um pixel da tela 1920×1080; nos painéis "2×" o recorte foi ampliado
para inspeção (o jogo não é ampliado).

Uso (Python com Pillow e numpy; ffmpeg no PATH):
  python tests/ap01_v4/make_videos.py --show-v4 show_v4.avi --show-mp01 show_mp01.avi \
      --demo e04_demo.avi --replay tests/ap01_v4/showcase_b01.replay.json --trace show_trace.csv --out DIR
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# a câmera fica em (x, y-40) do herói: com a câmera livre, o pivô (pé) do herói fica em (960, 580) na tela
PIV = (960, 580)
BOX = (640, 300, 1280, 780)          # região extraída das gravações (640×480) em volta do herói
PX, PY = PIV[0] - BOX[0], PIV[1] - BOX[1]
BG = (24, 22, 26)


def sh(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def extract(avi: Path, d: Path):
    """decodifica a gravação inteira, recortada em BOX, para PNGs numerados a partir de 0."""
    if d.exists() and any(d.iterdir()):
        return
    d.mkdir(parents=True, exist_ok=True)
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    sh(["ffmpeg", "-y", "-i", str(avi), "-vf", f"crop={w}:{h}:{BOX[0]}:{BOX[1]}",
        "-start_number", "0", str(d / "f%05d.png")])


def movie_offset(avi: Path, trace: Path) -> int:
    """quadro da gravação = tick do replay + deslocamento. Âncora: 1º tick em que a câmera sai do limite
    inferior do mapa (y-40 < 1664-540) e o cenário inteiro começa a rolar."""
    t_cam = None
    for line in trace.read_text().splitlines()[1:]:
        c = line.split(",")
        if float(c[3]) - 40 < 1664 - 540:
            t_cam = int(c[0]); break
    p = subprocess.run(["ffmpeg", "-i", str(avi), "-frames:v", "240", "-vf", "scale=240:135,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(p, np.uint8).reshape(-1, 135, 240).astype(np.int16)
    # topo da tela (árvores): só muda quando a câmera rola
    diff = np.abs(np.diff(fr[:, :40, :], axis=0)).mean(axis=(1, 2))
    f_cam = int(np.argmax(diff > 1.5)) + 1
    return f_cam - t_cam


def frames(d: Path, f0: int, n: int):
    return [Image.open(d / f"f{f0 + i:05d}.png").convert("RGB") for i in range(n)]


def crop_hero(im, w, h, up):
    """recorte w×h com o pé do herói a `up` px da borda de baixo, centrado em x."""
    x0, y0 = PX - w // 2, PY + up - h
    return im.crop((x0, y0, x0 + w, y0 + h))


def label(im, text, size=18):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    d.rectangle((0, 0, im.width, size + 10), fill=BG)
    d.text((8, 4), text, font=f, fill=(240, 232, 214))
    return im


def grid(rows, title=None, pad=6):
    """rows: lista de listas de imagens (mesmo tamanho por linha) -> imagem única."""
    W = max(sum(i.width for i in r) + pad * (len(r) + 1) for r in rows)
    H = sum(max(i.height for i in r) + pad for r in rows) + pad + (34 if title else 0)
    out = Image.new("RGB", (W, H), BG)
    y = pad
    if title:
        label(out, title, 20); y += 34
    for r in rows:
        x = pad
        for i in r:
            out.paste(i, (x, y)); x += i.width + pad
        y += max(i.height for i in r) + pad
    return out


def encode(seq, out: Path, fps=60, gif=True, gif_scale=1.0):
    tmp = out.with_suffix(".frames")
    shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    for i, im in enumerate(seq):
        if im.width % 2 or im.height % 2:
            im = im.crop((0, 0, im.width - im.width % 2, im.height - im.height % 2))
        im.save(tmp / f"{i:05d}.png")
    sh(["ffmpeg", "-y", "-framerate", str(fps), "-i", str(tmp / "%05d.png"), "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow", str(out.with_suffix(".mp4"))])
    if gif:
        sc = f",scale=iw*{gif_scale}:-1:flags=lanczos" if gif_scale != 1.0 else ""
        sh(["ffmpeg", "-y", "-framerate", str(fps), "-i", str(tmp / "%05d.png"), "-vf",
            f"fps=50{sc},split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none",
            "-loop", "0", str(out.with_suffix(".gif"))])
    shutil.rmtree(tmp)


def zoom(im, k=2):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show-v4", required=True); ap.add_argument("--show-mp01", required=True)
    ap.add_argument("--demo", required=True); ap.add_argument("--replay", required=True)
    ap.add_argument("--trace", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=None)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    work = Path(a.work or out / "_work")
    marks = json.loads(Path(a.replay).read_text())["marks"]
    v4, mp = work / "v4", work / "mp01"
    extract(Path(a.show_v4), v4); extract(Path(a.show_mp01), mp)
    off = movie_offset(Path(a.show_v4), Path(a.trace))
    off_mp = movie_offset(Path(a.show_mp01), Path(a.trace))
    log = {"offset_v4": off, "offset_mp01": off_mp, "marks": marks}
    F = lambda t: t + off

    # E01 — parado, quatro direções, 216 ticks (3 ciclos de 72 ticks; a piscada entra no 3º)
    names = [("idle_front", "frente"), ("idle_side", "lado (direita)"),
             ("idle_left", "lado (esquerda, espelhado)"), ("idle_back", "costas")]
    segs = [frames(v4, F(marks[k] + 24), 216) for k, _ in names]
    seq = []
    for i in range(216):
        real = [label(crop_hero(s[i], 236, 210, 34), t, 14) for s, (_, t) in zip(segs, names)]
        big = [zoom(crop_hero(s[i], 118, 150, 18)) for s in segs]
        seq.append(grid([real, big], "E01 — PARADO (captura do jogo; linha de cima 1:1, de baixo 2×)"))
    encode(seq, out / "E01_idle")

    # E02 — corrida: laço com retas, diagonais e mudanças de direção; câmera segue o herói
    n = marks["run_end"] - marks["run"]
    s = frames(v4, F(marks["run"]), n)
    seq = [grid([[label(im.copy(), "1:1 (pixels da tela 1920×1080)", 14),
                  label(zoom(crop_hero(im, 240, 240, 40)), "2× (inspeção)", 14)]],
                "E02 — CORRIDA EM 8 DIREÇÕES (captura do jogo)") for im in s]
    encode(seq, out / "E02_run", gif_scale=0.6)

    # E03 — golpe 1 + golpe 2 nas quatro direções, tempo real; e o golpe lateral a 1/4 de velocidade
    names = [("attack_side", "direita"), ("attack_left", "esquerda"), ("attack_front", "frente (baixo)"),
             ("attack_back", "costas (cima)")]
    segs = [frames(v4, F(marks[k] + 8), 80) for k, _ in names]
    seq = []
    for i in range(80):
        real = [label(crop_hero(s[i], 300, 250, 60), t, 14) for s, (_, t) in zip(segs, names)]
        big = [zoom(crop_hero(s[i], 150, 170, 30)) for s in segs]
        seq.append(grid([real, big], "E03 — GOLPE 1 + GOLPE 2 (captura do jogo; 1:1 em cima, 2× embaixo)"))
    encode(seq, out / "E03_attack", gif_scale=0.7)
    slow = []
    for im in segs[0][:64]:
        f = grid([[label(zoom(crop_hero(im, 300, 220, 50)), "direita, 2×, 1/4 da velocidade", 14)]],
                 "E03 — GOLPE EM CÂMERA LENTA (cada tick do jogo repetido 4×)")
        slow += [f] * 4
    encode(slow, out / "E03_attack_lento", gif_scale=0.6)

    # E05 — mesmo replay, mesmo trecho: herói provisório do MP01 × AP01 V4.0
    t0, t1 = marks["run"], marks["dodge"]
    a_ = frames(mp, t0 + off_mp, t1 - t0); b_ = frames(v4, F(t0), t1 - t0)
    seq = []
    for x, y in zip(a_, b_):
        L = label(zoom(crop_hero(x, 360, 300, 50)), "MP01 — herói provisório", 18)
        R = label(zoom(crop_hero(y, 360, 300, 50)), "AP01 V4.0", 18)
        seq.append(grid([[L, R]], "E05 — MESMO REPLAY NO JOGO, MESMO TRECHO (recorte 2×)"))
    encode(seq, out / "E05_mp01_x_v4", gif_scale=0.5)

    # E04 — demonstração integrada, gravação inteira 1920×1080 (sem recorte, sem ampliação)
    sh(["ffmpeg", "-y", "-i", a.demo, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
        "-preset", "slow", str(out / "E04_demo_jogo_1080p.mp4")])
    (out / "videos_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False))
    print(json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
