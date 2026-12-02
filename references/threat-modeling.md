# Modelagem de ameaças
Use o [template](../templates/threat-model.md) antes de construir superfícies sensíveis e em auditoria integral. Registre commit, classe, ambiente e escopo.
1. Desenhe cliente, API, workers, banco, storage, identidade, provedores, CI e IA; setas mostram dados, protocolo, credencial e origem. Marque fronteiras de confiança e quem controla cada entrada.
2. Classifique ativos (público, interno, pessoal, sensível, segredo) e impacto da leitura, escrita, indisponibilidade e custo. Identifique administradores, serviço, anônimo, usuário A/B e tenants distintos.
3. Faça matriz ator × recurso × operação; tudo não permitido explicitamente é negado. Inclua campos, arquivos, exportações, jobs e APIs internas.
4. STRIDE: falsificação (identidade), adulteração (dados), repúdio (auditoria), divulgação (dados), indisponibilidade (limites), elevação de privilégio (papéis). Para cada fronteira, descreva cenário de abuso, pré-requisitos, impacto, controle e teste.
5. Priorize conforme gate; registre ameaças sem cobertura e vincule SEC-ID e C-ID. Revise após alterar fluxo, permissão, dados ou fornecedor.
Não invente arquitetura; marque lacunas. Modelo de ameaças não prova implementação. Teste uma operação permitida e a mesma operação proibida, incluindo efeitos no banco.
