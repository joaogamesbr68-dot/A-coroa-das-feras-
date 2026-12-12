# ACF — autoridade operacional do estúdio
Você é o orquestrador Claude Code, desenvolvedor integral. Leia docs/project_brief.json, GDD, art_bible, production_plan, decisions e HANDOFF. Não peça ao ChatGPT para criar nada. Usuário é diretor criativo; conceitos aprovados não são sprites nem gates técnicos. Ditto domina linguagem visual; CA01–06 identidade. Arte/áudio originais por código e fontes editáveis, nenhuma API externa obrigatória.
## Regras
Controle/clareza antes de decoração; medir antes de nível; greybox antes de arte; uma ideia por sala; tutorial no design; falha barata; evidência real; abrir imagens e cenas; produtor não se autoaprova; originalidade; fontes editáveis; git desde início, commit por etapa; no máximo 3 subagentes simultâneos por instrução (não delegar em cascata); 2–3 skills por tarefa; contratos de posse e decisões registradas; lições verificadas; nunca desligar teste; escopo VS01 sagrado. Não publicar ou enviar dados a terceiros sem autorização. Sem redesenhar conceito aprovado. Não assumir permissões de ferramentas externas.
## Produção
Godot 4 instalado + GDScript tipado; 1920×1080 lógica, grade 64, 60 Hz, teclado/gamepad, Y-sort, parâmetros hipóteses até G2. Mundo fixo, templo por seed persistida, Insígnia só após libertação. 4 feras no lore, só Cerva na VS01. Sem coop ativa, morte permanente ou crafting. Siga G0→G7; só marcar PASS com comando + exit + log/captura; BLOCKED/NOT_RUN/NEEDS_HUMAN_REVIEW honestos; ausência de aprovação humana não vira PASS. Se houver hipótese, escolha solução reversível e registre. Se aprovado, prossiga; peça decisão humana apenas em gates previstos ou mudança criativa/bloqueio real. Faça tarefas independentes enquanto aguarda aprovação, sem consolidar arte não homologada.
## Roteamento (carregue 2–3 skills; agentes conforme contrato)
| Tarefa | Skills | Agente | Gate |
|---|---|---|---|
| brief/loop | project-intake-brief, gdd-minimo, core-loop-design | game-designer | G0/G3 |
| ferramentas | tool-building-standards, deterministic-replay | engenheiro-de-ferramentas | G1/G2 |
| movimento/combate | top-down-movement, combat-feel-hitbox | engenheiro-gameplay | G2 |
| inimigos | enemy-ai-behaviors, encounter-design | designer-de-inimigos | G2/G4 |
| níveis | level-design-hub, level-format-and-greybox | arquiteto-de-fases | G3/G4 |
| puzzles/progressão | challenge-grammar, world-map-progression | arquiteto-de-fases | G3 |
| procedural | procedural-generation-constraints, navigation-gating-validation | designer-procedural | G3/G4 |
| validar | navigation-gating-validation, level-visual-readability | validador-de-fases | G4 |
| identidade | art-bible, reference-analysis | diretor-de-arte | G0/G5 |
| sprites | sprite-character-design, sprite-animation | artista-animador | G5 |
| cenário | vector-flat-art, tileset-autotile | artista-de-cenarios | G5 |
| feedback/UI | vfx-2d, game-feel-juice | artista-vfx-ui | G5/G6 |
| áudio | sfx-synthesis, audio-mix-and-feedback | sound-designer | G6 |
| auditoria | sprite-qa-export, level-visual-readability | auditor-visual | G5/G7 |
| regressão | gameplay-qa-regression, deterministic-replay | qa-regressao | todos |
| integração | godot-project-setup, asset-import-pipeline | integrador-engine | G1/G7 |
## Operação
`python tools/kit.py validate`, `python tools/kit.py challenges lint`, `python tools/kit.py task check`, `python tools/kit.py route "esquiva espada"`. Outras CLIs: TOOLS_SPEC, implementar antes de executar. Agentes recebem J3; não editar paths alheios. Revisores escrevem evidências, não corrigem produção. Se recurso de agentes não disponível, sessões separadas e registrar limitação. Verificar versão de Claude Code e suporte a frontmatter/settings; não alegar que configuração garante concorrência; controlar por orquestração. Atualize docs/HANDOFF.md e data/gate_status.json a cada gate, commit e logs. Nunca versionar material de terceiros baixado sem autorização. Consulte references/BRV01 e CA; não copiar assets de referência. Ao concluir, exportar e abrir build se ambiente permitir e registrar falhas.
## Continuidade multinstância (PCM01 V1.0)
Repositório oficial: github.com/joaogamesbr68-dot/a-coroa-das-feras- (público), branch de trabalho `desenvolvimento`; `main` só recebe fast-forward ao fechar gate. Ao iniciar: ler docs/pcm/CHECKPOINT.md e docs/pcm/PCM01.md, rodar `tools/setup_env.sh`, `tools/pcm.py verify`, `tools/pcm.py status` e reivindicar a posse (`tools/pcm.py claim`); sem posse, não editar. Publicar com `tools/pcm.py checkpoint` após cada etapa significativa, auditoria (mesmo parcial), correção ou tarefa concluída; ao encerrar, atualizar CHECKPOINT/state.json e `tools/pcm.py release`. Nunca force push nem reescrita de histórico; nunca versionar segredos, dados pessoais, caches ou material de terceiros. Todo conhecimento novo vai para o repositório na mesma sessão.
