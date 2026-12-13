# QA independente — AP01 V4.0 (herói animado integrado)

- **Papéis:** auditor-visual + qa-regressao (revisor independente; não produziu o trabalho; não corrigiu nada).
- **Objeto:** commit `564c109` (comparado com `baa18a4`), cópia limpa via `git archive` em diretório temporário. Nenhum arquivo de produção foi editado; nada foi commitado.
- **Data:** 2026-12-13. Godot 4.4.1 (headless e xvfb + llvmpipe/OpenGL 3), Python 3.13 (Pillow/numpy; opencv 5.1.0 + cairocffi só para a reconstrução do atlas).
- **Limites:** não tenho imagens de *The Swords of Ditto*; a linguagem visual foi julgada em termos gerais (legibilidade, fluidez, acabamento de indie comercial). A homologação artística final é do proprietário; este parecer **não aprova** nada.

## Veredito: **NÃO APTO** (para homologação humana na forma atual)

| Frente | Resultado |
|---|---|
| Integração, mecânica e regressão | **APTO.** Todos os testes passam. Os traces de 26 replays são idênticos byte a byte com o herói V4 e com `--hero-mp01`. O diff de `player.gd` só acrescenta ganchos visuais. A reversão com `--hero-mp01` funciona. |
| Sincronia quadros × janela de dano | **APTO com detalhes.** Q0–1 = startup e Q2–4 = ativo nos dois golpes e nas 3 vistas. O primeiro tick de dano e o congelamento de acerto caem no quadro de transição, não no de impacto (item 5). |
| Arte e animação, frente aos critérios da ordem | **NÃO APTO.** Três critérios explícitos falham de forma mensurável: trajetória e recuperação da lâmina (item 1), golpes de frente e costas (item 2) e corrida sem deslizamento (item 3). |

As correções concentram-se em `art/src/ap01_v4/anims.py`, com um ajuste opcional em `hero_slash_fx.gd`. A integração pode ficar como está. Recomendo corrigir os itens BLOQUEIA antes de levar ao proprietário.

---

## 1. Comandos executados e exit codes

| # | Comando (resumo) | Exit | Resultado |
|---|---|---|---|
| 1 | `git archive 564c109 \| tar -x -C <copia>` | 0 | cópia limpa |
| 2 | `godot --headless --path . --audio-driver Dummy --import` | 0 | import ok |
| 3 | `python -m unittest tests/tools/test_ap01_v4_hero.py -v` | 0 | 5/5 OK (`logs/unittest_ap01_v4.log`) |
| 4 | `bash tools/godot_test.sh` | 0 | `TESTS PASS: 12/12` (`logs/godot_test.log`). O "Parse JSON failed" vem do teste negativo de save. |
| 5 | 26 replays (`tests/routes/**` + `demo_b01`) × 2 (padrão e `--hero-mp01`) com `--headless --replay F --trace CSV` | 0 em 52/52 | 26/26 `REPLAY PASS`; **trace idêntico** V4 × MP01 em 26/26 (`logs/replays_v4_vs_mp01.txt`) |
| 6 | `tests/mp01/run_playthrough.sh 1 7` (playbot, partida completa) | 0 | seeds 1 e 7: `PLAYBOT PASS`, final alcançado, 0 quedas (`logs/mp01_playthrough_seeds_1_7.log`) |
| 7 | `git diff baa18a4 564c109 -- game/player/player.gd` | 0 | +10 linhas: `attach_hero_visual()` e a chamada `update_from` em `sync_visual`. Nenhuma linha de física, colisão, dano, tempos ou i-frames alterada. `data/controller_params.json` intocado. |
| 8 | `xvfb-run … --fixed-fps 60 -- --replay ../tests/ap01_v4/demo_b01.replay.json --capture-seq DIR --capture-from 396 --capture-to 430` e `600..1350` | 0 / 0 | 786 ticks capturados, **0 ticks ausentes**, `REPLAY PASS` |
| 9 | `-- --level LAB01 --capture PNG --capture-frames 10`, padrão e `--hero-mp01` | 0 / 0 | E10 |
| 10 | `--resolution 1920x1080 / 1280x720 / 960x540 -- --replay lab/attack_single …` | 0 / 0 / 0 | E13 |
| 11 | `art/src/ap01_v4/build.py` numa segunda cópia limpa | 0 | atlas reconstruído **bit a bit idêntico** (0 px diferentes; JSON igual) |
| 12 | Scripts de medição (alpha, baseline, centróide, pés, sincronia), só no scratchpad | 0 | `logs/metricas_quadros_atlas.txt` |

---

## 2. Achados priorizados (15)

### BLOQUEIA

**1. A recuperação gira a espada até 319° e refaz a silhueta do impacto. Isso lê como um segundo golpe.**
- **Onde:** `anims.py`, `attack1()`/`attack2()`: `rec = [blend(k_hold, b, …)]`. `_mix` interpola o ângulo da espada como número, pelo caminho longo.
- **Ângulos medidos por quadro** (campo `sword`):
  - `attack1_front`: 236 → 40 (**196°**). Q8 = 103°, quase a pose da transição.
  - `attack1_back`: −96 → 200 (**296°**). Q7 aponta para cima como o impacto Q3.
  - `attack2_back`: −128 → 191 (**319°**).
  - `attack1_side`: Q8 = 83°, quase o impacto (98°).
- **Em jogo** (E04, t946–956): a espada volta a apontar para cima em t950 e cruza as costas em t951–953, em cerca de 8 ticks, depois que o dano já acabou.
- **Por que bloqueia:** contraria "trajetória clara da lâmina / recuperação" e "não é uma espada girando". Gera leitura falsa de acerto.
- **Evidência:** E03 (quadros marcados "giro") e E04.

**2. Golpes de frente e de costas: o corpo fica quase estático e o quadro de impacto não aponta a lâmina para o alvo.**
- **Tronco:** em frente e costas, `lean` = 0 em todas as poses. `Pose.twist` existe em `rig.py`, mas **nunca é atribuído nem lido** (nem em `anims.py` nem nos renderizadores), ou seja, não há rotação de tronco em nenhuma vista.
- **Deslocamento:** em `attack1_front`, o corpo se move no máximo 8 u (≈1,1 px) na horizontal e 18 u (≈2,5 px) na vertical. As pernas quase não mudam.
- **Impacto, `attack1_front` Q3:** a lâmina aponta para baixo **dentro do corpo**. A silhueta tem 63 px de largura, mais estreita que o idle (82 px).
- **Impacto, `attack1_back` Q3 e `attack2_back` Q3:** a ponta fica só 3 px acima da cabeça (y0 = 36 contra 39 no idle). A continuação vai para o lado.
- **Impacto, `attack2_front` Q3:** a lâmina fica na horizontal, para a direita da imagem.
- **Consequência:** a direção do golpe só é lida pelo arco do VFX (E05, E04). Em frente e costas, a animação fica perto do "espada girando em torno de figura parada" que a ordem veda. Faltam a rotação de tronco e a transferência de peso pedidas.
- **Ressalva:** a vista lateral é melhor (inclinação de ±13°, avanço de 3–3,6 px, pernas abertas).
- **Evidência:** E03 e E05.

**3. A corrida desliza os pés e não tem fase aérea. Frente e costas correm no lugar.**
- **Vista lateral (geometria de `_leg_side`, conferida pelo atlas):**
  - O pé de apoio recua **20,5 px** em 5 quadros, enquanto o chão percorre 48 px no meio ciclo (`run_cycle_px` = 96 / 10 quadros).
  - O deslizamento é de **≈57 %**, cerca de 27 px por passo.
  - Os dois pés ficam a até ~4 px do chão em 5 dos 10 quadros (dupla sustentação). Isso é andamento de caminhada rápida, não de corrida.
- **Em jogo** (t396–430, E09): nenhum pé fica fixo em coordenadas de mundo. O trecho de bota mais baixo avança ≈4–5 px por tick, enquanto o herói avança 5,33 px por tick.
- **Frente e costas** (`run()`, ramo else): a perna só sobe e desce. O pé apoiado não acompanha o chão (100 % de deslizamento na vertical), o que é comum em top-down.
- **Leitura a 1×:** coxa + canela = 112 u ≈ **15,6 px**. Calça (120,69,55) e bota (141,82,60) viram uma massa marrom, e a flexão do joelho não se lê (E02, E09).
- **Por que bloqueia:** a ordem diz "sem deslizamento de pés". Com pernas de 15,6 px a 320 px/s, algum deslizamento é inevitável. A tolerância é decisão do proprietário, mas o valor atual é grande e não foi declarado.

### MELHORA

**4. A trajetória da lâmina e o arco do VFX não coincidem.**
- **`attack1_back`:** a lâmina termina à **esquerda** (Q4–Q5, horizontal), mas o arco varre da esquerda para a **direita** (`hero_slash_fx.gd`: `cw = true` fora da vista lateral). Em t929–932 a lâmina aponta para um lado e o arco termina do outro (E04).
- **`attack1_side`:** a lâmina vai de trás, por baixo (Q2 curta, apontando para baixo), para a frente (Q3) e depois para baixo (Q4–Q5). O arco desce do alto para baixo (E12, t811–815).
- **Arco solto da espada:** o arco tem raio de 0,62 × alcance (62/69 px) a partir do peito, longe da ponta da lâmina do sprite. Ele lê como efeito separado, não como rastro.
- **Ordem de desenho:** no ataque para cima, o arco é desenhado por cima da cabeça. Por ser filho desenhado depois do sprite, deveria ficar atrás.

**5. O congelamento de acerto mostra o quadro de transição, não o de impacto.**
- **Causa:** o dano começa em f = startup, que é Q2 (1 tick). Com `world.gd:369` (`hitstop = 3`), o herói fica parado em Q2 por 4 ticks. O VFX fica em 20 % (`prog = 1/5`).
- **Efeito:** em `attack1_side`, o quadro congelado é justamente o mais fraco (lâmina curta apontando para baixo). Em jogo (E12, t825–828, golpe 2) o congelado é Q2.
- **O teste não pega isso:** a pose "IMPACTO" (Q3) só aparece depois do congelamento, e o teste unitário só confere as somas.

**6. Espelho da vista esquerda: espada, bolsa, alça e broche trocam de lado.**
- Na frente e nas costas, a espada está na mão **esquerda** do personagem (lado direito da imagem na frente, lado esquerdo nas costas). A bolsa fica no quadril direito.
- Na esquerda espelhada, a espada passa para a mão direita e a bolsa para o quadril esquerdo.
- **Em jogo** (E06, t1134→t1135 e t1154→t1155): ao virar entre esquerda e baixo (ou cima), a espada e a bolsa saltam de lado em 1 quadro.
- Direita ↔ frente é consistente.
- **Opções para o proprietário:** aceitar (prática comum), desenhar a vista esquerda própria ou ajustar a frente e as costas.

**7. O corpo do rig ficou simplificado em relação à V3.1.**
- **Identidade preservada:** cabeça (raster da própria V3.1), paleta, capa, bolsa, medalhão e espada.
- **Perdas na mesma escala (E14):**
  - túnica virou bloco retangular com um traço vertical;
  - braços viraram tubos com punhos redondos;
  - pernas ficaram retas e juntas;
  - botas sem a dobra e sem o gesto da V3.1.
- **Rosto de frente** (`head_front`): olhos ovais sem sobrancelha ou boca visíveis. Lê mais "neutro e infantil" que o 3/4 determinado da V3.1 e o sorriso da CA01 (E01).

**8. A esquiva (bola) é idêntica nas 3 vistas e gira no plano da tela.**
- Q1–Q4 são os mesmos pixels em `dodge_side/front/back`. Ao rolar para cima ou para baixo, a bola gira como roda vista de lado.
- Não aparecem cabelo nem cabeça por 16 ticks, o que tira a identidade nesse trecho.
- A base da bola oscila 8 px (y 155–163) e o centróide oscila ±4 px. Em y = 163 a bola fica 5 px abaixo da linha dos pés.
- `dodge_back` Q0 flutua 9 px acima do chão (base 149 contra 158).
- **Evidência:** E08.

**9. A queda (`dead_side`) usa rotação da imagem inteira.**
- Q2 e Q3 vêm de `render()`, que usa `extras["fall"]` com `cv2.getRotationMatrix2D` (50° e 90°). É a técnica de "girar imagem estática" que a ordem rejeita para corrida e golpe.
- Q1 (ajoelhado) afunda 9 px abaixo do chão (base 167 contra 158).
- Existe só a vista lateral (espelhada), o que é aceitável.

### DETALHE

**10. Tempo visível ligeiramente menor que o do atlas.**
- **Causa:** o estado termina no mesmo tick do último quadro.
- **Efeito por animação:**
  - `attack1`: Q10 **nunca aparece** (21 de 22 ticks).
  - `attack2`: Q11 aparece 1 de 2 ticks.
  - esquiva: Q6 aparece 2 de 3 ticks.
  - dano: [4, 5, 5] contra [3, 5, 6].
  - poder: [5, 8, 5] contra [4, 8, 6].
- **Pelos traces:** ATTACK = 21 ticks, DODGE = 23, CAST = 18, DEAD = 94 (90 + 4 de congelamento).
- **No combo:** o golpe 1 é cortado em f = 13 (Q5), como previsto.
- **Teste:** `test_ap01_v4_hero.py` confere as somas, mas não a janela visível.

**11. Pivô entre vistas.**
- **Dentro de cada animação, estável:** a base oscila 0 px em idle side/front, 1 px em idle_back, hurt e cast, e 1–3 px nos golpes.
- **Recortes:** nenhum quadro encosta na borda da célula (margem mínima de 8 px, na queda).
- **Entre vistas:** o centróide dos pés é side 106,5 / front 103,5 / back 99,5–101 (pivô em 104). Isso dá saltos de 3–7 px ao virar, e de 5 px entre direita e esquerda.
- **Base:** varia 157–159 entre vistas.
- **idle_back:** deriva 1,5 px no ciclo e é quase estático (5–71 px de alpha alterados entre quadros, contra 70–150 nas outras vistas). O emendamento do loop é limpo em todas as vistas.
- **Detalhe:** `metricas_quadros_atlas.txt`.

**12. Artefatos raster nas cabeças, em escala mestre (E11).**
- `head_front`: buraco e serrilhado na lateral do cabelo, fragmentos de traço na franja.
- `head_34`: mancha sem contorno na nuca.
- Não se veem a 1×. Importam se os mestres forem usados em interface ou divulgação.

**13. Resolução menor no motor.**
- Configuração atual: `default_texture_filter = 1` (linear), atlas sem mipmaps, `stretch = canvas_items`.
- A 960×540 o motor quebra contornos e serrilha mais que uma redução ideal (E13). Continua legível; em movimento deve cintilar.
- A 1280×720 a qualidade é boa (E07, E13).
- O herói tem 120 px de altura em 1080p (11 % da tela). É bem legível em 1080 e 720. Em 540, as pernas viram dois blocos, e o golpe de frente depende do VFX.

**14. Integração de cena.**
- **HUD:** no spawn do LAB01, a cabeça do V4 (mais alta que o MP01: ~118 px contra ~87 px) fica sob os corações do HUD (E10).
- **Hurtbox:** `hurt_r` = 22 e `body_h` = 44 cobrem só a metade inferior do sprite novo. Isso não muda a mecânica (é o requisito), mas vale registrar para a leitura de combate no G2.
- **Sombra:** não duplica (o `_draw` do MP01 retorna cedo).

**15. Processo e documentação.**
- `rig.py` diz "decisão registrada em docs/decisions.md", mas **não há entrada da V4** no `decisions.md`.
- `docs/decisions.md` (V3.1) e `docs/pcm/CHECKPOINT.md`, no commit, ainda dizem "nada é integrado à Godot antes disso / não integrar na Godot sem aprovação". Mesmo assim, o V4 é o **padrão** do jogo, com opt-out por `--hero-mp01`. Se a nova ordem do proprietário autorizou isso, falta registrá-la. Se não, o V4 deveria ser opt-in até a homologação (ver CLAUDE.md, "sem consolidar arte não homologada").
- `build.py` cita `.venv-art`, que não existe no repositório, e opencv não está em `requirements*.txt`. Reconstruí com outro ambiente e obtive resultado idêntico.
- **Nota posterior, não auditada:** o HEAD atual (`33d6cfd`, depois de `d3a0d30` e `6fcfe1e`) já tem em `docs/decisions.md` a entrada "2026-12-13 — AP01 V4.0: herói animado por rig articulado híbrido, integrado como camada visual reversível". O primeiro ponto deste item fica resolvido. Falta conferir se a entrada substitui explicitamente a frase "nada é integrado à Godot antes disso" (linha 51, ainda presente) e se o CHECKPOINT foi atualizado. Esses commits ficam fora do escopo desta auditoria.
- A árvore de trabalho tem `tests/ap01_v4/make_videos.py` modificado. Não foi alterado por este revisor.

---

## 3. Sincronia com a janela de dano (60 Hz)

O frame visual é escolhido por `_frame_by_ticks(ticks, st_t - 1)`. Esse é o mesmo `f = st_t - 1` de `Player._tick_attack`, que começa em f = 0 no tick do aperto (`_start_attack` faz `st_t = 1` e chama `_tick_attack`).

| Golpe | startup / ativo / recuperação (`controller_params`) | ticks do atlas | Q0–1 | Q2–4 | resto | visível |
|---|---|---|---|---|---|---|
| slash1 | 5 / 5 / 12 = 22 | [2,3,1,2,2,3,2,2,2,2,1] | 5 = startup ✔ | 5 = ativo ✔ | 12 | f 0–20 (21 ticks) |
| slash2 | 6 / 5 / 14 = 25 | [3,3,1,2,2,2,2,2,2,2,2,2] | 6 ✔ | 5 ✔ | 14 | f 0–23 (24 ticks) |

Os mesmos tempos valem nas 3 vistas.

| Estado | Duração no `player.gd` | Atlas | Observação |
|---|---|---|---|
| esquiva | `dodge_frames` 24 (i-frames f0–11) | 24 [2,4,4,4,4,3,3] | os i-frames cobrem Q0–Q3: mergulho e início da bola |
| dano | 14 | 14 [3,5,6] | mais 4 de congelamento, mostrando Q0 |
| poder | 18 | 18 [4,8,6] | — |
| queda | 90 até `on_player_dead` | 90 [6,6,6,72] | — |

- **Corrida:** escolhida por distância. Q = floor(run_dist / 9,6) mod 10; a 320 px/s dá 1,8 tick por quadro, 18 ticks por ciclo e 6,7 passos/s. A alternância 2,2,2,2,1 é aceitável.
- **VFX:** ativo de f = startup até startup + ativo + 4, varrendo durante o ativo e sumindo depois. É um nó próprio (`HeroSlashFX`), desenhado por código e independente do atlas. ✔

---

## 4. Originalidade

- O atlas é gerado por código (`cairocffi`) a partir de partes desenhadas no rig e da cabeça raster da **V3.1 do próprio projeto**.
- A reconstrução a partir das fontes é **bit a bit idêntica**. Não há imagem externa no pipeline nem no commit, que só acrescenta arquivos AP01_V4, código e testes.
- **Não encontrei indício de cópia** de material de terceiros. A "bola" de esquiva e o arco de golpe são convenções genéricas do gênero.
- Não baixei nem incluí imagens de terceiros. A CA01 em E01 é conceito do próprio projeto (`references/CA/`).

## 5. Ritmo de quadros (captura × jogo real)

- Nas minhas capturas (`--fixed-fps 60`), nenhum número de tick foi pulado em 786 ticks (t396–430 e t600–1350). A fluidez foi julgada por ticks consecutivos e pelos tempos do atlas, como pedido.
- **Jogo real:** com `physics_jitter_fix = 0.0` e sem interpolação de física, o visual do herói só muda em `sync_visual` (1× por tick).
- Em monitores diferentes de 60 Hz, ou com quadros lentos, haverá repetição irregular de quadros (judder) no herói e na câmera.
- Isso é uma questão geral do projeto, não um defeito desta animação. Sugiro avaliar no G7 com build real.

## 6. Evidências (≈3,6 MB)

| Arquivo | Conteúdo |
|---|---|
| E01_identidade_CA01_V31_V4.png | CA01, V3.1 e idle V4 nas 3 vistas |
| E02_corrida_side_mestre.png | pernas da corrida lateral (mestre) |
| E03_ataques_frente_costas_1x.png | golpes de frente e costas, com impacto e quadros de giro marcados |
| E04_ingame_ataque_cima.png | ataque para cima em jogo: lâmina × arco e giro na recuperação |
| E05_ingame_ataque_baixo.png | combo para baixo em jogo |
| E06_espelho_esquerda.png | turnaround e troca de lado em jogo |
| E07_legibilidade_resolucoes.png | 1080 / 720 / 540, reduções Lanczos da captura |
| E08_esquiva_queda.png | esquiva e queda |
| E09_ingame_corrida.png | corrida em jogo |
| E10_mp01_vs_v4.png | `--hero-mp01` × padrão |
| E11_cabecas_artefatos_mestre.png | artefatos das cabeças (mestre) |
| E12_ingame_ataque_esquerda.png | ataque para a esquerda, com acerto e congelamento em t825–828 |
| E13_render_motor_resolucoes.png | render real do motor em 720 e 540 |
| E14_V31_vs_V4_mesma_escala.png | V3.1 × V4 na mesma escala |
| `logs/` | unittest, godot_test, replays V4 × MP01, playthrough, métricas |

## 7. O que precisa de reteste após correção

- `test_ap01_v4_hero.py`. Sugiro acrescentar:
  - ângulo da espada monotônico na recuperação (|Δ| ≤ 180° entre quadros);
  - janela visível igual a soma − 1.
- `tools/godot_test.sh`.
- Os 26 replays com comparação de trace V4 × MP01.
- `run_playthrough.sh 1 7`.
- Nova captura em jogo dos 4 sentidos de ataque (incluindo um acerto do golpe 1) e da corrida.
