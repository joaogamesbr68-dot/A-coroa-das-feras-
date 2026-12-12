# Testes de capacidade — plano
| ID | Comando previsto | Aceite |
|---|---|---|
| CT01 | python tools/kit.py validate | schemas, refs, frontmatter válidos |
| CT02 | python tools/kit.py challenges lint | sem ciclos e mecânicas inválidas |
| CT03 | python tools/movement_lab.py measure --params data/controller_params.json --out data/mechanics_profile.json | medições reproduzíveis, não estimativas |
| CT04 | python tools/level_lab.py solve examples/FIX01.lvl.json --profile data/mechanics_profile.json --mode topdown | rota válida e 4 negativos FAIL |
| CT05 | python tools/dungeon_forge.py validate --count 200 --start-seed 0 | conectividade, travas, ordem, variedade |
| CT06 | python tools/world_validator.py check data/world_graph.json --out reports/level_validation/world.json | raiz antes FAIL/depois PASS |
| CT07 | python tools/visual_qa.py check out/manifest.json --out reports/visual_audit/qa.json | defeitos plantados detectados |
| CT08 | python tools/animation_lab.py check SPEC MANIFEST | deriva e duplicação indevida detectadas |
| CT09 | python tools/kit.py route "esquiva espada" | skills relevantes; testar invocação real na versão instalada |
| CT10 | godot --headless --path game -- --replay R --level L --trace CSV | paridade e fim real; R/L definidos após G4 |
| CT11 | testes de save/reload/backup em engine | vitória, seed, poder e portão persistem |
| CT12 | playtest humano VS01 e abrir executável | 20–30 min alvo, sem bloqueio; humano avalia diversão |
CT03–CT12 dependem de implementação e/ou ambiente; registrar resultados em JSON J10. CT01/02 bootstrap serão auditados na entrega F6. Compatibilidade Faroleira: NOT_RUN por ausência de fontes originais.
