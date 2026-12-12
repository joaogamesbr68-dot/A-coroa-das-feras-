# Lições
Registre ao fechar cada gate: observação, evidência, commit, alcance (ACF/geral) e ação. Só promova para regra geral após confirmação em dois projetos ou teste automatizado.

| # | Observação | Evidência | Alcance | Ação / status |
|---|---|---|---|---|
| L1 | Validador que modela só a célula-âncora, só flags permanentes ou ignora requisitos de saída produz **falso PASS** — o pior defeito de um validador. | reports/qa/independent/G1_review.md (B1–B3); fixtures NEG_QA_* | geral | Toda semântica do FORMAT tem fixture negativa + controle positivo e teste unitário (tests/tools/test_g1b_regressions.py). Verificado por teste automatizado. |
| L2 | Rota do solver só é prova quando reexecutada no engine; o autopiloto pegou na hora as rotas antigas de falso PASS. | reports/level_validation/engine_routes.log | geral | route_engine.py no pipeline de níveis. Verificado. |
| L3 | Comando com 0 itens imprimindo PASS esconde configuração quebrada. | QA-G1 #12 #30 #37 #66 | geral | 0 itens → NOT_RUN/exit≠0 em todas as CLIs. Verificado por teste. |
| L4 | Teste de engine Godot trava (não falha) sem `--import` prévio num clone limpo (cache de class_name ausente). | QA-G1 #10; tools/godot_test.sh em cópia limpa 6/6 em 7,4 s | Godot 4 | Sempre `--import` + `timeout`. Verificado. |
| L5 | `pressed()` por borda perde apertos durante hitstop; ações iniciadas no tick seguinte somam 1 quadro de latência. | combat_lab combo_hits; movement_lab dodge_input_latency | ação 2D | Retenção de bordas no hitstop e 1º quadro no tick do aperto. Verificado na engine. |
| L6 | Cenário de medição sem conferir geometria mede nada (corner_slide original não tocava o pilar). | reports/mechanics/g2_movement.log (antes/depois) | geral | Posicionamento calculado pelo modelo e asserção de invasão (overlap) no trace. Verificado. |
| L7 | Objetos planos com z_index abaixo do chão ficam invisíveis — teste lógico passa, captura denuncia. | reports/mechanics/captures/g2_lab01_layers.png | Godot 2D | Abrir capturas reais em todo gate. Verificado. |
| L8 | Salas com funções diferentes podem nascer geometricamente iguais; `redundancy` só compara a mesma função. | reports/level_validation/temple/temple_templates.png (antes/depois de T03/T06) | ACF | Abrir a prancha de todos os templates juntos; considerar comparação entre funções. Verificado visualmente. |
| L9 | Revisor independente longo pode morrer por limite de uso (HTTP 429) e perder o parecer; só sobrou o que estava em disco. | reports/qa/independent/G1b/logs, G2/ | geral | Revisores gravam evidência parcial por etapa; o checkpoint registra o estado; retomada por nova revisão. |

## L10 — Sentinela vazia em checagem de requisito (G1c)
`room.has_flag("")` devolve verdadeiro (requisito vazio = sem requisito). Uma `door` só com `requires_item` caía nesse caminho e ficava **sempre aberta**: a engine nunca implementou chave, e o teste positivo de chave passava pelo motivo errado. Regra: todo tipo de requisito novo precisa de um negativo **na engine** (rota que não deve passar), não só no solver. Verificado por `tools/g1c_engine_proof.sh --old <rev>`.

## L11 — Caminho de código não exercitado esconde erro trivial (G1c)
`level_lab.is_flyer` usava `json` sem importar; só os testes com `kind` sem `params.flyer` exercitaram o ramo e pegaram o `NameError` antes de chegar ao dungeon_forge. Regra: cada ramo novo do solver ganha um teste unitário direto, além das fixtures de ponta a ponta.
