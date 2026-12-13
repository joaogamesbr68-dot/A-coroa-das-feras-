# MP01 — Mínimo Protótipo Jogável — relatório de entrega

Data: 2026-12-13 · Instância: instancia-A · Branch: `desenvolvimento`
Status do marco: **ENTREGUE — aguarda avaliação humana** (o produtor não se autoaprova; nenhum gate mudou de estado por causa desta entrega).

## 1. O que foi entregue
Uma partida completa e jogável do começo ao fim, usando os sistemas que já existiam (movimento, combate, templo por seed, save, HUD) e completando o que faltava para a experiência:

| Escopo pedido | Onde está no jogo |
|---|---|
| Protagonista controlável | herói com movimento em 8 direções, combo de 3 golpes e esquiva com invulnerabilidade (`game/player/player.gd`) |
| Cenário explorável | Vila do Musgo (V01, 4 moradores, descanso), Bosque de Musgo (B01, toca secreta com baú), Clareira (M01), Portão de raízes (P01) — `levels/world/` |
| Inimigos funcionais | javali (investida telegrafada), broto (salto em área), mariposa (esporos à distância), guardião de pedra (escudo frontal, pisão) — `game/enemies/` |
| Mini-chefe e chefe | Javali-Cerne (investida tripla, fase 2 com pedras) e Cerva Guardiã (investida, pisão, linhas de raízes, fase 2, **libertação**, não morte) |
| Entrada de masmorra | trilha norte da clareira, travada até vencer o Javali-Cerne → Templo (6 salas, ordem por seed) |
| Quebra-cabeças | alavanca e portas, bloco sobre placa de pressão, ponte levadiça com selo, galeria de espinhos, sala de raízes |
| Recompensa / objetivo | Coração de Musgo (+1 vida, baú do bosque), Insígnia da Passagem (poder L) que abre o portão de raízes; objetivo final: atravessar o portão |
| Vitória | arco do portão de raízes → tela final com tempo e quedas → volta ao título |
| Derrota | tela "Você caiu": [E] levanta na última pedra de descanso, [Esc] volta ao título |
| Interface | corações de vida, ícone da Insígnia, nomes de área, avisos, diálogos, pausa com opções, acessibilidade e remapeamento |
| Reinício | título → Novo jogo (nova seed) / Continuar; pausa → Salvar e voltar ao título |

Arte: **provisória, desenhada por código** (`game/loader/terrain_art.gd`, desenho do herói, inimigos, objetos e título), na paleta e na linguagem da bíblia artística (formas cheias com contorno escuro e leitura top-down, à maneira de The Swords of Ditto). Não substitui a produção do G5.

## 2. Como jogar
Instruções completas: [`docs/MP01_COMO_JOGAR.md`](../../docs/MP01_COMO_JOGAR.md).
- **Windows:** `releases/MP01/ACoroaDasFeras-MP01-windows.zip` → extrair → `ACoroaDasFeras.exe`.
- **Editor Godot 4.4.1:** importar `game/project.godot` → F5.
- **Linha de comando:** `godot --path game` (título) ou `godot --path game -- --new-game`.

## 3. Evidência (comandos reais, exit e log)
| Verificação | Comando | Resultado |
|---|---|---|
| Partida inteira jogada pelo bot no engine, as 12 ordens possíveis do templo | `tests/mp01/run_playthrough.sh 1 3 4 5 6 7 11 13 14 18 23 32 35` | **13/13 PASS**, 0 quedas, 1–4 de dano, 11 532–13 453 ticks (~3,2–3,7 min de jogo) — `reports/mp01/playthrough_12ordens.log` |
| Testes de engine (inclui derrota/retorno e gatilho final/trava do templo) | `tools/godot_test.sh` | exit 0, **12/12 PASS** — `reports/mp01/godot_test_mp01.log` |
| Níveis do mundo | `python tools/level_lab.py check levels/world/*.lvl.json` | 4/4 PASS |
| Contratos do kit | `python tools/kit.py validate` | PASS (40 contratos) |
| Export Windows | `godot --headless --path game --export-release "Windows Desktop"` | exit 0 |
| Export Linux + execução real do binário exportado | `godot --headless --path game --export-release "Linux"`; o binário jogou P01 sob Xvfb e capturou a tela final com o texto atual | PASS |

O bot usa a mesma entrada que o jogador (ações por tick) e só sabe a rota gerada pelo solucionador de níveis; ele **não** prova que a dificuldade está boa para uma pessoa.

### Checksums (SHA256)
Ver `releases/MP01/SHA256SUMS.txt`.

## 4. Capturas reais
`reports/mp01/captures/` — quadros do engine (1920×1080 reduzidos a 1280×720) de uma partida completa do playbot (seed 1):
01 título · 02 vila · 03 bosque · 04 investida do Javali-Cerne · 05 ponte de água do templo · 06 blocos · 07 galeria de espinhos · 08 descanso · 09 Cerva com linhas de raízes · 10 Insígnia · 11 retorno ao bosque · 12 tela final · 13 tela de derrota.

## 5. Limitações conhecidas
1. **Arte provisória** feita por código; sprites, animações e cenários definitivos são G5 (não iniciado, nenhuma auditoria visual).
2. **Sem áudio novo** além do que já existia; G6 não iniciado.
3. **Valores de combate e inimigos são hipóteses.** A QA independente do G2 deu FAIL e a remediação G2b feita pela instancia-B **não foi recuperada** (commits locais dela não chegaram ao GitHub; ver `docs/pcm/INSTANCIA_B_RECUPERACAO.md`).
4. **O executável Windows não foi aberto em Windows** (ambiente Linux sem Wine). O mesmo projeto exportado para Linux abriu e jogou normalmente.
5. Executável **não assinado**: o Windows SmartScreen pode alertar.
6. **Sem GitHub Release:** o `gh` não está autenticado e o envio de tags é bloqueado pelo proxy (HTTP 403), por isso o zip está versionado em `releases/MP01/`.
7. A área secreta B02 e o restante do escopo VS01 ainda não estão no protótipo.
8. Dificuldade não calibrada com pessoas; o playbot vence com 1–4 de dano.
9. Estados dos gates **inalterados**: G0 NEEDS_HUMAN_REVIEW (paleta e escala); G1 FAIL (achados D1–D9 da QA-G1b em remediação); G2, G3 e G4 NOT_RUN; G5–G7 NOT_RUN.

## 6. O que vem depois (VS01)
Com o MP01 jogável, o foco volta à vertical slice: produção artística (herói CA01, Cerva CA05, inimigos, cenários) seguindo The Swords of Ditto e as concept arts CA01–CA06, sensação de jogo (feel) e áudio. Checkpoints PCM01 continuam a cada etapa.
