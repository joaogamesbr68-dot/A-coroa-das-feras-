#!/usr/bin/env bash
# G1c — prova na ENGINE das correções D1–D4 e D7 (alinhamento solver × engine).
#   1. sincroniza fixtures (asset_sync);
#   2. route_engine: rotas do solver das fixtures positivas rodam no engine + replay gravado (todas PASS);
#   3. negativo D7: rota manual que atravessa a porta de 2 células sem a chave deve FALHAR (exit 1);
#   4. --old REV: contraprova numa cópia do commit REV (engine antiga): as positivas D1–D4 devem FALHAR
#      e o negativo D7 PASSAR (o defeito existia).
# Uso: tools/g1c_engine_proof.sh [--old REV]   Exit 0 se tudo saiu como esperado, 1 caso contrário.
set -u
cd "$(dirname "$0")/.."
PY="${PYTHON:-.venv/bin/python}"
G="${GODOT:-godot}"
LOG=reports/level_validation/engine_routes_g1c.log
OLD=""
[ "${1:-}" = "--old" ] && OLD="${2:-}"
POS="examples/FIX01.lvl.json tests/fixtures/levels/POS_EXIT_REQUIRES.lvl.json tests/fixtures/levels/POS_PLATE_BLOCK.lvl.json
tests/fixtures/levels/POS_BLOCK_RESET.lvl.json tests/fixtures/levels/POS_POCKET_2BLOCKS.lvl.json
tests/fixtures/levels/POS_QC_KEY_DOOR2.lvl.json tests/fixtures/levels/POS_QC_PLATE_ADJ_DOOR.lvl.json
tests/fixtures/levels/POS_QC_EXIT_ROOMCLEAR_FLAG.lvl.json tests/fixtures/levels/POS_QC_BRIDGE_ROOMCLEAR_NONE.lvl.json
tests/fixtures/levels/POS_QC_PORTAL_FLAG_NOLATCH.lvl.json"
ok=1
autopilot() {  # dir level route -> exit
  timeout 180 "$G" --headless --path "$1" --audio-driver Dummy -- --level "$2" --entry spawn --autopilot --route "$3" 2>&1 | grep AUTOPILOT
  return "${PIPESTATUS[0]}"
}
{
  echo "# G1c — prova na engine (D1–D4, D7) — $(date -u +%FT%TZ) — commit $(git rev-parse --short HEAD)"
  "$G" --version
  echo "\$ $PY tools/asset_sync.py sync"; "$PY" tools/asset_sync.py sync | tail -1
  echo "\$ $PY tools/route_engine.py <10 positivas> --out reports/level_validation/engine_routes_g1c.json"
  # shellcheck disable=SC2086
  "$PY" tools/route_engine.py $POS --out reports/level_validation/engine_routes_g1c.json; c=$?
  echo "exit=$c (esperado 0)"; [ $c -eq 0 ] || ok=0
  echo "\$ godot -- --level NEG_QC_KEY_DOOR2_BEHIND --autopilot --route tests/routes/g1c/NEG_QC_KEY_DOOR2_BEHIND.manual.route.json"
  autopilot game NEG_QC_KEY_DOOR2_BEHIND "$PWD/tests/routes/g1c/NEG_QC_KEY_DOOR2_BEHIND.manual.route.json"; c=$?
  echo "exit=$c (esperado 1: porta trancada sem chave)"; [ $c -eq 1 ] || ok=0
  if [ -n "$OLD" ]; then
    W="${TMPDIR:-/tmp}/g1c_old_$$"; rm -rf "$W"; mkdir -p "$W"
    git archive "$OLD" | tar -x -C "$W"
    cp game/levels/fixtures/*QC_*.lvl.json "$W/game/levels/fixtures/"
    timeout 300 "$G" --headless --path "$W/game" --import >/dev/null 2>&1
    echo "## contraprova na engine ANTIGA (commit $OLD)"
    for f in POS_QC_PLATE_ADJ_DOOR POS_QC_EXIT_ROOMCLEAR_FLAG POS_QC_BRIDGE_ROOMCLEAR_NONE POS_QC_PORTAL_FLAG_NOLATCH; do
      echo "\$ [antiga] godot -- --level $f --autopilot --route reports/level_validation/engine_routes/$f.route.json"
      autopilot "$W/game" "$f" "$PWD/reports/level_validation/engine_routes/$f.route.json"; c=$?
      echo "exit=$c (esperado 1: defeito D1–D4 presente)"; [ $c -eq 1 ] || ok=0
    done
    echo "\$ [antiga] godot -- --level NEG_QC_KEY_DOOR2_BEHIND --autopilot --route tests/routes/g1c/NEG_QC_KEY_DOOR2_BEHIND.manual.route.json"
    autopilot "$W/game" NEG_QC_KEY_DOOR2_BEHIND "$PWD/tests/routes/g1c/NEG_QC_KEY_DOOR2_BEHIND.manual.route.json"; c=$?
    echo "exit=$c (esperado 0: defeito D7 presente)"; [ $c -eq 0 ] || ok=0
    rm -rf "$W"
  fi
  [ $ok -eq 1 ] && echo "PASS g1c_engine_proof" || echo "FAIL g1c_engine_proof"
} 2>&1 | grep -v "ALSA\|^$" | tee "$LOG"
# o bloco acima roda num subshell (pipe): o veredito vem da última linha do log
grep -q "^PASS g1c_engine_proof$" "$LOG"
