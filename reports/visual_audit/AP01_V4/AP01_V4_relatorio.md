# AP01 V4.0 — protagonista animado e integrado ao jogo

**Status:** NEEDS_HUMAN_REVIEW. A homologação artística é do proprietário e será feita sobre o personagem em movimento. Nenhum gate muda de estado.
**Base de continuidade:** V3.1 (`baa18a4`), identidade da CA01.
**Commit desta entrega:** ver `docs/pcm/CHECKPOINT.md` §0. O hash publicado também é informado na mensagem de entrega.

## 1. O que foi feito

| Item | Resultado |
|---|---|
| Vistas | lado (3/4 direita), frente, costas desenhadas; esquerda = espelho do lado; diagonais usam frente/costas como o MP01 |
| AN01 parado | 8 quadros por vista (+1 quadro de piscada), 9 ticks cada, ciclo de 1,2 s |
| AN02 corrida | 10 quadros por vista, escolhidos pela distância percorrida (ciclo de 96 px): o pé não desliza em nenhuma velocidade |
| AN03 golpe | golpe 1: 11 quadros; golpe 2 (revés, entra pelo combo): 12 quadros; por vista |
| AN04 caminhada | não se aplica: o jogo tem uma só velocidade (320 px/s com aceleração), sem estado de caminhada |
| AN05 reações | dano (3 quadros, rosto de dor), esquiva em rolamento (7), poder da Insígnia (3), queda/derrota (4, vista lateral) |
| Total | 169 quadros desenhados, 22 animações |
| Integração | `HeroVisual` + `HeroSlashFX` (camada própria) no `Player`; reversível com `-- --hero-mp01` |

### Método (e por que não é transformação de imagem estática)
Rig articulado híbrido em `art/src/ap01_v4/`:
- **Cabeça 3/4:** é o raster da V3.1 (mesma pintura, contorno refeito, `v31_head.py`).
- **Cabeças de frente e de costas e variantes piscando ou com dor:** derivadas dela e redesenhadas em `heads.py`: rosto, olhos, franja, nuca e mechas.
- **Corpo:** desenhado em vetor a cada pose, parte por parte (`rig.py`), na paleta exata da V3.1 em dois tons:
  - túnica com cinto, alça e medalhão;
  - gola com broche;
  - capa como vela com pontas livres que reagem ao vento e à corrida;
  - bolsa que balança;
  - braços: manga, antebraço, luva com punho e mão fechada;
  - pernas: calça, cano da bota e pé com rotação própria;
  - espada: punho por baixo da mão, lâmina e guarda por cima.
- **Contorno:** cada parte ganha o próprio contorno escuro, e a silhueta ganha um anel externo, como na V3.1.
- **Poses** (`anims.py`): ângulos de coxa, joelho, pé, ombro, cotovelo, espada, inclinação, torção, capa e bolsa.
  - Na corrida, as pernas alternam com contato, passagem e impulsão, o joelho dobra e o tronco oscila e se inclina. Braço e espada acompanham, a capa se abre e a bolsa balança.
  - No golpe lateral, há:
    - preparação com o braço levado para trás e a espada atrás do corpo;
    - transição com a lâmina em escorço;
    - impacto horizontal com o tronco avançado e o peso na perna da frente;
    - continuação e recuperação.
- **Escala:** a mesma em todos os quadros (120 px de altura em 1920×1080). Nenhum quadro é redimensionado; o pivô no chão é fixo em (104,156) da célula 208×176.

### Arquivos
| Camada | Caminho |
|---|---|
| Fontes (reprodutíveis) | `art/src/ap01_v4/` (`v31_head.py`, `heads.py`, `rig.py`, `anims.py`, `build.py`) |
| Partes-mestre (cabeças) | `art/specs/AP01_V4/master/parts/` |
| Mestres 4× (folha por animação e vista) | `art/specs/AP01_V4/master/<anim>_<vista>.png` |
| Exportação 1× | `art/specs/AP01_V4/export/<anim>_<vista>.png` e `export/frames/` (quadros individuais) |
| Usado pela engine | `game/assets/hero/hero_v4.png` + `hero_v4.json` (+ `.import`) |
| Código de integração | `game/player/hero_visual.gd`, `game/player/hero_slash_fx.gd`, gancho em `game/player/player.gd` |
| Roteiros de demonstração | `tests/ap01_v4/make_demo_replay.py`, `make_showcase_replay.py`, `make_videos.py` |

Reconstrução dos recursos:
```
python3 -m venv .venv-art
.venv-art/bin/pip install numpy==2.5.5 pillow==13.0.0 opencv-python-headless==5.1.0.95 scikit-image==0.26.0 scipy==1.18.1 cairocffi==1.7.1
.venv-art/bin/python art/src/ap01_v4/v31_head.py      # cabeça 3/4 a partir da V3.1 (usa art/src/ap01_v3)
.venv-art/bin/python art/src/ap01_v4/heads.py         # cabeças derivadas
.venv-art/bin/python art/src/ap01_v4/build.py         # 169 quadros, folhas, atlas da engine (~55 s)
godot --headless --path game --import
```

## 2. Sincronia com o combate (60 Hz, `data/controller_params.json`)

| Animação | Quadros (ticks) | Mecânica | Conferência |
|---|---|---|---|
| golpe 1 | preparação 2+3 · transição 1 · impacto 2 · continuação 2 · recuperação 3+2+2+2+2+1 | startup 5 · ativo 5 · recuperação 12 | a lâmina chega ao impacto dentro da janela ativa |
| golpe 2 | 3+3 · 1+2+2 · 2×7 | 6 · 5 · 14 | idem |
| esquiva | 2+4+4+4+4+3+3 = 24 | 24 (invulnerável 12) | rolamento cobre a invulnerabilidade |
| dano | 3+5+6 = 14 | 14 | |
| poder | 4+8+6 = 18 | 18 | |
| queda | 6+6+6+72 = 90 | 90 | |

Teste: `tests/tools/test_ap01_v4_hero.py` (vistas presentes, contagem de quadros dentro da faixa pedida, soma dos ticks por fase, tamanho do atlas).

## 3. Mecânica preservada
- `player.gd` ganhou só duas coisas: a função `attach_hero_visual()`, chamada no fim de `configure()`, e a chamada a `HeroVisual.update_from()` dentro de `sync_visual()`.
- Velocidade, aceleração, colisão, alcance, janelas de dano, invulnerabilidade e esquiva não mudaram.
- O desenho provisório do MP01 continua no código e volta com `-- --hero-mp01`.
- A camada `HeroVisual` só lê o estado do jogador e nunca escreve nele.

## 4. Resultados, vídeos e limitações
_(em andamento: gravações do jogo em curso; esta seção é preenchida ao fechar a entrega)_
