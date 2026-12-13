# TESTE01 — viabilidade da arte por geração de imagens (caminho B)

Estado: **entregue para avaliação do proprietário**. Não é arte homologada; nenhum gate mudou.

## Origem
- Imagens geradas pelo proprietário na ferramenta de imagens que ele assina, a partir dos pedidos em
  `docs/art_prompts/AP01_teste_geracao.md`, com a CA01 e a V3.1 do projeto como referência. Nenhuma imagem de
  terceiros foi enviada à ferramenta. Recebidas na conversa em 13/12/2026 e guardadas sem retoque em
  `art/generated/teste01/originais/`:
  - `heroi_4_vistas.jpg` (1344×756): frente, costas, lado e 3/4;
  - `heroi_corrida_lado.jpg` (1493×640): corrida de lado, 6 quadros;
  - `grama.jpg` e `terra.jpg` (1024×1024): texturas de chão;
  - `objetos_bosque.jpg` (1152×864): árvore, arbusto, pedra grande, pedra pequena, flores.

## Processamento (reproduzível)
`art/src/teste01/process.py` (ambiente de arte `.venv-art`; uso: `.venv-art/bin/python art/src/teste01/process.py`):
- fundo magenta removido por chave de cor com desmistura da borda (sem halo rosa);
- cada figura recortada pelo seu próprio componente conexo (o pedaço da figura vizinha que invade a caixa é descartado);
- herói: uma escala por folha, nunca por quadro (vistas: 0,218; corrida: 0,282, com a corrida a 95% da altura em pé);
  altura em pé de 118 a 121 px na tela de 1920×1080; pivô no pé, centrado pela cabeça; atlas com as mesmas chaves
  do V4.0 (`game/assets/teste01/hero_teste01.png/.json`);
- texturas de chão: conferida a emenda (grama: diferença média de 2,9 na borda contra 1,8 entre vizinhos internos;
  terra: 1,2 contra 0,1). As duas já vieram sem costura e foram só reduzidas para 256 px (4×4 células);
- objetos reduzidos para a escala do jogo (árvore 224×231 px, pedra grande 78×62 px).
- O processamento só recorta, limpa a borda e reduz. Nenhum desenho foi alterado.

## Integração (reversível)
- Chave: `--arte-teste01` na linha de comando ou `acf/arte_teste01=true` num `override.cfg` ao lado do executável
  (`game/systems/art_test.gd`). Sem a chave, o jogo é o mesmo de antes (MP01 + herói V4.0).
- `game/loader/terrain_art.gd`: grama e terra repetidas no espaço do mundo; trilhas nas mesmas formas do MP01;
  árvores, arbustos e pedras como sprites no Y-sort (o herói passa atrás da copa); manchas de sombra arredondadas
  sob a mata; flores soltas. Casas e água continuam as do MP01.
- `game/player/hero_visual.gd`: lê o atlas de teste quando a chave está ligada. A contagem de quadros da corrida
  e do repouso agora vem do atlas, não é mais fixa.
- Animações que ainda não foram geradas usam a pose parada da direção: corrida de frente e de costas, ataque,
  esquiva, dano, poder e queda. Estão listadas como `faltantes` no JSON do atlas.

## Verificação
- `tools/godot_test.sh`: 12/12 PASS; `unittest discover -s tests/tools`: OK; `kit.py validate`: PASS.
- Replay da vitrine (`tests/ap01_v4/showcase_b01.replay.json`) com a chave: `REPLAY PASS ticks=2092 hp=5 deaths=0`
  (as mecânicas não mudam com a arte).
- Exportação Linux e Windows com o Godot 4.4.1 (exit 0). O binário Linux exportado, com `override.cfg` ao lado,
  rodou a vitrine sob xvfb com a arte de teste ligada (captura no tick 1300). O executável Windows não foi aberto
  em Windows: este ambiente é Linux.
- Pacote: `releases/TESTE01/ACoroaDasFeras-TESTE01-windows.zip` (exe + `override.cfg` + `LEIA.txt`); somas em
  `SHA256SUMS.txt`.

## Evidências nesta pasta
- `TESTE01_vitrine_jogo.mp4`: vitrine gravada direto do jogo (Godot `--write-movie`, 1 quadro por tick,
  2093 quadros para 2092 ticks), com o replay `tests/ap01_v4/showcase_b01.replay.json` e a chave ligada.
- `TESTE01_demo_jogo.mp4`: demonstração com inimigos (`tests/ap01_v4/demo_b01.replay.json`; `REPLAY PASS ticks=1944
  hp=3 deaths=0`; começa com 8 corações, parâmetro só da demonstração).
- `TESTE01_antes_depois.png`: a mesma cena (tick 1300) sem a chave (MP01 + herói V4.0) e com a chave.
- `TESTE01_capturas_jogo.png`: quatro momentos da vitrine com a chave.

## Leitura técnica (para a decisão do proprietário)
- **Cenário:** grama, terra, árvore, arbusto, pedras e flores funcionaram de primeira, sem retoque.
  A mata montada com uma única árvore repetida já forma massas densas.
- **Herói parado:** as quatro vistas são o mesmo personagem (roupa, cores e espada batem). O estilo é mais "anime
  chibi" que a CA01: expressão mais suave e cabelo menos volumoso.
- **Herói correndo:** os 6 quadros mantêm o personagem, mas variam pouco. Pernas e braços mudam pouco entre os
  quadros, então a corrida lê mais como um trote. É o ponto a observar nos vídeos.
- **Ainda provisório:** casas, água, inimigos, interface e as animações do herói não geradas.
