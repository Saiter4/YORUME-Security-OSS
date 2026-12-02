# Changelog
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
