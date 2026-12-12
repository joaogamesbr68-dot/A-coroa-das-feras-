# Ferramentas do estúdio — contratos G1/G2
Python local, paths relativos à raiz, `--help`, exit 0 sucesso, 1 falha de validação, 2 erro de uso; sem rede obrigatória. JSON estável, seed explícita, logs com versões; testes em tests/tools. `kit.py` já existe como bootstrap; demais ferramentas são especificações a implementar. Não há código Faroleira: não alegar compatibilidade/hashes históricos. Priorizar validador, loader e mecânicas antes de ferramentas artísticas. Não construir editor visual enorme.
| CLI a implementar | Interface e saída | Teste mínimo |
|---|---|---|
| movement_lab.py | measure --params data/controller_params.json --out data/mechanics_profile.json; trace --inputs R --level L --out CSV; compare --a A --b B | repetir trace; diagonais normalizadas, esquiva limitada por colisão; comparar engine |
| combat_lab.py | measure --params P --out JSON; replay --scenario S --out CSV | 1 hit por golpe, dano fora janela = 0, i-frames, raiz não afeta chefe |
| level_lab.py | check L; solve L --profile P --mode topdown --budget 60; preview L --out PNG; replay L R; replay-all; redundancy levels | spawn seguro, saída, alavanca/porta, bloco preso, reset; rota replay em engine; INCONCLUSIVE se orçamento estourar |
| dungeon_forge.py | generate --seed N --blueprint data/dungeon_blueprint.json --out JSON; validate --count 200 --start-seed 0 | mesma seed/versão mesma saída; portas recíprocas, T05 antes T06, optional retornável, seed quebrada regressão |
| world_validator.py | check data/world_graph.json --out JSON | P01 bloqueado antes e alcançável depois; nenhum requisito circular; save mantém vitória |
| asset_forge.py | render SOURCE --out PNG; atlas MANIFEST --out DIR; terrain SPEC --out DIR; preview SCENE --out PNG | SVG/JSON editável, raster local; seeds, alpha, 47 blob/16 cardinal se apropriado, costuras e hashes estáveis; rejeitar refs como runtime |
| animation_lab.py | check SPEC MANIFEST; preview MANIFEST --out GIF | pivô/baseline, quadros, tags, duração, deriva plantada detectada; observar GIF |
| visual_qa.py | check MANIFEST --out JSON; contact MANIFEST --out PNG; stress-terrain SPEC --out PNG | alpha, dimensões, duplicata não intencional, contraste, emenda, pivô; AA permitido; não simula avaliação estética |
| sfxforge.py | new MODEL NAME --seed N; render SPEC --out WAV; check WAV; music SCORE --out WAV | PCM, pico <= -1 dBFS, duração, loop sem clique, seed repetível; som original |
| asset_sync.py | sync --manifest out/manifest.json --target game/assets; verify | duas execuções idempotentes; refs proibidas; importar na engine |
| replay_runner.gd | godot --headless --path game -- --replay R --level L --trace CSV | saída não zero se rota falha; trace por tick; replay com vitória e save real; smoke isolado não basta |
## Dados e limites
Solver usa estado (posição, flags, chaves, blocos) e colisor conservador. Separar prova de navegação de validação de combate por replay e humano; não converter timeouts em PASS. Negative fixtures: saída ausente, spawn perigoso, chave atrás da própria porta, bloco irreversível sem reset. Dungeon 200 seeds inclui variantes T03/T07 e T08. Art pipeline: SVG/JSON parametrizado com texturas determinísticas, render local validado (Cairo/Pillow/alternativa disponível), fontes editáveis; não depender de download para gerar assets. QA visual compara capturas de jogo aos conceitos, não similaridade de pixels. Para ferramentas de engine ausentes, registrar NOT_RUN/BLOCKED e comandos reais necessários. Prioridade: G1 kit/level/seed/asset básico; G2 movement/combat/replay; G4 world/loader; G5 arte avançada/QA; G6 áudio.

## Estado de implementação (atualizado pelo orquestrador)
| CLI | Estado | Evidência |
|---|---|---|
| level_lab.py check/solve/preview/replay/replay-all/redundancy | IMPLEMENTADO G1, REVISADO G1b (solver region-normalized/2; semântica exit.requires, cells, latch; guarda de combate) | reports/qa/g1b_cli.log; tests/tools/test_g1b_regressions.py |
| route_engine.py (rota do solver → autopiloto no engine → replay gravado) | IMPLEMENTADO G1b (sem combate; combate no G4) | reports/level_validation/engine_routes.log |
| dungeon_forge.py generate/validate (+ dungeon_parity.py) | IMPLEMENTADO G1 (order_rules do blueprint; escopo explícito "estrutural" até existirem templates) | reports/level_validation/dungeon_200_g1b.json; paridade Godot 200/200 |
| world_validator.py check | IMPLEMENTADO G1 (+schema, reward_only_at_liberation) | reports/level_validation/world.json |
| asset_forge.py render/build/atlas/verify | IMPLEMENTADO G1 (+guarda perceptual dHash; render vazio/SVG inválido = FAIL) | reports/qa/g1b_cli.log |
| asset_sync.py sync/verify | IMPLEMENTADO G1 (+órfãos, guarda perceptual) | idempotente |
| godot_test.sh (import + timeout + runner) | IMPLEMENTADO G1b | cópia limpa: 6/6 |
| movement_lab.py scenarios/trace/compare/measure (+g2_movement_run.sh) | IMPLEMENTADO G2 | reports/mechanics/g2_movement.log (paridade 11/11) |
| combat_lab.py scenarios/run (engine) | IMPLEMENTADO G2 | reports/mechanics/g2_combat.log (14/14) |
| contact_sheet.py + main.gd --capture-seq (g2_captures.sh) | IMPLEMENTADO G2 | reports/mechanics/captures/ |
| dungeon_forge.py validate (salas) + level_lab.solve_level (sockets) | IMPLEMENTADO G3 parcial: pares socket→socket+retorno, socket→portal, objetivo+retorno; `--templates DIR` para negativos | reports/level_validation/dungeon_200_rooms.log (200/200); tests/fixtures/temple_neg (4 reprovam) |
| enemy_catalog.py lint/table | IMPLEMENTADO G3 (schema enemy_spec; telegrafia por tier, fuga medida contra o herói com reação de 15 q, fases/libertação de chefe, raiz, used_in recíproco, distância das entradas) | reports/level_validation/enemy_catalog_lint.json; tests/tools/test_enemy_catalog.py (12) |
| level_metrics.py measure/challenges | IMPLEMENTADO G3 (piso, água, espinhos, quadrado livre, passos da entrada com ponte baixa/alta; catálogo de desafios recíproco e sem deriva) | reports/level_validation/challenges_check.json; tests/tools/test_level_metrics.py (7) |
| temple_sheet.py [--flip] | IMPLEMENTADO G3 (prancha dos templates com rota do solver) | reports/level_validation/temple/ |
| setup_env.sh [--check] [--with-templates] | IMPLEMENTADO PCM01 (venv + Godot 4.4.1 com SHA-512/SHA-256) | docs/pcm/transfer_report.md §4–5 |
| pcm.py status/claim/checkpoint/release/verify | IMPLEMENTADO PCM01 (posse otimista sem force push; varredura de segredos/caminhos) | reports/qa/pcm01_simulacao_posse.log (11/11) |
| animation_lab.py, visual_qa.py | G5 | — |
| sfxforge.py | G6 | — |
