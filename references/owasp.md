# Mapeamento de padrões (ASVS 5.0.0)
O gate é uma política interna; não afirma conformidade ASVS. Use a [release oficial v5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0) e registre IDs no formato `v5.0.0-12.1.1`, nível e aplicabilidade. A matriz abaixo é parcial: IDs específicos foram limitados aos itens cuja descrição foi localizada; demais controles ficam no capítulo até verificar o requisito na versão fixada. Não derive ID por memória.
| Controle | Referência específica | Escopo parcial |
|---|---|---|
| C21 | v5.0.0-12.1.1 | Versões recomendadas de TLS |
| C28 | v5.0.0-13.2.5 | Allowlist de destinos backend |
| C29 | v5.0.0-15.4.3 | Ordem consistente de locks |
| C17/C26 | v5.0.0-16.1.1 | Inventário de logging |
| C09/C26 | V16.5 (seção) | Erros seguros |

Demais famílias: V1 encoding/sanitização, V2 validação e lógica, V3 frontend, V4 API, V5 arquivos, V6 autenticação, V7 sessões, V8 autorização, V9 tokens, V10 OAuth/OIDC, V11 criptografia, V12 comunicação, V13 configuração, V14 dados, V15 arquitetura, V16 logging, V17 WebRTC quando aplicável. Complete a matriz requisito a requisito a partir do CSV oficial quando a tarefa exigir ASVS integral. Registre versão, nível (L1/L2/L3), prova, N/A justificado e lacunas; não confunda PASS interno com conformidade.
Outros: [OWASP API Security 2023](https://owasp.org/API-Security/), [Cheat Sheet Series](https://cheatsheetseries.owasp.org/), [NIST SSDF](https://csrc.nist.gov/projects/ssdf), [CWE](https://cwe.mitre.org/), [CVSS](https://www.first.org/cvss/), [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog).
