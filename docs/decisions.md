# Registro de decisões
2026-12-12 | Usuário | UC02-A A Coroa das Feras, 4 guardiões + região final, aventura contínua, mundo híbrido, coop futura e arte próxima de Ditto | aprovado; mudança exige decisão criativa.
2026-12-12 | Usuário | Claude integralmente autônomo; ChatGPT configura kit e não é dependência | aprovado.
2026-12-12 | Usuário | CA01–CA06: referências originais homologadas para concepção | não são sprites finais nem câmera literal.
2026-12-12 | Configurador | 1920×1080/64 px/128 px/320 px/s, paleta, timings e mecânica de raiz 1,5 s | hipóteses; ajustar por G2/G5, registrar evidência e commit.
2026-12-12 | Configurador | 8 templates, 6 obrigatórios (T03/T07 alternativos), T08 opcional; nomes e papéis dos inimigos/NPCs, Javali-Cerne | especificação inicial reversível; objetivo de escopo homologado, detalhes de execução delegados.
2026-12-12 | Configurador | sem geradores externos; SVG/JSON + render local, não PixelForge pixel art; BRV links remotos e concepts locais | fallback por código; falta de kit Faroleira impede teste de compatibilidade.
2026-12-12 | Configurador | formato JSON grid em vez do cabeçalho .lvl original; contrato J5 + grid e loader único; validação conservadora | escolhido por simplicidade e schema; não é prova de combate.
2026-12-12 | Configurador | `.claude/settings.json` neutro; limite de 3 imposto pelo CLAUDE.md e verificação de contratos ativos; confirmar suporte a parâmetros de concorrência no Claude instalado antes de configurar. Sem hook automático destrutivo ou permissões ampliadas.
2026-12-12 | Orquestrador | Engine Godot 4.4.1-stable oficial (binário GitHub), renderer gl_compatibility (OpenGL3) para funcionar em PCs modestos e no Xvfb/llvmpipe do ambiente; export templates 4.4.1 instalados | alternativa: Forward+ (Vulkan) — rejeitada por não haver GPU; reversível no project.godot.
2026-12-12 | Orquestrador | Rasterização local via cairosvg 2.9.1 + Pillow 13 em venv (.venv, não versionado) | testado no preflight; alternativa Pillow puro.
2026-12-12 | Orquestrador | Paleta v1.1 PROPOSTA (amostragem das CA): grama/musgo amarelo-oliva, pedra quente, +6 papéis | NEEDS_HUMAN_REVIEW; v1.0 no commit e3bb2cb; reverter = restaurar arquivo.
2026-12-12 | Orquestrador | BRV01: download bloqueado pelo proxy (403); comparação direta NOT_RUN; não contornar | registro em reports/qa/brv01_download_report.json.
2026-12-12 | Orquestrador | Simulação própria determinística (float64 em GDScript, colisão AABB×grade com sub-passos ≤16 px) em vez de CharacterBody2D | paridade exata com modelo Python e replays bit a bit; alternativa CharacterBody2D rejeitada (float32/ordem interna); reversível.
2026-12-12 | Orquestrador | Salas do templo 30×17 tiles com sockets nos 4 lados; porta de saída trava até `room_clear`; layout por seed com caminho N/E/W (nunca S) e T08 lateral | garante portas recíprocas e ausência de sobreposição por construção; validado em 200 seeds.
2026-12-12 | Orquestrador | Paridade PRNG xorshift32 + gerador Python/GDScript verificada (200/200 layouts idênticos) | evidência reports/qa/g1_engine_tests.log.
2026-12-12 | QA independente (QA-G1) | G1 técnico FAIL: falso PASS no solver (exit.requires, door.cells, placa sem trava), suposição de combate sem guarda, teste de engine trava em clone limpo, PASS com 0 itens, Insígnia aceita na vila, re-encode de CA passa | aceito integralmente; remediação G1b; evidência reports/qa/independent/G1_review.md.
2026-12-12 | Orquestrador | Solver reescrito (region-normalized/2): estado por região do jogador, sucessores por objeto, verificação da rota em passo concreto, guarda de memória/estados | POS_BLOCK_RESET 801→40 estados; bolsão 2 blocos 30×17 decide em ~2 s; campo aberto com 3 blocos segue INCONCLUSIVE (honesto) → regra de design "bolsão fechado".
2026-12-12 | Orquestrador | Autopiloto de teste (game/tests/autopilot.gd) executa rotas do solver no engine com entrada SCRIPTED e grava replay | fecha "rota replay em engine" para fixtures sem combate; combate fica para G4.
2026-12-12 | Orquestrador | Guarda perceptual de referência (dHash 256 bits, limiar 40; CAs distintas ≥110) em asset_forge/asset_sync, inclusive quadros de atlas | cobre re-encode, RGBA, redimensionamento, espelho; recorte parcial dentro de imagem maior fica para a auditoria visual G5 (risco registrado).
2026-12-12 | Orquestrador | world_graph ganha `reward_node` + schema; check (7) "recompensa só na libertação" | Insígnia em V01 agora reprova.
2026-12-12 | Orquestrador (G2) | Ação (golpe/esquiva) executa o 1º quadro no tick do aperto; i-frames = st_t ≤ dodge_iframes | removia 1 quadro de latência de toda ação; medido dodge_input_latency=0.
2026-12-12 | Orquestrador (G2) | Quina assistida empurra até 4 px/tick e preserva o impulso; apertos durante hitstop são retidos (latch) | sem isso o 2º golpe do combo se perdia após acertar (combat_lab).
2026-12-12 | Orquestrador (G2) | slash1.knockback_px 36→20 (knockback do inimigo passa a usar o parâmetro do golpe) | combo_edge medido: com 36 px o golpe 2 não conecta no alcance máximo; limite geométrico ~29 px. NEEDS_HUMAN_REVIEW (feel).
2026-12-12 | Orquestrador (G3) | Templates do templo T01–T08 (30×17; T08 só com sockets S/E/W); solve_level testa socket→socket+retorno, socket→portal e objetivo+retorno por socket; dungeon_forge verifica a saída final e o objetivo opcional pelo lado de entrada | evita aprovar sala cujo par usado pela seed não foi provado.
2026-12-12 | Orquestrador (G3) | T03 redesenhada como galeria (naves) e T06 como arena octogonal | T03/T05/T06 nasceram com geometria quase igual (pilares de canto) — variedade real (skill level-composition-pacing).
2026-12-12 | Usuário + Orquestrador | PCM01 V1.0: repositório público github.com/joaogamesbr68-dot/a-coroa-das-feras- como fonte oficial; branch `desenvolvimento`; posse por trava otimista docs/pcm/lock.json (tools/pcm.py); main só fast-forward | publicação autorizada pelo usuário; sem force push; histórico preservado.
2026-12-12 | Orquestrador (PCM01) | Dependências Python fixadas (requirements.txt + requirements.lock.txt) e tools/setup_env.sh com Godot 4.4.1 oficial verificado por SHA-512/SHA-256; ferramentas aceitam $GODOT | reconstrução reprodutível em clone limpo; reverter = voltar às faixas >=,<.
2026-12-12 | Orquestrador (G3) | Catálogo de inimigos (data/enemies, schema enemy_spec) e regras de encontro (data/encounter_rules.json): 2 fichas de agressão, telegrafia de básicos 18–36 q e de elite/chefes até 60 q, inimigos a ≥ 5 tiles das entradas, dano só em quadros ativos, raiz só em básicos | skill enemy-ai-behaviors (aviso 0,3–0,6 s, tokens, sem ataque inevitável) e GDD (raiz não afeta chefes). Valores HIPOTESE até medição no G4; reversível por dados.
2026-12-12 | Orquestrador (G3) | Fuga de ataque verificada por ferramenta (tools/enemy_catalog.py) contra o herói medido no G2, com reação humana de 15 q (~250 ms); ajustes resultantes: broto 24→33 q, nova mira do Javali-Cerne 24→30 q, mariposa 40→36 q; pisão da Cerva só evitável com esquiva quando o herói está no centro | 24 q deixavam o broto e a 2ª/3ª investida inevitáveis só andando; o pisão vira o teste de esquiva da luta. Reação 15 q é hipótese a validar em playtest (G4/G7).
2026-12-12 | Orquestrador (G3) | Catálogo de desafios preso aos templates: data/challenges/*.json declaram `rooms` e `geometry_tiles.measured` iguais ao que tools/level_metrics.py mede; guardian passa a exigir mixed_encounter | o catálogo não pode divergir do nível (teste de deriva); a luta com a Cerva supõe leitura de telegrafias já exercitada.
2026-12-12 | Orquestrador (G1c) | room_clear travado para clear none/flag na engine (antes só enemies/boss); portão não fecha sobre o herói; chave e porta de item implementadas na engine com a semântica do solver | D2–D4/D1/D7 da QA-G1b: rotas aprovadas pelo solver falhavam na engine (ou passavam sem chave). Alinha a engine ao solver em vez de restringir o formato; contraprova na engine antiga em reports/level_validation/engine_routes_g1c.log.
2026-12-12 | Orquestrador (G1c) | solve_level: sala de 1 socket verifica ida e volta com softlock; zero verificações = FAIL; voador só alcançável por espaço aéreo (sem atravessar paredes) | D6 (PASS vazio) e D5 (voador emparedado suposto alcançável).
2026-12-12 | Orquestrador (G1c) | Guarda perceptual: 8 simetrias + recortes 90/75/50% da referência + janelas 1/2 e 1/3 do candidato, com filtro de variância | D8/D9; sem falso positivo nos PNGs do projeto (teste). Recortes < 50% e restilização ficam para a auditoria humana do G5 (limitação declarada).

## 2026-12-13 — MP01: executável versionado em `releases/` (instancia-A)
- Contexto: o proprietário pediu o executável Windows do MP01 publicado. O ambiente não tem `gh` autenticado e o proxy recusa push de tags (HTTP 403), então não há GitHub Release.
- Decisão: versionar o zip Windows em `releases/MP01/` com `SHA256SUMS.txt`. `tools/pcm.py` aceita até 95 MB só em `releases/` (o resto continua limitado a 20 MB). Reversível: quando houver Releases, mover o binário para lá e parar de versionar novos zips.
- Custo: ~33 MB por versão no histórico. Versionar apenas builds de marcos entregues ao proprietário, não a cada mudança.

## 2026-12-13 — AP01 V3.0: método híbrido derivado da CA01 (proposta reversível, aguarda homologação)
- **Contexto:** o proprietário reprovou integralmente a AP01 V1 e a V2.1 (vetor programático) e pediu reavaliação do método. Ambiente sem geração de imagens, sem GPU e com hosts de modelos e vídeos bloqueados.
- **Decisão:** produzir o herói por **construção modular a partir da ilustração homologada CA01**: recorte por segmentação local, estilização (cor chapada + tinta uniforme), reproporção modular (cabeça 1:1, corpo ×0,56/×0,68) e vetorização (vtracer). Fonte em `art/src/ap01_v3/`, saídas em `art/specs/AP01_V3/`, relatório em `reports/visual_audit/AP01_V3/AP01_V3_relatorio.md`.
- **Justificativa:** é o único caminho disponível que traz desenho de nível profissional (anatomia, gesto, rosto) em vez de coordenadas escritas à mão. Nenhum pixel de terceiros é usado.
- **Reversível:** sim. A V2.1 e a V1 continuam no histórico. Nada foi integrado à Godot.
- **Limitação registrada:** animações exigem novas ilustrações-chave homologadas ou um rig de recortes. Dependências de arte ficam fora do `.venv` do jogo (`.venv-art`, versões fixadas no relatório).

## 2026-12-13 — AP01: V3.0 aprovada como direção base; V3.1 refina sem mudar o método
- O proprietário aprovou parcialmente a V3.0 (direção base, não final) e pediu 7 ajustes: cabeça, olhos, mãos, espada, pernas, detalhes e leitura top-down. A V3.1 (`art/src/ap01_v3/compose_v31.py`) aplica os ajustes como etapas sobre o mesmo pipeline. A V3.0 continua reproduzível.
- A espada foi redesenhada em vetor no mesmo ângulo da CA01: é objeto rígido e a fonte pintada não tinha a forma desejada.
- Ordem fixada pelo proprietário: V3.1 homologada → V4.0 turnaround (frente, costas, lado, 3/4) → animação. Nada é integrado à Godot antes disso.

## 2026-12-13 — AP01 V4.0: herói animado por rig articulado híbrido, integrado como camada visual reversível
- **Método:** rig recortado + substituição de partes (`art/src/ap01_v4/`). A cabeça 3/4 vem do raster da V3.1 (mesma pintura). As cabeças de frente e de costas e as variantes piscando e com dor foram derivadas dela e redesenhadas. O corpo é desenhado parte a parte em vetor (cairo), com a paleta exata da V3.1 em dois tons: túnica, cinto, alça, medalhão, gola com broche, capa como vela com pontas livres, bolsa, braços (manga, antebraço, luva, punho), pernas (calça, cano da bota, pé) e espada. Cada pose é desenhada de novo, com contorno por peça e anel de silhueta. Nenhum quadro é deformação ou rotação da imagem estática.
  - **Motivo:** é o único caminho disponível aqui (sem geração de imagem nem ilustrador) que dá pernas, braços, capa e espada articulados de verdade, com identidade da V3.1 e escala idêntica em todos os quadros.
- **Vistas:** lado (3/4 direita), frente e costas desenhadas. A esquerda é o espelho do lado.
  - **Motivo:** a espada fica na mão da frente e a bolsa e a capa atrás nas duas laterais. O espelho troca a mão da espada, e essa inconsistência foi aceita como hipótese, reversível com uma vista esquerda própria se a revisão humana pedir.
  - As diagonais usam frente ou costas (`Player.facing4()`), como o MP01.
- **Escala:** 120 px de altura (V3.1 103×120 em 1920×1080). Célula 208×176 com pivô no chão (104,156), igual em todos os quadros. Mestres em 4× (`art/specs/AP01_V4/master/`), exportação 1× (`export/`), atlas da engine em `game/assets/hero/hero_v4.png` + `.json`.
- **Sincronia:** os ticks de cada quadro estão no JSON do atlas.
  - Golpe 1: preparação 2 quadros = startup 5; transição, impacto e continuação = ativo 5; o resto = recuperação 12.
  - Golpe 2: preparação = 6, ativo = 5, recuperação = 14.
  - Esquiva = 24, dano = 14, poder = 18, queda = 90.
  - Conferido por `tests/tools/test_ap01_v4_hero.py`.
  - A corrida escolhe o quadro pela distância percorrida (ciclo de 96 px): sem deslizar o pé em nenhuma velocidade.
- **Integração:** `HeroVisual` (filho do `Player`) só lê o estado do jogador e escolhe o quadro. O arco do golpe é uma camada própria (`HeroSlashFX`). `player.gd` ganhou só o gancho visual (`attach_hero_visual` e a chamada em `sync_visual`): velocidade, colisão, alcance, janelas de dano e invulnerabilidade não mudaram. **Reversível:** `-- --hero-mp01` na linha de comando volta ao herói provisório do MP01.
- **Ambiente de arte:** o desenho do corpo usa `cairocffi` (libcairo do sistema), fixado em `cairocffi==1.7.1` no ambiente de arte `.venv-art` (comandos no relatório `reports/visual_audit/AP01_V4/AP01_V4_relatorio.md`; o `.venv` do jogo já tinha a mesma versão).

## 2026-12-13 — Guia de adoção de referência visual adotado como processo de arte (enviado pelo proprietário)
- O proprietário enviou `docs/guia_referencia_visual.md`, que descreve como adotar uma referência e aplicá-la ao jogo inteiro. Ele passa a ser o **processo** do ART PASS 01. Não substitui as autoridades:
  - **The Swords of Ditto** continua como referência canônica de linguagem;
  - **CA01–CA06** continuam como identidade;
  - a **V3.1** é a base de continuidade do protagonista.
- **Aplicação ao AP01 V4.0 (em curso):**
  - o protagonista é a peça-âncora;
  - a validação é feita em captura real do jogo, com GIFs das animações e revisor independente que só reporta (até 15 itens: bloqueia / melhora / detalhe);
  - a comparação lado a lado com imagens de Ditto é mostrada só na conversa, nunca no repositório público.
- **Aplicação ao AP02–AP06 (depois da homologação do herói em movimento):**
  1. decompor a referência em eixos e escrever `docs/estilo_visual.md`, com regras numéricas e paleta em tokens;
  2. extrair do rig do herói uma biblioteca de primitivas compartilhada (contorno por peça, anel de silhueta, dois tons, paleta), usada por cenário, inimigos e interface;
  3. propagar na ordem do guia (personagens → partes → tiles → fundo → objetos e perigos → ícones → efeitos → interface → logo e menus), cada família com comparação lado a lado, no máximo 3 rodadas e captura real.
- Os passos 1 e 2 entram no início do AP02. Não começam antes da homologação do AP01 V4.0, para não propagar uma identidade ainda não aprovada.

## 2026-12-13 — Arte por geração de imagens: caminho B (manual, pelo proprietário)
- **Contexto:** o proprietário reprovou o herói V4.0 (aparência e movimento distantes da referência). Diagnóstico registrado: o teto é o método (imagem montada por código e recortes da CA01), não o número de agentes.
- **Decisão do proprietário:** usar geração de imagens. Primeiro escolheu a forma automática (chave da API do Google); depois recusou o formulário da chave e escolheu a **forma manual (B)**: ele gera as imagens numa ferramenta que já assina, a partir dos pedidos escritos pela instância, e as envia na conversa. Isso flexibiliza, só para a arte, a regra inicial de não depender de ferramentas externas.
- **Primeiro passo:** teste de viabilidade antes de qualquer produção em escala: herói em quatro vistas, corrida de lado com 6 quadros e um trecho do Bosque (grama, caminho, árvore, arbusto, pedras, flores). Pedidos em `docs/art_prompts/AP01_teste_geracao.md`.
- **Regras:**
  - só imagens do projeto (CA01 e V3.1) vão para a ferramenta; nada do Ditto, nem "estilo Ditto" no pedido, para não copiar a arte de terceiros;
  - toda imagem recebida tem a origem registrada em `reports/visual_audit/`;
  - nada é homologado sem o proprietário ver o resultado dentro do jogo.
- **V4.0:** o rig por código (`art/src/ap01_v4/`) fica preservado e integrado no commit `948501e`, como reserva. Não recebe mais correções enquanto o teste não termina.
