# ACF — Direção artística operacional | BRV01

## Autoridade e limites
The Swords of Ditto é a referência estética dominante, não um catálogo de assets reutilizáveis. Preservar a fantasia aprovada de A Coroa das Feras; nenhum sprite, contorno traçado, mapa, interface, fonte proprietária, música ou código copiado. Produção autônoma, por código, sem depender do ChatGPT ou de serviços pagos.

## Linguagem visual
- Projeção top-down oblíqua: chão visível, fachadas frontais e laterais coerentes; evitar perspectiva isométrica em losango. Ordenação Y pelo pé/contato com o chão.
- Ilustração cartoon de formas orgânicas: curvas Bézier, assimetria moderada, contornos escuros não uniformemente pretos, marcas internas seletivas. Evitar clip-art geométrico e gradientes plásticos.
- Cor: áreas chapadas e 2–3 valores por material; sombras projetadas coerentes, detalhes distribuídos com intenção. Paleta própria por região. Ameaças têm cor + forma + movimento, nunca só cor.
- Escala inicial hipotética: viewport 1920×1080, grade lógica 64 px, personagem ~128 px de altura (ajustar câmera/escala após comparação em jogo, não alegar que são medidas de Ditto). Grade não visível na arte.
- Cenário em camadas: chão e marcas, bordas de terreno, props, troncos/arquitetura, copas/oclusão, partículas. Grandes massas e clareiras primeiro, detalhe secundário depois. Preservar contraste do protagonista.
- Personagens: cabeça grande, corpo compacto, traço de identidade próprio. Poses frontais, traseiras e laterais coerentes; espelhamento somente se assimetria permitir. Cerva com galhada própria e leitura clara das áreas de ataque.
- UI: ícones ilustrados, tipografia legível licenciada, estados de foco e contraste; não reproduzir molduras e layout de Ditto.

## Pipeline autônomo proposto
1. Criar ferramenta vetorial parametrizada SVG + rasterização com biblioteca disponível, fontes editáveis versionadas, seeds fixas para irregularidade. Testar renderer no preflight; alternativa Canvas/Pillow com supersampling. Sem pixel art.
2. Produzir três silhuetas do herói e uma pose-base colorida; comparar em escala real contra chão claro e escuro. Escolher por leitura, não por similaridade a um personagem de Ditto.
3. Construir biblioteca de terreno: no mínimo 3 variantes de árvores, arbustos, rochas, flores, bordas e caminho; árvores com camadas separadas. Gerar preview amplo para detectar repetição e emendas.
4. Montar cena piloto: clareira do Bosque da Raiz Alta com caminho, ruína, vegetação, herói e inimigo; depois praça da vila e sala do templo. Renderizar pela engine antes de liberar produção em escala.
5. Animação híbrida: rig para locomoção quando adequado, poses-chave desenhadas para golpes, reação e chefe. Exportar manifestos de pivôs, frames, direções e durações; testar loops e transições reais. Não fazer inferências de frame timing de screenshots.
6. Efeitos: arco curto de espada, poeira, brilho localizado, reação de impacto, raízes da Insígnia; parametrizar redução de flash e tremor. Testar em cena com inimigos simultâneos.
7. Auditor visual independente avalia screenshots da engine sem ler justificativas do produtor; corrige-se o trabalho antes da aprovação em massa.

## Rubrica G0/G5 (proposta para o kit final)
Avaliar 0=ausente, 1=fraco, 2=adequado, 3=excelente: silhueta, perspectiva, contorno orgânico, cor e hierarquia, riqueza ambiental, unidade entre personagem/cenário, leitura de combate, animação, originalidade, UI. Meta interna ≥24/30, nenhum zero, originalidade e leitura de combate ≥2. Rubrica qualitativa; não substitui avaliação humana. Falta de imagem de referência = marcar NOT_RUN na comparação direta, não impedir trabalho de engenharia. Capturas e relatório são evidência, não aprovações automáticas.
