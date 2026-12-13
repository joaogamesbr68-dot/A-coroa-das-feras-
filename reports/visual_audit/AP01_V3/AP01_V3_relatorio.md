# AP01 V3.0 — protagonista: reconstrução por mudança de método

**Estado:** NEEDS_HUMAN_REVIEW (homologação artística do proprietário). **Não integrado à Godot**: o MP01 segue com o herói provisório. Nenhuma mecânica e nenhum outro recurso gráfico foram alterados. A V2.1 reprovada **não** foi usada como base.
**Data:** 2026-12-13. **Instância:** instancia-A.

## 1. Investigação das alternativas de produção (com evidência)
| Alternativa | Disponível? | Evidência |
|---|---|---|
| Ferramenta de geração de imagens (serviço ou modelo) | **Não** | Nenhuma ferramenta de geração está disponível na sessão. `huggingface.co`, `civitai.com`, `replicate.com` e `api.openai.com` são recusados pela rede (HTTP 403). Não há GPU (`nvidia-smi` ausente, sem `/dev/dri`); são 4 CPUs e 15 GB de RAM. Nenhum serviço pago foi contratado. |
| Programas de ilustração (Inkscape, Krita, GIMP, Blender) | Não instalados | `command -v` falha para todos. Instalá-los não supriria a mão do desenhista: o desenho continuaria sendo coordenada escrita em código. |
| Vetor programático, Bézier escrito à mão (método da V1/V2.1) | Sim | **Descartado.** Duas reprovações integrais mostram que não alcança anatomia, gesto e acabamento profissionais. |
| **Construção modular a partir de ilustração homologada + preparação técnica (híbrido)** | **Sim** | Método adotado. A CA01 é a única ilustração homologada do herói. Bibliotecas locais do PyPI; o modelo de segmentação `isnet-anime` vem do GitHub (host permitido). |
| Vetorização orgânica do resultado | Sim | `vtracer` converte o render final em SVG de curvas Bézier editáveis. |

**Vídeos REF02–REF04:** continuam **inacessíveis**. A rede da sessão recusa `youtube.com`, `i.ytimg.com`, `gamespot.com` e `store.steampowered.com` (HTTP 403). Tentei também a busca pelo lado do servidor, pelas miniaturas do YouTube (`hq1–3.jpg`, que são quadros do vídeo) e pelas capturas da Steam. Tudo falhou da mesma forma: host fora da lista permitida. Nenhum vídeo é declarado como visto. A análise usa as 6 imagens do proprietário, três delas quadros reais de jogo, e a CA01.

## 2. Método V3.0 (fonte editável: `art/src/ap01_v3/`)
1. **Recorte** (`segment.py`): a segmentação local separa a figura do fundo da CA01. A máscara já está versionada em `art/specs/AP01_V3/ca01_alpha.png`. Lâmina e bota direita foram completadas com polígonos, porque o recorte deixou ambas semitransparentes.
2. **Estilização na resolução nativa** (`compose.py`): a textura de pintura vira cor chapada (filtro mean-shift + bilateral), quantizada em 13 tons mais 3 tons fixos: branco dos olhos e dois tons de aço da lâmina. As linhas da CA01 viram máscara de tinta, sem salpicos de textura.
3. **Reproporção modular:** a cabeça fica em escala 1:1. O corpo é reduzido para ×0,56 na altura e ×0,68 na largura, em torno da base do pescoço. Assim a cabeça passa a ≈45% da altura e os membros ficam mais roliços. A emenda fica escondida pela gola da capa.
4. **Tinta de espessura uniforme:** esqueleto das linhas redesenhado com traço fixo. Massas pretas só nas pupilas; a sombra escura do cabelo vira tom de cabelo. Contorno externo mais grosso, com borda suave.
5. **Saídas** (`art/specs/AP01_V3/`): `hero_v3_full.png` (708×886), `hero_v3_1x.png` (**96×120 px em 1920×1080**, pivô nos pés em (48,118)) e `hero_v3.svg` (vetor editável).

Reprodução, em ambiente de arte separado do `.venv` do jogo:
```bash
python3 -m venv .venv-art
.venv-art/bin/pip install numpy==2.5.5 pillow==13.0.0 opencv-python-headless==5.1.0.95 scikit-image==0.26.0 scipy==1.18.1 vtracer==1.0.0
# só para refazer a máscara: .venv-art/bin/pip install rembg==2.0.92 onnxruntime==1.32.0 && .venv-art/bin/python art/src/ap01_v3/segment.py
.venv-art/bin/python art/src/ap01_v3/compose.py art/specs/AP01_V3
```
Verificado: o script versionado reproduz bit a bit o render apresentado.

**Originalidade:** todo o desenho vem da CA01, concept art do próprio projeto. Nenhum pixel de The Swords of Ditto entra no recurso; as imagens de Ditto foram usadas só para comparar. A segmentação usa um modelo neural local apenas para separar figura e fundo; não houve geração de imagem.

## 3. Entrega para homologação
| Pedido | Arquivo |
|---|---|
| Isolado e ampliado | `reports/visual_audit/AP01_V3/AP01_V3_isolado.png` |
| Escala real de gameplay | `AP01_V3_escala_jogo_1920x1080.png` e `AP01_V3_escala_jogo_recorte_2x.png` |
| Comparação com Ditto (orientação e escala equivalentes) | **somente na conversa**: contém recortes de terceiros e o repositório é público. Escala normalizada para 1080p; o ACF foi espelhado quando a referência olha para a esquerda. |
| Comparação com as reprovadas | `AP01_V3_vs_reprovadas.png` |

## 4. Autoavaliação contra Ditto (mesma escala e orientação)
**Melhorou em relação à V2.1:** desenho de anatomia, rosto, cabelo, postura assimétrica e capa em movimento, todos vindos de ilustração profissional homologada. Proporção chibi com cabeça ≈45% e silhueta legível em 1x.

**Divergências que permanecem:**
1. **Perspectiva:** herda o ângulo da CA01 (altura dos olhos, levemente de baixo). Em Ditto os personagens são vistos levemente de cima. Corrigir exige redesenho da pose, não pós-processamento.
2. **Acabamento ampliado:** em 1x a imagem é limpa. Ampliada, ainda mostra marcas de posterização (manchas de sombra irregulares e algumas linhas internas tremidas). O traço de Ditto é feito à mão e é mais limpo.
3. **Detalhe:** mais elementos que os heróis de Ditto (bolsa, alça, cinto, medalhão, rasgos da capa), todos identidade da CA01. O medalhão perdeu o dourado na quantização.
4. **Cor:** paleta terrosa da CA01; Ditto usa tons mais claros e pastéis.
5. **Corpo:** os membros continuam mais finos que os de Ditto, mesmo alargados.

## 5. Limitação técnica e solução necessária (para as próximas etapas)
- Este método só alcança qualidade profissional **onde existe ilustração homologada para derivar**. Há uma única pose (CA01).
- As animações (parado, andar, ataque, esquiva, dano) precisarão de uma destas soluções:
  - **(a)** ilustrações-chave homologadas de cada pose na câmera de jogo, por um ilustrador ou por uma ferramenta de geração que o proprietário autorize e forneça. O estúdio cuida do recorte, estilização, reproporção, sprite e integração.
  - **(b)** rig de recortes a partir desta V3.0 (cabeça, tronco, braços, pernas, capa e espada animados por transformação). É viável aqui, mas limita a expressividade dos movimentos.
- Para analisar os vídeos, é preciso liberar `www.youtube.com`, `i.ytimg.com` e `www.gamespot.com` nas configurações de rede do ambiente, ou o proprietário enviar quadros dos vídeos.

Próximo passo, **somente após homologação**: decidir entre (a) e (b) para as animações; não avançar ao AP02.
