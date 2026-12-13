#!/usr/bin/env bash
# MP01 — teste de aceitação: partida completa (novo jogo → final) jogada pelo playbot no engine.
# Uso: tests/mp01/run_playthrough.sh [SEED ...]     (padrão: 7)
# Saída: reports/mp01/playthrough_<seed>.log ; exit 0 se todas as seeds chegam ao final.
set -u
cd "$(dirname "$0")/../.."
PY="${PYTHON:-.venv/bin/python}"
GD="${GODOT:-godot}"
SEEDS=("${@:-7}")
mkdir -p reports/mp01/plans
"$PY" tools/asset_sync.py sync >/dev/null || { echo "FAIL: asset_sync"; exit 2; }
rc=0
for S in "${SEEDS[@]}"; do
  plan="reports/mp01/plans/plan_${S}.json"
  log="reports/mp01/playthrough_${S}.log"
  "$PY" tests/mp01/plan_playthrough.py --seed "$S" --out "$plan" | tee "$log"
  ( cd game && timeout 1800 "$GD" --headless --path . --audio-driver Dummy --fixed-fps 60 -- \
      --new-game --seed "$S" --playbot "../$plan" --save-path "user://mp01_bot_${S}.json" 2>&1 ) \
    | grep -E "PLAYBOT|SCRIPT ERROR|Parse Error" | tee -a "$log"
  if grep -q "^PLAYBOT PASS" "$log" && ! grep -q "SCRIPT ERROR" "$log"; then echo "SEED $S PASS" | tee -a "$log"; else echo "SEED $S FAIL" | tee -a "$log"; rc=1; fi
done
exit $rc
