# 🛡️ YORUME Security v1.3.0 · {🔍 AUDIT | 🚀 RELEASE}

{Inicie com o cabeçalho, resumo e contagens de `resumo-executivo.md`. Unifique campos duplicados sem omitir informação.}

**Decisão: {🛡️ GO | ⚠️ PENDENTE | 🔒 NO-GO}**. {Motivo em uma frase.}
Commit: {hash} · Modo: {AUDIT | RELEASE} · Data: {data} · Classe: {E | A | M}{+S, se houver}
Escopo/ambiente autorizado: {rotas, sistemas e exclusões} · revisão integral/parcial: {estado}
Aprovação humana: {identidade, data, evidência ou pendente}

## 🎯 Faça primeiro
{Até 5 ações em ordem. Segredo exposto: rotacionar vem antes de limpar o histórico.}

## 🚨 Achados

| ID | Prioridade | Confiança | Estado | Achado | Local |
|---|---|---|---|---|---|
| SEC-001 | 🔴 P0 / 🟠 P1 / 🟡 P2 / 🔵 P3 / ℹ️ INFO | confirmada, provável ou potencial | aberto / aguardando reteste / corrigido e retestado / falso positivo justificado | {uma frase} | `arquivo:linha` |

### {ícone de prioridade} SEC-001: {título}
- **Referências:** {CWE / CVE / CVSS versão, vetor e fonte / ASVS versionado quando aplicáveis; N/A ou NÃO VERIFICADO se necessário}
- **🧾 Evidência:** {o que o código ou a configuração mostra, sem valores secretos}
- **🎯 Impacto e pré-requisitos:** {quem consegue fazer o quê}
- **🔧 Correção mínima:** {mudança}
- **🧪 Teste que prova a correção:** {ação, esperado, resultado observado, comando/exit code}
- **🔁 Fluxos equivalentes:** {operação, padrão buscado, total de ocorrências e classificação de cada uma. Obrigatório em achado confirmado P0 a P2}
- **Responsável, prazo, mitigação e risco residual:** {dados; exceção aprovada se P2/P3 remanescente}

{Detalhe assim P0, P1 e P2. Para P3 e INFO, a linha da tabela basta.}

## 📊 Cobertura
{Uma linha para cada C01–C30; N/A justificado para superfície inexistente.}

| Controle | Exigência | Resultado | Evidência ou motivo |
|---|---|---|---|
| C01 | obrigatório | ✅ PASS, ❌ FAIL, ⏳ NÃO VERIFICADO (tipo) ou ➖ N/A | {arquivo, comando ou motivo} |

### O que falta, por tipo
{Agrupe todo NÃO VERIFICADO. Omita grupos vazios. Não deve sobrar LOCAL, salvo tentativa que falhou.}

| Tipo | Controles | Evidência necessária | Quem resolve |
|---|---|---|---|
| TESTE, AUTORIZACAO, AMBIENTE, REGISTRO ou LOCAL | Cxx | {passo exato} | {agente após autorização, responsável ou provedor} |

## 🔎 Analisado e descartado
{Padrões que parecem falha e não são, com o motivo.}

## ⚙️ Execução e limites
Ambiente: {commit, árvore limpa ou modificada, instalado × lockfile, variáveis do terminal que interferem, só nomes}
{Comandos, exit codes, versões, base de advisories/data, resultados, exclusões, scripts lidos e não executados. O que exige acesso ou autorização.}

## 📝 Exceções, rollback e próximos passos
{Exceções aprovadas e válidas, passo exato de cada pendência, responsável, prazo, plano de rollback e revisão independente.}
