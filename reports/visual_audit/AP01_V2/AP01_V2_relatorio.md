# AP01 V2.1 — protagonista: pose-base estática para homologação

**Estado:** NEEDS_HUMAN_REVIEW (homologação artística do proprietário). Esta pose **não foi integrada à Godot**: o MP01 jogável continua com o herói provisório. Nenhuma mecânica e nenhum outro recurso gráfico foram alterados.
**Data:** 2026-12-13. **Instância:** instancia-A.

## Entrega
| Pedido | Arquivo |
|---|---|
| Protagonista isolado e ampliado | `reports/visual_audit/AP01_V2/AP01_V2_isolado.png` (vetor 4x, sprite 1x sobre grama, pedra e fundo neutro, e 2x por vizinho mais próximo) |
| Protagonista em escala real de jogo | `AP01_V2_escala_jogo_1920x1080.png` (quadro real do MP01 com a V2.1 colada em 1x) e `AP01_V2_escala_jogo_recorte_2x.png` |
| Comparação com as versões reprovadas | `AP01_V2_vs_reprovadas.png` (MP01 provisório, AP01 V1 e V2.1, em 1x e 3x) |
| Comparação lado a lado com The Swords of Ditto | entregue **apenas na conversa**, fora do repositório: contém recortes das imagens de terceiros (o repositório é público) |
| Fonte editável | `art/src/hero_v2.py` (gera o SVG; usa `art/src/svgkit.py`) |
| Renders | `art/specs/AP01_V2/hero_v2.svg`, `hero_v2_1x.png` (147×147, pivô nos pés em (71,135), ≈120 px de altura), `hero_v2_4x.png` |

Para regenerar: `.venv/bin/python art/src/hero_v2.py art/specs/AP01_V2`.

O registro da V1 reprovada (fonte da folha de sprites) está em `art/src/chara.py` e `art/src/hero.py`. Ele fica só como histórico e não deve ser usado.

## Referências analisadas
- **REF01 (6 imagens anexadas pelo proprietário):** arte-chave, praça da vila (gameplay), praia com combate (gameplay), folha de inimigos, arte promocional com macaco e lago com combate (gameplay). Três delas são quadros reais de jogo e serviram de base para a escala e a perspectiva.
- **REF05, CA01:** `references/CA/CA01.png`. Dela vêm a identidade: cabelo castanho revolto, capa verde com broche dourado, túnica creme, cinto, alça e bolsa de couro, luvas e botas marrons e espada curta.
- **REF02–REF04 (vídeos):** **não acessados.** A rede desta sessão recusa `youtube.com`, `i.ytimg.com` e `gamespot.com` (HTTP 403, host fora da lista permitida). Não declaro nenhum vídeo como visto. A análise de movimento e de timing fica para quando os hosts forem liberados nas configurações de rede do ambiente, ou quando o proprietário enviar quadros dos vídeos. Isso não afeta uma pose estática, mas afetará as animações.

## Princípios observados nas imagens e como foram aplicados
| Aspecto | Observado (Ditto, quadros de jogo) | V2.1 |
|---|---|---|
| Proporção | cabeça com cabelo ou chapéu ≈ metade da altura; corpo mais estreito que a cabeça; pernas curtas | cabeça com cabelo ≈ 56% da altura; corpo estreitado (×0,86); pernas e botas curtas |
| Perspectiva | 3/4 visto de cima; topo da cabeça visível; rosto baixo na cabeça; pés no chão sem horizonte | topo do cabelo visível, rosto na metade inferior da cabeça, pivô nos pés |
| Contorno | escuro quase preto, espesso e uniforme na silhueta, mais fino por dentro | contorno da silhueta único e mais grosso (#2B2329); linhas internas mais finas |
| Olhos | grandes, brancos, aro fino, pupila preta lisa sem brilho | iguais: aro fino e pupila lisa; sem sobrancelha (CA01 tem sobrancelhas, mas em 1x elas viravam "óculos") |
| Cabelo e chapéu | massas grandes e simples com poucas linhas internas | mechas largas varridas para a direita (cabelo revolto da CA01), franja acima dos olhos, 4 linhas internas |
| Cor e sombra | cores chapadas, um tom de sombra por material, sem brilho especular | 1 sombra por material; sem brilho na lâmina, no broche ou no cabelo |
| Mãos | punho redondo tipo luva, quase sem dedos | luvas redondas com uma única linha de dedos |
| Escala na tela | personagens com ≈110–125 px de altura (normalizado para 1080p) | ≈120 px em 1920×1080 (grade de 64 px) |
| Detalhe | pouco detalhe interno em escala de jogo | costuras, brilhos e talismã removidos (a art bible já pede simplificar talismã e costuras); ficaram cinto, alça, bolsa e broche |

## Autoavaliação contra as referências e refinamentos feitos
1. A primeira montagem tinha o corpo mais largo que a cabeça, contorno grosso demais, brilho nos olhos e detalhe demais no tronco. Corrigi estreitando o corpo, aumentando a cabeça, afinando as linhas e deixando as pupilas lisas.
2. Na escala de jogo, o aro grosso dos olhos, a sobrancelha e as pontas da franja sobre os olhos formavam um **aro de óculos**. Corrigi com aro fino, sem sobrancelha e com a franja levantada, deixando uma faixa de pele acima dos olhos.
3. As luvas tinham duas linhas de dedos. Reduzi para uma.

**Divergências que permanecem (conscientes):**
- O traço é vetorial limpo; o Ditto tem traço de caneta levemente irregular.
- O cabelo em mechas pontudas não tem equivalente direto nos personagens de Ditto. Mantive porque é identidade da CA01.
- O tronco ainda tem mais elementos (cinto, alça, bolsa e broche) que os heróis de Ditto. São identidade da CA01, mas podem ser simplificados se o proprietário preferir.
- A pose é frontal e estática. Os quadros de Ditto mostram personagens em ação, o que não cabe numa pose-base.
- Não há sombra projetada no sprite. Em Ditto ela é diagonal; aqui ela será desenhada pelo jogo, na integração.

## Fora do escopo desta etapa
Sem spritesheet, sem animações, sem alternativas de design e sem integração na Godot. Próximo passo, **só depois da homologação**: animações (parado, andar, ataque, esquiva, dano) a partir desta pose e integração no MP01 (AP01), e só então o AP02.
