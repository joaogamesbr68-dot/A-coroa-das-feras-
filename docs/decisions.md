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
