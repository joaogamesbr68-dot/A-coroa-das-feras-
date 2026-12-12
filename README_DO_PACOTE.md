# A Coroa das Feras — Kit Game AI 2D V1.0
Estúdio autocontido de configuração para Claude Code, não jogo executável ainda. 15 subagentes + orquestrador, 40 skills, seis conceitos originais locais, BRV01 com links e análises, schemas, fixtures, plano G0–G7 e bootstrap de validação. Sem dependência do ChatGPT após entrega.
## Iniciar em cinco minutos
1. Extraia ZIP em pasta de trabalho (preserve `.claude/`). Abra terminal na pasta que contém CLAUDE.md.
2. Tenha Claude Code, Git, Python 3, Godot 4 local. `python -m pip install -r requirements.txt` em venv para validação; confirme versões e permissões. Instalação de dependências pode requerer internet; não assumir que está disponível.
3. Execute `python tools/kit.py validate` e `python tools/kit.py challenges lint`. Abra Claude Code nesta pasta e cole conteúdo de PROMPT_INICIAL.md.
4. O Claude fará preflight, git, ferramentas, jogo e testes; você aprova paleta, controle, greybox, arte e playtest quando necessário. Consulte docs/production_plan.md.
5. Retomada: docs/HANDOFF.md e CONTINUIDADE.md. Para ajustes: peça mudança objetiva e regressão; não altere arquivos homologados silenciosamente.
## Referências
CA01–06 estão em `references/CA/`. BRV01 contém galeria com links remotos; as imagens de Ditto não foram baixadas. Consulte quando rede e permissões permitirem. Sem reutilização de assets de terceiros. Não precisa de serviço externo para produzir arte/áudio originais. As concept arts são mais cinematográficas do que gameplay; o estilo de Ditto é referência principal para escala/câmera.
## Estado e limites
Kit inicial, não projeto Godot pronto. Ferramentas de jogo estão especificadas, a serem implementadas pelo Claude; `kit.py` bootstrap já executável. Nenhuma medição, build, gate de produção ou playtest realizado nesta configuração. Faroleira não anexado, sem reutilização de código nem garantia de compatibilidade. Autonomia é requisito de método, não garantia de resultado; depende da versão, ambiente e aprovações humanas.
## Equipe e seleção
- `game-designer`: Definir loop, NPCs, progressão, regras de Insígnia e escopo.
- `engenheiro-gameplay`: Implementar movimento, espada, esquiva, interação, Insígnia e save.
- `engenheiro-de-ferramentas`: Construir CLIs locais conforme TOOLS_SPEC.
- `arquiteto-de-fases`: Planejar e construir vila, bosque, mini-chefe e salas do templo.
- `validador-de-fases`: Auditoria independente de navegação e softlocks.
- `designer-de-inimigos`: Criar 4 inimigos, mini-chefe e Cerva com funções distintas.
- `designer-procedural`: Gerar combinações de salas autorais persistentes.
- `diretor-de-arte`: Traduzir Ditto + CA01–06 em regras de gameplay.
- `artista-animador`: Produzir fontes editáveis, sprites e animações de herói, NPCs, feras.
- `artista-de-cenarios`: Construir vila, bosque e templo com assets modulares.
- `artista-vfx-ui`: Criar feedback de espada, raízes, HUD, pausa e foco.
- `sound-designer`: Sintetizar sons e música original em código.
- `auditor-visual`: Revisar capturas reais de forma independente.
- `qa-regressao`: Testar integração, saves, replays e export sem autoria de código.
- `integrador-engine`: Integrar Godot, loader, import e build.

Skills: `project-intake-brief`, `gdd-minimo`, `core-loop-design`, `evidence-and-status`, `agent-handoff-contract`, `decision-log`, `reference-analysis`, `originality-check`, `top-down-movement`, `combat-feel-hitbox`, `enemy-ai-behaviors`, `camera-2d`, `input-and-accessibility`, `checkpoint-save-system`, `game-feel-juice`, `level-design-hub`, `challenge-grammar`, `level-composition-pacing`, `level-format-and-greybox`, `navigation-gating-validation`, `procedural-generation-constraints`, `encounter-design`, `world-map-progression`, `art-bible`, `vector-flat-art`, `sprite-character-design`, `sprite-animation`, `tileset-autotile`, `sprite-qa-export`, `external-asset-intake`, `vfx-2d`, `level-visual-readability`, `sfx-synthesis`, `audio-mix-and-feedback`, `godot-project-setup`, `godot-scene-integration`, `asset-import-pipeline`, `deterministic-replay`, `gameplay-qa-regression`, `tool-building-standards`.
Exclusões: plataforma/pulo e PixelForge pixel art (gênero/estilo incompatíveis); balanceador dedicado (economia simples); puzzle/progressão fundidos com design de níveis; compositor/UI/VFX fundidos para reduzir equipe; revisor design em passe independente; geração externa de arte não exigida; coop ativa fora do escopo.
