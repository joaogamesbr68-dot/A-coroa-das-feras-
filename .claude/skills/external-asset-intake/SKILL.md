---
name: external-asset-intake
description: "Consultar concept art e BRV01 sem usar assets de Ditto em A Coroa das Feras (ACF)."
---
# external-asset-intake — A Coroa das Feras
## Quando usar
Consultar concept art e BRV01 sem usar assets de Ditto. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Verificar manifesto CA, hashes e dimensões; manter imagens de consulta em references; registrar proveniência/licença de qualquer fonte externa autorizada; rejeitar inclusão em game/assets.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
references/CA/manifest.json; data/references/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não chamar API externa de arte nem copiar screenshots. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Consultar concept art e BRV01 sem usar assets de Ditto" → CA05 consultada para galhada, não recortada como sprite. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
