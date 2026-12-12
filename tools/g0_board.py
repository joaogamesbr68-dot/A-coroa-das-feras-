#!/usr/bin/env python3
"""G0: prancha de paleta (v1.0 x v1.1 proposta) e escala/câmera. Uso: g0_board.py --out PNG"""
import argparse, subprocess, sys
from pathlib import Path
import cairosvg
ROOT = Path(__file__).resolve().parents[1]

def load(text):
    return [l.split() for l in text.strip().splitlines() if l.strip()]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    v11 = load((ROOT/'art/palette.txt').read_text())
    try:
        v10 = load(subprocess.run(['git', 'show', 'e3bb2cb:art/palette.txt'], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    except Exception:
        v10 = []
    d10 = dict(v10); P = dict(v11)
    W, H = 1920, 1080
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Inter, DejaVu Sans">',
         f'<rect width="{W}" height="{H}" fill="#EDE6D6"/>',
         '<text x="40" y="58" font-size="34" font-weight="700" fill="#302A32">ACF · G0 — Paleta e escala (PROPOSTA, aguarda aprovação humana)</text>',
         '<text x="40" y="92" font-size="18" fill="#4C5860">Esquerda: v1.0 (kit) | direita: v1.1 proposta (amostragem k-means das CA01–06). Escala: 1 px aqui = 0,5 px lógico.</text>']
    x0, y0 = 40, 120
    for i, (n, h) in enumerate(v11):
        y = y0 + i * 35
        old = d10.get(n)
        if old:
            s.append(f'<rect x="{x0}" y="{y}" width="60" height="30" rx="6" fill="{old}" stroke="#302A32" stroke-width="1.5"/>')
        s.append(f'<rect x="{x0+66}" y="{y}" width="60" height="30" rx="6" fill="{h}" stroke="#302A32" stroke-width="1.5"/>')
        mark = '' if old == h else (' (novo)' if not old else ' (ajustado)')
        s.append(f'<text x="{x0+136}" y="{y+21}" font-size="17" fill="#302A32">{n} {h}{mark}</text>')
    # scale frame: 1920x1080 lógico em 50%
    fx, fy, sc = 440, 120, 0.5
    fw, fh = 1920*sc, 1080*sc
    s.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="{P["grass"]}" stroke="#302A32" stroke-width="3"/>')
    t = 64*sc
    for gx in range(31):
        s.append(f'<line x1="{fx+gx*t}" y1="{fy}" x2="{fx+gx*t}" y2="{fy+fh}" stroke="#000" stroke-opacity="0.08"/>')
    for gy in range(17):
        s.append(f'<line x1="{fx}" y1="{fy+gy*t}" x2="{fx+fw}" y2="{fy+gy*t}" stroke="#000" stroke-opacity="0.08"/>')
    # path
    s.append(f'<path d="M{fx} {fy+fh*0.62} C {fx+fw*0.3} {fy+fh*0.5}, {fx+fw*0.55} {fy+fh*0.75}, {fx+fw} {fy+fh*0.58} L {fx+fw} {fy+fh*0.72} C {fx+fw*0.55} {fy+fh*0.9}, {fx+fw*0.3} {fy+fh*0.64}, {fx} {fy+fh*0.76} Z" fill="{P["path"]}"/>')
    # wall block with front face (oblique)
    wx, wy = fx + 2*t, fy + 2*t
    s.append(f'<rect x="{wx}" y="{wy}" width="{6*t}" height="{2*t}" fill="{P["stone_light"]}" stroke="#302A32" stroke-width="2"/>')
    s.append(f'<rect x="{wx}" y="{wy+2*t}" width="{6*t}" height="{1*t}" fill="{P["stone"]}" stroke="#302A32" stroke-width="2"/>')
    s.append(f'<text x="{wx+4}" y="{wy+3*t+18}" font-size="13" fill="#302A32">muro: topo 2 tiles + face frontal 1 tile (oblíqua, sem losango)</text>')
    def shadow(cx, cy, rx):
        return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx*0.35}" fill="#302A32" fill-opacity="0.25"/>'
    def figure(cx, base, hpx, col, label):
        h = hpx*sc; w = h*0.62
        return (shadow(cx, base, w*0.45) +
                f'<path d="M{cx-w/2} {base} Q {cx-w/2} {base-h*0.55} {cx} {base-h*0.6} Q {cx+w/2} {base-h*0.55} {cx+w/2} {base} Z" fill="{col}" stroke="#302A32" stroke-width="2"/>'
                f'<circle cx="{cx}" cy="{base-h*0.72}" r="{h*0.28}" fill="{col}" stroke="#302A32" stroke-width="2"/>'
                f'<line x1="{cx-60}" y1="{base}" x2="{cx-60}" y2="{base-h}" stroke="#E53C9D" stroke-width="2"/>'
                f'<text x="{cx-56}" y="{base-h+12}" font-size="12" fill="#302A32">{label}</text>')
    base = fy + 9*t
    s.append(figure(fx+12*t, base, 128, P['cape'], 'herói 128'))
    s.append(f'<rect x="{fx+12*t-18*sc}" y="{base-14*sc}" width="{36*sc}" height="{28*sc}" fill="none" stroke="#70E4D8" stroke-width="2"/>')
    s.append(figure(fx+16*t, base, 80, P['danger_dark'], 'javali 80'))
    s.append(figure(fx+22*t, base+2*t, 320, P['cream'], 'Cerva 320'))
    # tree: trunk + canopy
    tx, tb = fx+27*t, fy+6*t
    s.append(shadow(tx, tb, 60*sc*1.4))
    s.append(f'<rect x="{tx-20*sc}" y="{tb-110*sc}" width="{40*sc}" height="{110*sc}" fill="{P["bark"]}" stroke="#302A32" stroke-width="2"/>')
    s.append(f'<ellipse cx="{tx}" cy="{tb-180*sc}" rx="{110*sc}" ry="{100*sc}" fill="{P["forest"]}" stroke="#302A32" stroke-width="2"/>')
    s.append(f'<text x="{tx-50}" y="{tb+20}" font-size="12" fill="#302A32">árvore 280 (tronco/copa)</text>')
    s.append(f'<text x="{fx}" y="{fy+fh+28}" font-size="16" fill="#302A32">Viewport 1920×1080 lógico, grade 64 (30×16,9 tiles), câmera ortográfica top-down oblíqua, Y-sort pelos pés; colisor 36×28 (ciano).</text>')
    s.append(f'<text x="{fx}" y="{fy+fh+52}" font-size="16" fill="#302A32">Formas são marcadores de escala, não arte final. Nenhum valor medido de Ditto (imagens BRV01 bloqueadas pela rede).</text>')
    s.append('</svg>')
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(bytestring='\n'.join(s).encode(), write_to=str(out))
    print(f'PASS: {out}')
    return 0

if __name__ == '__main__':
    sys.exit(main())
