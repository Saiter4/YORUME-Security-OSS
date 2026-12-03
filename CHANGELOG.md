# Changelog
## 1.3.0 — Evidence & Reliability — não publicada
Baseada em uso real da v1.2.1 em um bot de Discord e em testes adversariais do gate.
- **Ambiente primeiro:** `scripts/preflight.py` compara o instalado com o lockfile (em pnpm, compara só os lockfiles, não os pacotes) e lista variáveis do terminal citadas no projeto, só pelo nome. Falha de instalação divergente deixa de ser atribuída ao projeto.
- **Fluxos equivalentes:** achado confirmado exige busca da mesma operação no projeto inteiro.
- **NÃO VERIFICADO com tipo:** LOCAL, TESTE, AUTORIZACAO, AMBIENTE ou REGISTRO, com motivo e o que falta. O que é local deve ser resolvido antes do relatório.
- **Modo REVIEW:** revisão curta de correções, sem a tabela de 30 controles.
- **Gate:** corrige dois casos que davam GO indevido (tudo N/A e tudo PASS com texto genérico). Com `--raiz`, reabre arquivos citados, repete buscas e confere commit e árvore limpa. Sem `--raiz`, nunca há GO.
- **Gate, testes adversariais:** recusa N/A com busca restrita, PASS só com busca, teste que falhou marcado como esperado sem motivo, a mesma evidência em série, registro com data futura e arquivos ocultos do `git status`. Interrompe regex que não termina, não segue links simbólicos e ignora `GIT_DIR` herdado. Uma busca que deixa de ler arquivo de texto acima de 1 MB não comprova ausência.
- **Acionamento:** a descrição passa a cobrir correção de achados, cargos e bots. Na v1.2.1 a skill não era acionada em "corrija este achado".
- **Versionamento:** nova [política](CONTRIBUTING.md#-política-de-versionamento). O esquema JSON e a interface do gate estão em estabilização e podem mudar de forma incompatível em versões MINOR, com documentação.
- **Incompatível:** o JSON usa `"esquema": "1.3"` e evidências estruturadas. Relatórios da v1.2.x precisam ser refeitos.

## 1.2.1 — Output Experience Update
- Padroniza entregas humanas em Markdown, com ícones, cabeçalhos por modo, resumo executivo e tabelas de evidência.
- Adiciona formatos COMPACT, STANDARD (padrão), DETAILED e ICONS=OFF; preserva cobertura integral em AUDIT/RELEASE.
- Adiciona template para BUILD/FIX e cenários manuais de avaliação visual; não altera controles C01–C30, scripts, JSON nem regras de publicação.

## 1.2 — 2026-12-02
- Preserva 4 modos e módulos da v1.1; recupera threat model, criptografia, infraestrutura, ferramentas e observabilidade.
- Gate C01–C30: corrige regra +S, exige exceção formal de P2/P3, aprovação humana, evidências; adiciona TLS, headers, CI, scanners e lógica de negócio.
- Prioridade contextual, referências CWE/CVE/CVSS/ASVS e estados de correção; mapeamento ASVS parcial, sem alegação de conformidade.
- PostgreSQL: ACL default, memberships e privilégios efetivos de tabelas, colunas, rotinas e sequências, RLS do runtime.
- Templates permanentes, relatório, threat model, exceção; validador Python e testes de consistência, roteiro de avaliação de agentes.
- Corrige interpretação de CVE instalada versus alcançabilidade e limita alegações sobre N/A e evidências.
