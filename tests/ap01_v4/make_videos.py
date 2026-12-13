"""Monta os vídeos E01–E05 do AP01 V4.0 a partir de gravações REAIS do jogo (Godot --write-movie).

Nada aqui desenha o herói: os quadros vêm das gravações 1920×1080 do jogo rodando os replays
(tests/ap01_v4/*.replay.json). Este script só recorta, rotula, junta painéis e codifica (ffmpeg).
Nos painéis "1:1" cada pixel é um pixel da tela 1920×1080; nos painéis "2×" o recorte foi ampliado
para inspeção (o jogo não é ampliado).

Gravação: --write-movie a 60 Hz grava 1 quadro por tick (2093 quadros para 2092 ticks; conferido).
As gravações foram feitas numa CÓPIA de game/ com um override.cfg que só sobe a qualidade do MJPEG
(e fixa physics_jitter_fix=0.5 por precaução); a simulação é a mesma e o jogo versionado não muda.
  cp -a game /tmp/gc && printf '[physics]\\ncommon/physics_jitter_fix=0.5\\n[editor]\\nmovie_writer/mjpeg_quality=0.95\\n' > /tmp/gc/override.cfg
  godot --headless --path /tmp/gc --import
  xvfb-run -a -s "-screen 0 1920x1080x24" godot --path /tmp/gc --rendering-driver opengl3 --resolution 1920x1080 \
      --audio-driver Dummy --write-movie show_v4.avi -- --replay $PWD/tests/ap01_v4/showcase_b01.replay.json  [--hero-mp01]
  (traço: godot --headless --path game -- --replay ... --trace show_trace.csv)
A câmera do jogo tem zona morta (120×80 px) e suavização 0,18 (game/systems/world.gd::_update_camera): o herói
não fica fixo no centro. O script refaz essa câmera a partir do traço para saber onde o herói está em cada quadro
e confere o resultado em duas âncoras (início da corrida e esquiva); para se não bater.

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
BOX = (480, 180, 1440, 900)          # região extraída das gravações (960×720) em volta do centro da tela
MAP_W, MAP_H = 2816, 1664            # B01: 44×26 tiles de 64 px (limites da câmera)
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


def camera_track(trace: Path, spawn=(1376.0, 1504.0)):
    """refaz a câmera do jogo tick a tick (world.gd::_update_camera + limites do Camera2D) e devolve
    {tick: (sx, sy, cx, cy)}: pé do herói na tela 1920×1080 e centro da câmera, depois daquele tick."""
    cam = [spawn[0], spawn[1] - 40.0]
    out = {0: (960.0, 580.0, 960.0, MAP_H - 540.0)}
    for line in trace.read_text().splitlines()[1:]:
        c = line.split(",")
        t, px, py = int(c[0]), float(c[2]), float(c[3])
        for i, (tv, dz) in enumerate(((px, 120.0), (py - 40.0, 80.0))):
            d = tv - cam[i]
            if abs(d) > dz:
                cam[i] += (d - (1 if d > 0 else -1) * dz) * 0.18
        cx = min(max(cam[0], 960.0), MAP_W - 960.0)
        cy = min(max(cam[1], 540.0), MAP_H - 540.0)
        out[t] = (px - cx + 960.0, py - cy + 540.0, cx, cy)
    return out


def check_anchor(d: Path, track: dict, t_from: int, off: int) -> int:
    """âncora: 1º tick >= t_from em que a câmera refeita anda ≥ 1 px; devolve (quadro em que a tela rola) - tick.
    Tem de ser igual a `off` (±1) para o recorte seguir o herói certo."""
    t = t_from
    while t + 1 in track and abs(track[t + 1][2] - track[t_from][2]) < 1 and abs(track[t + 1][3] - track[t_from][3]) < 1:
        t += 1
    t += 1
    prev = None
    for f in range(max(1, t + off - 8), t + off + 9):
        img = np.asarray(Image.open(d / f"f{f:05d}.png").convert("L"), np.int16)[:60]   # faixa longe do herói
        if prev is not None and np.abs(img - prev).mean() > 0.3:
            return f - t
        prev = img
    return -999


def frames(d: Path, f0: int, n: int):
    return [Image.open(d / f"f{f0 + i:05d}.png").convert("RGB") for i in range(n)]


def crop_hero(im, pos, w, h, up):
    """recorte w×h com o pé do herói (pos = tela 1920×1080) a `up` px da borda de baixo, centrado em x."""
    x0 = int(round(pos[0])) - BOX[0] - w // 2
    y0 = int(round(pos[1])) - BOX[1] + up - h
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
    track = camera_track(Path(a.trace))
    chk = {k: (check_anchor(v4, track, marks[k], 0), check_anchor(mp, track, marks[k], 0)) for k in ("run", "dodge")}
    # quadro f mostra o estado depois do tick f (a gravação tem último_tick + 1 quadros). As âncoras medem o quadro em
    # que a tela começa a rolar menos o tick em que a câmera refeita anda 1 px; dá um valor fixo (a tela já rola com
    # sub-pixel antes), e o que importa é ele ser IGUAL nas duas âncoras e nas duas gravações (sem deriva).
    off = 0
    vals = [v for c in chk.values() for v in c]
    log = {"quadro_menos_tick": off, "ancoras_v4_mp01": chk, "marks": marks}
    print(json.dumps(log, ensure_ascii=False))
    if max(vals) - min(vals) > 1:
        raise SystemExit("âncoras não batem: a gravação deriva (não é 1 tick = 1 quadro) ou a câmera refeita diverge")
    F = lambda t: t + off
    P = lambda t: track[t][:2]

    # E01 — parado, quatro direções, 216 ticks (3 ciclos de 72 ticks; a piscada entra no 3º)
    names = [("idle_front", "frente"), ("idle_side", "lado (direita)"),
             ("idle_left", "lado (esquerda, espelhado)"), ("idle_back", "costas")]
    t0s = [marks[k] + 24 for k, _ in names]
    segs = [frames(v4, F(t), 216) for t in t0s]
    seq = []
    for i in range(216):
        real = [label(crop_hero(s[i], P(t), 236, 210, 34), n_, 14) for s, t, (_, n_) in zip(segs, t0s, names)]
        big = [zoom(crop_hero(s[i], P(t), 118, 150, 18)) for s, t in zip(segs, t0s)]
        seq.append(grid([real, big], "E01 — PARADO (captura do jogo; linha de cima 1:1, de baixo 2×)"))
    encode(seq, out / "E01_idle")

    # E02 — corrida: laço com retas, diagonais e mudanças de direção; a câmera do jogo segue o herói
    t0, n = marks["run"], marks["run_end"] - marks["run"]
    s_ = frames(v4, F(t0), n)
    seq = [grid([[label(im.crop((240, 120, 720, 600)), "1:1 (tela 1920×1080, câmera do jogo)", 14),
                  label(zoom(crop_hero(im, P(t0 + i), 240, 240, 40)), "2× acompanhando o herói", 14)]],
                "E02 — CORRIDA EM 8 DIREÇÕES (captura do jogo)") for i, im in enumerate(s_)]
    encode(seq, out / "E02_run", gif_scale=0.6)

    # E03 — golpe 1 + golpe 2 nas quatro direções, tempo real; e o golpe lateral a 1/4 de velocidade
    names = [("attack_side", "direita"), ("attack_left", "esquerda"), ("attack_front", "frente (baixo)"),
             ("attack_back", "costas (cima)")]
    t0s = [marks[k] + 8 for k, _ in names]
    segs = [frames(v4, F(t), 80) for t in t0s]
    seq = []
    for i in range(80):
        real = [label(crop_hero(s[i], P(t), 300, 250, 60), n_, 14) for s, t, (_, n_) in zip(segs, t0s, names)]
        big = [zoom(crop_hero(s[i], P(t), 150, 170, 30)) for s, t in zip(segs, t0s)]
        seq.append(grid([real, big], "E03 — GOLPE 1 + GOLPE 2 (captura do jogo; 1:1 em cima, 2× embaixo)"))
    encode(seq, out / "E03_attack", gif_scale=0.7)
    slow = []
    for im in segs[0][:64]:
        f = grid([[label(zoom(crop_hero(im, P(t0s[0]), 300, 220, 50)), "direita, 2×, 1/4 da velocidade", 14)]],
                 "E03 — GOLPE EM CÂMERA LENTA (cada tick do jogo repetido 4×)")
        slow += [f] * 4
    encode(slow, out / "E03_attack_lento", gif_scale=0.6)

    # E05 — mesmo replay, mesmo trecho: herói provisório do MP01 × AP01 V4.0 (mesmos ticks, mesmo recorte)
    t0, t1 = marks["run"], marks["dodge"] + 120
    a_ = frames(mp, F(t0), t1 - t0); b_ = frames(v4, F(t0), t1 - t0)
    seq = []
    for i, (x, y) in enumerate(zip(a_, b_)):
        L = label(zoom(crop_hero(x, P(t0 + i), 360, 300, 50)), "MP01 — herói provisório", 18)
        R = label(zoom(crop_hero(y, P(t0 + i), 360, 300, 50)), "AP01 V4.0", 18)
        seq.append(grid([[L, R]], "E05 — MESMO REPLAY NO JOGO, MESMO TRECHO (recorte 2× acompanhando o herói)"))
    encode(seq, out / "E05_mp01_x_v4", gif_scale=0.5)

    # E04 — demonstração integrada, gravação inteira 1920×1080 (sem recorte, sem ampliação)
    sh(["ffmpeg", "-y", "-i", a.demo, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
        "-preset", "slow", str(out / "E04_demo_jogo_1080p.mp4")])
    (out / "videos_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False))
    print(json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
