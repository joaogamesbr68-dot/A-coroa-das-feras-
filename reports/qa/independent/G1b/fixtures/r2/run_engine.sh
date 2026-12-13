#!/usr/bin/env bash
# Uso: run_engine.sh ENGINE_COPY LEVEL_ID ENTRY ROUTE_JSON [EVENTS_OUT]
# Roda o autopiloto do engine (cópia ENGINE_COPY/game) e imprime o comando, a linha AUTOPILOT e o exit real.
set -u
cp_dir=$1; lvl=$2; entry=$3; route=$4; ev=${5:-/dev/null}
echo "\$ (cwd=$(basename "$cp_dir")) timeout 120 godot --headless --path game --audio-driver Dummy -- --level $lvl --entry $entry --autopilot --route $(basename "$route") --events $(basename "$ev")"
echo "  rota: $(python3 -c "import json,sys;print(' '.join(json.load(open(sys.argv[1]))['route']))" "$route")"
out=$(cd "$cp_dir" && timeout 120 godot --headless --path game --audio-driver Dummy -- --level "$lvl" --entry "$entry" --autopilot --route "$route" --events "$ev" 2>&1)
code=$?
echo "$out" | grep -E "AUTOPILOT|SCRIPT ERROR|ERROR: (área|nível)" | sed 's/^/  /'
echo "  exit=$code"
