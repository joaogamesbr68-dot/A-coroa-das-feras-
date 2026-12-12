---
name: reference-analysis
description: "Comparar ACF com Ditto e concepts CA em A Coroa das Feras (ACF)."
---
# reference-analysis — A Coroa das Feras
## Quando usar
Comparar ACF com Ditto e concepts CA. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Abra CA01–06 e BRV01; classifique observado, estimado, não observável, precisa teste; derive princípio com uso e proibição; não deduzir timing a partir de imagem.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
data/references/reference_spec.json e reports/visual_audit/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem declarar vídeo visto quando só há link. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Comparar ACF com Ditto e concepts CA" → CA02 horizonte → adaptar para câmera top-down. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
