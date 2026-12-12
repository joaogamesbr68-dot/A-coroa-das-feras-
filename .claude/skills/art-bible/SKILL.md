---
name: art-bible
description: "Fixar arte CA01–06 e referências Ditto em A Coroa das Feras (ACF)."
---
# art-bible — A Coroa das Feras
## Quando usar
Fixar arte CA01–06 e referências Ditto. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Abrir referências, conferir JSON/paleta, definir proporção, contornos, iluminação, contraste e hierarquia; renderizar CP01–03; auditor frio, aprovação humana G5.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
docs/art_bible.md; docs/art_bible.json. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não alterar identidade aprovada nem copiar o original. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Fixar arte CA01–06 e referências Ditto" → simplificar costuras sem trocar capa. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
