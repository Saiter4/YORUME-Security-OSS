# Classificação, prioridade e gate

Regras internas da YORUME. Não são certificação. Os códigos V apontam para capítulos ou requisitos do OWASP ASVS 5.0.0 e servem para localizar o tema, não para declarar conformidade.

## Classe do projeto

Escolha a classe mais exigente aplicável: **E** site estático, sem login · **A** aplicação com login ou backend dinâmico/API (mesmo pública) · **M** multi-tenant (empresas, escolas ou equipes separadas).
Some **+S** se houver dados de menores, saúde, finanças, documentos pessoais ou ações de alto impacto.

## Controles

O = obrigatório · R = recomendado · – = não se aplica. Use a maior exigência entre classe e +S: O > R > –. +S nunca reduz exigência; M+S mantém C07 obrigatório. Uma superfície comprovadamente inexistente permite N/A com evidência e justificativa. Não ter acesso ou teste não é N/A. Controles R com achados P0/P1 também bloqueiam.

| ID | Controle | E | A | M | +S | Evidência aceita | ASVS |
|---|---|---|---|---|---|---|---|
| C01 | Nenhum segredo no Git, no histórico ou em variável pública | O | O | O | O | Scanner redigido no histórico e árvore de trabalho; nomes são evidência auxiliar | V13 |
| C02 | Nenhum segredo no bundle publicado | O | O | O | O | Scanner redigido no artefato final, inclusive assets públicos e source maps | V13 |
| C03 | Dependências existentes, travadas e sem falha alta explorável | O | O | O | O | Lockfile e consulta a advisories com data | V15 |
| C04 | Identidade validada no servidor em cada superfície privada | – | O | O | O | Código de cada rota e action, e teste anônimo | V6, V7 |
| C05 | Permissão por função e por objeto | – | O | O | O | Teste usuário A × B para ler, alterar, excluir e exportar | V8 |
| C06 | Só os campos autorizados entram e saem | – | O | O | O | Colunas explícitas, DTO e schema de entrada | V8 |
| C07 | Isolamento entre tenants | – | – | O | – | Teste com dois tenants usando o papel real do runtime | V8 |
| C08 | Banco com menor privilégio | O | O | O | O | Inspeção do catálogo e privilégios efetivos do runtime, teste de RLS quando aplicável | V13 |
| C09 | Entrada validada, consultas parametrizadas, saída codificada | O | O | O | O | Código e teste com entrada malformada | V1, V2 |
| C10 | CSRF e CORS adequados ao tipo de sessão | – | O | O | O | Código e requisição de outra origem | V3, V4 |
| C11 | Limite de abuso em login, recuperação, custo e exportação | O | O | O | O | Teste do limite e da queda do limitador | V2, V6 |
| C12 | Webhook autenticado e idempotente | O | O | O | O | Teste com assinatura inválida e com evento repetido | V4 |
| C13 | Upload restrito e arquivo privado | O | O | O | O | Teste com arquivo inválido e acesso cruzado | V5 |
| C14 | MFA na administração | – | R | O | O | Configuração do provedor e teste sem MFA | V6 |
| C15 | Produção, preview e dados de teste separados | R | O | O | O | Configuração dos ambientes | V13 |
| C16 | Testes negativos e build passam no commit avaliado | O | O | O | O | Saída real dos comandos | V15 |
| C17 | Registro de ações sensíveis, sem segredo nem dado pessoal desnecessário | – | R | O | O | Código e amostra sintética de log | V16 |
| C18 | Backup restaurado em teste e rollback definido | – | R | O | O | Data da última restauração e passos | V13 |
| C19 | Finalidade, retenção e resposta a incidente definidas | – | R | R | O | Documento com responsável | V14 |
| C20 | Ferramentas de IA limitadas por autorização fora do modelo | O | O | O | O | Código das ferramentas e teste de injeção benigna | – |
| C21 | HTTPS/TLS e configuração segura de transporte | O | O | O | O | Configuração e headers/certificado em ambiente autorizado | V12 |
| C22 | Headers/CSP, cache privado e hardening | O | O | O | O | Headers reais, teste cache A/B, ausência de debug | V3, V13, V14 |
| C23 | Criptografia, hashing e ciclo de chaves | O | O | O | O | Inventário de algoritmos, KMS e teste de rotação aplicável | V11 |
| C24 | Threat model e superfícies de confiança | O | O | O | O | Mapa, matriz ator/recurso e ameaças rastreadas, montados pelo agente no relatório | V15 |
| C25 | Análise de código e dependências; scans aplicáveis | O | O | O | O | SAST ou revisão equivalente, SCA, secret scan, DAST quando necessário; versões e cobertura | V1, V15 |
| C26 | Alertas, erros seguros e resposta operacional | R | O | O | O | Teste de alerta sintético e log redigido | V16 |
| C27 | CI/CD, integridade de artefato e rollback | O | O | O | O | Configuração do pipeline ou processo equivalente e plano de rollback | V15 |
| C28 | SSRF, traversal, redirecionamento e egress | O | O | O | O | Inventário de sinks e testes benignos de destinos/caminhos simulados | V1, V4, V13 |
| C29 | Lógica de negócio, concorrência e idempotência | O | O | O | O | Testes de invariantes, duplicidade e concorrência aplicáveis | V2, V15 |
| C30 | Sessões, tokens e recuperação com ciclo seguro | – | O | O | O | Testes de expiração, revogação, recuperação e assinatura | V6, V7, V9, V10 |

### N/A não permitido

Nestas classes a superfície sempre existe. Os demais controles aceitam N/A com justificativa e uma busca de zero ocorrências no projeto inteiro.

| Classe | Controles |
|---|---|
| E | C01, C02, C16, C21, C22, C24, C25 |
| A | C01, C09, C16, C24, C25, C27 |
| M | C01, C04, C05, C06, C07, C08, C09, C16, C24, C25, C27 |
| +S | C17, C18, C19 |

## Prioridade

Use impacto e exposição reais, alcance, pré-requisitos, dados, exploração conhecida e mitigação demonstrada. Não classifique só pelo nome da técnica.

- **P0 crítica:** segredo privilegiado ativo exposto, RCE efetiva, bypass amplo de autenticação, comprometimento sensível em massa ou isolamento amplo entre tenants. SQLi/SSRF que permite controle privilegiado, exfiltração ampla ou acesso a credenciais administrativas pode ser P0.
- **P1 alta:** acesso sensível indevido por objeto/função, escalada de privilégio, transação financeira indevida, SQLi/command injection com impacto alto, XSS persistente com sequestro de sessão privilegiada, SSRF com acesso relevante a serviços internos, CSRF de ação crítica, CVE explorável com impacto alto. Exposição de segredo menos privilegiado ainda pode ser P1 conforme alcance.
- **P2 média:** impacto limitado, abuso moderado, exploração com condições restritivas; exemplo: XSS de alcance limitado ou rate limit insuficiente sem impacto crítico.
- **P3 baixa:** hardening com risco residual pequeno; INFO: observação sem fraqueza demonstrada.

Cadeias recebem a prioridade do resultado final. CVSS (versão, vetor e fonte) é insumo, não substitui contexto; CISA KEV aumenta urgência de análise, não prova alcance local. Confiança confirmada/provável/potencial é independente da prioridade. Segredo versionado de natureza privilegiada é tratado como potencialmente ativo até evidência de revogação; não tente usá-lo.

## Decisão

Avalie em ordem; não pule cobertura por haver bloqueadores.

| Situação | Decisão |
|---|---|
| P0/P1 aberto ou aguardando reteste, confirmado ou provável; ou obrigatório em FAIL | **NO-GO** |
| P0/P1 potencial não refutado; obrigatório NÃO VERIFICADO, ausente ou sem evidência; revisão parcial; exceção necessária ausente/inválida; P2/P3 aberto sem responsável/prazo; aprovação de release pendente | **PENDENTE** |
| Cobertura integral, todos obrigatórios PASS/N/A justificado, nenhum bloqueador ou pendência, P2/P3 remanescentes com exceção válida e aprovação humana registrada | **GO** |

PENDENTE e NO-GO não publicam. P2/P3 remanescentes (inclusive correções aguardando reteste) exigem exceção aprovada, responsável, mitigação, justificativa, prazo de correção e validade futura; use [template de exceção](../templates/security-exception.md). Exceções não transformam FAIL obrigatório em PASS e não dispensam evidência obrigatória. P0/P1 não admitem exceção. Falha de controle recomendado sem achado documentado exige triagem, não GO automático.

PASS exige todas as evidências aplicáveis, inclusive testes quando previstos. N/A exige prova e justificativa. NÃO VERIFICADO exige tipo (`LOCAL`, `TESTE`, `AUTORIZACAO`, `AMBIENTE` ou `REGISTRO`), motivo e o que falta, conforme [ambiente.md](ambiente.md). Falha causada só por instalação divergente do lockfile não é FAIL do projeto. GO é recomendação vinculada ao commit, ambiente e evidências; não executa deploy. Faça revisão independente do diff antes da aprovação humana; para trabalho solo, use sessão nova. Nova mudança relevante invalida o gate anterior. Não use o validador como certificação.

## Relatório JSON para o validador

Opcional, em RELEASE. Copie [gate-report.json](../templates/gate-report.json) para fora do projeto e rode `python scripts/check-gate.py <relatorio.json> --raiz <projeto>`. Sem `--raiz`, a decisão nunca é GO.

| Evidência | Campos | O validador |
|---|---|---|
| `arquivo` | `caminho` relativo à raiz, `linha`, `trecho` (mínimo 8 caracteres) | Reabre o arquivo versionado e compara. Não segue links simbólicos |
| `busca` | `padrao` (regex), `ocorrencias`, `caminhos` opcional | Repete a busca, sem diferenciar maiúsculas, e compara o total de linhas |
| `comando` | `comando`, `exit_code`, `resultado`. Se o código correto não for zero: `exit_esperado` e `motivo_exit` | Confere só o formato e o código |
| `registro` | `origem`, `data` (AAAA-MM-DD, não futura), `descricao` | Confere só o formato |

- NÃO VERIFICADO leva `pendencia`: `tipo`, `motivo` e `falta`.
- N/A leva `justificativa` e uma `busca` com zero ocorrências, sem `caminhos`. Escolha um padrão que encontraria a superfície se ela existisse. Se o código tiver sinais contrários, explique em `sinais_descartados`.
- Achado P0 a P2 confirmado leva `equivalentes`: `padrao`, `ocorrencias` (ao menos o próprio achado) e `classificacao`. Para algo sem operação repetível, como uma configuração única, use `nao_se_aplica` com o motivo.
- Achado corrigido leva `reteste` do tipo `comando`.
- PASS exige `comando` nos controles cuja evidência inclui teste, scanner ou inspeção. Uma `busca` sozinha não sustenta PASS. `registro` sozinho vale em C14, C15, C18, C19, C21, C22, C24, C26 e C27.
- A mesma evidência em mais de 5 controles é recusada: diga o que o teste provou em cada um.
- Uma busca incompleta não comprova nada: se um arquivo de texto do escopo tiver mais de 1 MB ou não puder ser lido, a decisão fica PENDENTE. Binários e lockfiles grandes não contam. Verifique o arquivo à parte e registre o controle como NÃO VERIFICADO, ou reduza o arquivo.
- `--limite` (padrão 120 s) interrompe buscas que não terminam.
- Relatório da v1.2.x: não há conversão automática, porque as evidências antigas eram texto livre. Preencha um novo a partir do modelo.

**O validador não julga relevância.** Um relatório falso, coerente e com evidências variadas ainda pode chegar a GO. Leia `nao_conferidas` e abra as evidências antes de aprovar.

```json
"C05": {"resultado": "PASS", "evidencia": [
  {"tipo": "arquivo", "caminho": "src/notas.js", "linha": 14, "trecho": "where id = $1 and tenant_id = $2"},
  {"tipo": "comando", "comando": "npm test", "exit_code": 0, "resultado": "usuário B recebe 404 ao ler, alterar e excluir nota de A; A continua com acesso"}]},
"C12": {"resultado": "N/A", "justificativa": "o sistema não recebe webhooks", "evidencia": [
  {"tipo": "busca", "padrao": "webhook|x-signature|hmac", "ocorrencias": 0}]},
"C18": {"resultado": "NÃO VERIFICADO", "pendencia": {
  "tipo": "REGISTRO", "motivo": "sem acesso ao histórico de backup", "falta": "data e resultado da última restauração"}}
```
- Não cite segredos em `trecho` ou `resultado`.
