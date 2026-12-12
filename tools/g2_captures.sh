#!/usr/bin/env bash
# G2 — capturas reais da engine (Xvfb + OpenGL3) e pranchas de contato para revisão humana do feel.
# Uso: tools/g2_captures.sh  (raiz do projeto). Exit 0 PASS, 1 FAIL.
set -u
cd "$(dirname "$0")/.."
P=.venv/bin/python
OUT=reports/mechanics/captures
TMP=$(mktemp -d)
mkdir -p "$OUT"
fails=0
seq() {  # nome replay from to step crop título
  local n=$1 r=$2 a=$3 b=$4 s=$5 crop=$6 title=$7
  ( cd game && timeout 180 xvfb-run -a -s "-screen 0 1920x1080x24" "${GODOT:-godot}" --path . --rendering-driver opengl3 --audio-driver Dummy \
      --resolution 1920x1080 --fixed-fps 60 -- --replay "../$r" --capture-seq "$TMP/$n" --capture-from "$a" --capture-to "$b" \
      --capture-step "$s" 2>&1 | grep -E "REPLAY" ) || fails=$((fails+1))
  $P tools/contact_sheet.py --frames "$TMP/$n" --out "$OUT/g2_${n}_sheet.png" --cols 4 --crop "$crop" --width 420 --title "$title" || fails=$((fails+1))
}
seq combo tests/routes/combat/combo_hits.replay.json 10 43 3 860,640,560,320 \
  "G2 combo_hits (engine 60 Hz): golpe 1 acerta t16, hitstop 3, golpe 2 (finalizador) acerta t33"
seq dodge_spikes tests/routes/combat/spikes_dodge_iframes.replay.json 75 98 2 150,640,560,320 \
  "G2 esquiva sobre espinhos (engine): i-frames 12 cobrem a linha de 1 tile, sem dano"
seq root tests/routes/combat/root_minor.replay.json 8 50 4 860,600,560,360 \
  "G2 Insígnia (engine): enraíza alvos menores no raio de 120 px"
seq corner tests/routes/lab/corner_slide.replay.json 276 296 2 1150,120,400,300 \
  "G2 quina assistida (engine): caixa invade 6 px a quina e desliza sem perder impulso"
rm -rf "$TMP"
echo "G2 captures fails=$fails"
[ "$fails" -eq 0 ]
