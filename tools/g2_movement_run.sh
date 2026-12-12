#!/usr/bin/env bash
# G2 — gera cenários, roda na engine (trace 60 Hz), roda no modelo Python, compara e mede.
# Uso: tools/g2_movement_run.sh   (a partir da raiz do projeto). Exit 0 PASS, 1 FAIL.
set -u
cd "$(dirname "$0")/.."
P=.venv/bin/python
TR=reports/mechanics/traces
mkdir -p "$TR"
fails=0
$P tools/movement_lab.py scenarios || exit 1
$P tools/asset_sync.py sync || exit 1
tools/godot_check.sh || exit 1
for f in tests/routes/lab/*.replay.json; do
  n=$(basename "$f" .replay.json)
  out=$(cd game && timeout 90 "${GODOT:-godot}" --headless --path . -- --replay "../$f" --trace "../$TR/$n.engine.csv" 2>&1 | grep -E "REPLAY (PASS|FAIL)")
  echo "engine  $n: $out"
  [[ "$out" == REPLAY\ PASS* ]] || fails=$((fails+1))
  $P tools/movement_lab.py trace --inputs "$f" --level levels/lab/LAB01.lvl.json --out "$TR/$n.python.csv" >/dev/null || fails=$((fails+1))
  r=$($P tools/movement_lab.py compare --a "$TR/$n.engine.csv" --b "$TR/$n.python.csv") || fails=$((fails+1))
  echo "parity  $n: $r"
done
$P tools/movement_lab.py measure || fails=$((fails+1))
echo "G2 movement fails=$fails"
[ "$fails" -eq 0 ]
