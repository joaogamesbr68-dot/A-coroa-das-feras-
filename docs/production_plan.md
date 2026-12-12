# Plano de produção — oito gates
Regra: fechar evidências antes de declarar PASS. Se humano indisponível, marcar NEEDS_HUMAN_REVIEW; somente seguir com trabalho reversível sem assumir aprovação de design. Em bloqueio técnico, registrar alternativa e avançar tarefas independentes. Máx. 3 subagentes; revisão por autor independente.
| Gate | Entrega / teste | Aprovação |
|---|---|---|
| G0 | brief e art bible válidos, CA01–06 abertas, paleta e direção de câmera, preflight registrado | conceito já aprovado; paleta/escala propostas para humano |
| G1 | CLIs prioritárias executáveis, fixtures positivas/negativas, schema e adapter preliminar; versões instaladas verificadas | técnica independente |
| G2 | laboratório 8 direções, espada, esquiva, raiz, colisão e trace a 60 Hz; perfil medido e vídeo/captura real | humano: sensação do controle |
| G3 | grafo de mundo, oito templates, ordem, catálogo de desafios, revisão fria de design por orquestrador em sessão separada | opcional |
| G4 | vila/bosque/templo em greybox; cada sala validada; 200 seeds, replay real do percurso completo e negativos | humano: jogabilidade |
| G5 | CA01/05 em sprites autorais, CP01–03, animações, tiles/props, auditoria >=24/30; capturas engine | humano: pose-base e cenas piloto |
| G6 | SFX e música local, VFX, HUD, acessibilidade, leitura em arena cheia; teste de áudio e frame time | opcional |
| G7 | testes estruturais, unitários, integração, engine, visual e humano; save/reload e export PC com abertura real; README | humano: playtest final |
## Definition of done
VS01 começa na vila, termina após portão P01; nenhuma progressão impossível; vitória persistente; arte e áudio originais, sem dependência externa, controles completos; nenhuma falha bloqueante; evidência de executável aberto. Objetivo 20–30 min medido por humano. Status técnico sem teste não é aprovação. Se não for possível exportar, declarar BLOCKED e entregar projeto + instrução verificável, não fingir build.
