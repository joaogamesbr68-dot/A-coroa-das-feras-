#!/usr/bin/env bash
# Reimporta o projeto e falha se houver erro de script (parse/compilação).
cd "$(dirname "$0")/../game" || exit 2
out=$(timeout 180 "${GODOT:-godot}" --headless --path . --import 2>&1)
errs=$(echo "$out" | grep -E "SCRIPT ERROR|Parse Error|Failed to load script" )
if [ -n "$errs" ]; then echo "$out" | grep -E -A2 "SCRIPT ERROR|Parse Error"; echo "FAIL godot_check"; exit 1; fi
echo "PASS godot_check"; exit 0
