# Ferramentas e interpretação de resultados
Não instale, atualize base, acesse rede ou rode scripts sem autorização específica. Confirme versão e help local, revise regras/configuração, use dados sintéticos e redija outputs. Nunca execute scanners ativos em produção. Escolha por stack e cobertura; um scanner não substitui autorização manual.
| Tipo | Exemplo de execução local (se disponível e autorizado) | Evidência |
|---|---|---|
| SAST | `semgrep scan --config ./security/semgrep.yml --metrics=off` (regras locais revisadas; rede bloqueada por sandbox) | versão, regras, arquivos excluídos, achados triados |
| SCA | `npm audit --json` (rede autorizada); `pip-audit` ou OSV-Scanner conforme stack | lockfile, data da base, versão afetada, caminho, advisory e mitigação |
| Segredos | `gitleaks git --redact=100` e `gitleaks dir --redact=100` (validar flags/versão) | histórico, árvore de trabalho, build; saída redigida |
| SBOM/container/IaC | Syft, Grype, Trivy; base local ou rede aprovada | inventário, digest, alcance, configuração |
| DAST | OWASP ZAP em ambiente próprio isolado, escopo e orçamento explícitos; baseline também gera tráfego | alvo, perfil, limites e resultados; checar manualmente |
| Testes | executor já existente, lint, typecheck, build, testes negativos e integração | comando, exit code, casos, ambiente, commit |

Verifique scripts e hooks antes de rodar qualquer comando; ferramentas podem ler credenciais ou enviar metadados. npm audit envia metadados ao registro. Não execute npx que baixa pacote, curl|sh ou autofix cego. Se scanner não estiver instalado, base estiver antiga ou scan parcial, registre NÃO VERIFICADO no controle afetado; revisão equivalente só vale se a cobertura exigida for demonstrada. Falso positivo exige razão e evidência; versão afetada confirmada não significa exploração confirmada. Use fonte oficial, OSV, GHSA/NVD e CISA KEV. Consulte [gate.md](gate.md).
