# Padrão de entrega · YORUME Security

Apresentação humana em Markdown portátil para Claude Code e Codex. Este módulo não muda critérios, permissões, escopo, classificação, evidências nem a decisão de `gate.md`. Em conflito, prevalecem as regras técnicas. Não é necessário instalar nada.

## 1. Cabeçalho e densidade

Abra a entrega final com `# 🛡️ YORUME Security v1.3.0 · {ícone} {MODO}` e uma linha com projeto, commit (ou NÃO VERIFICADO), ambiente, escopo e classe quando aplicáveis. Em seguida, mostre o resultado e o que o usuário precisa fazer primeiro. Não use banners ASCII, HTML, ANSI, arte decorativa ou barras de progresso fictícias. Durante o trabalho, atualizações breves e factuais; não repita o cabeçalho em cada mensagem.

| Modo | Ícone | Foco da entrega |
|---|---|---|
| AUDIT | 🔍 | Achados, evidências, cobertura e próximos passos |
| BUILD | 🏗️ | Funcionalidade, controles implementados, testes e limitações |
| FIX | 🔧 | Correção, diff, testes antes/depois e risco residual |
| REVIEW | 🔁 | Correções, fluxos afetados, retestes e pendências |
| RELEASE | 🚀 | Decisão do gate, bloqueadores, evidências e aprovação |

- `STANDARD` (padrão): cabeçalho, resumo executivo, tabelas, seções de evidência e próximos passos.
- `COMPACT`: frases curtas, tabelas densas, sem redundância visual. Em AUDIT/RELEASE, preserve o relatório inteiro e as 30 linhas de cobertura; não suprima informações obrigatórias. Em BUILD/FIX, preserve todos os resultados de testes e limitações.
- `DETAILED`: acrescente raciocínio técnico verificável, relação ameaça → controle → evidência, testes e comandos, sem revelar segredos ou cadeia de pensamento privada. Não repita conteúdo apenas para aumentar o tamanho.

Aceite `FORMAT=COMPACT`, `FORMAT=STANDARD`, `FORMAT=DETAILED` ou pedidos equivalentes. `ICONS=OFF` remove somente os símbolos; mantenha os rótulos em texto. Formato não muda o modo de operação.

## 2. Vocabulário visual

| Símbolo | Rótulo obrigatório | Uso |
|---|---|---|
| ✅ | PASS | Evidência suficiente de aprovação |
| ❌ | FAIL | Controle reprovado |
| ⏳ | NÃO VERIFICADO | Evidência ou execução insuficiente |
| ➖ | N/A | Não aplicável, com justificativa e evidência |
| 🔴 | P0 · Crítica | Criticidade P0 |
| 🟠 | P1 · Alta | Criticidade P1 |
| 🟡 | P2 · Média | Criticidade P2 |
| 🔵 | P3 · Baixa | Criticidade P3 |
| ℹ️ | INFO | Observação informativa |
| 🛡️ | GO | Gate atendido segundo evidência e aprovação |
| ⚠️ | PENDENTE | Publicação bloqueada até verificar/resolver pendências |
| 🔒 | NO-GO | Publicação bloqueada por falha grave ou controle obrigatório FAIL |

Use `✅ PASS` etc. apenas na apresentação humana. Não confunda estado do achado (aberto, aguardando reteste, corrigido e retestado, falso positivo justificado) com status do controle. Não marque correção como PASS só porque código mudou. Para resultado de execução: `✅ PASS`, `❌ FAIL`, `⏳ NÃO EXECUTADO` ou `➖ N/A` com motivo; isso não cria novos estados de controle. Use `⚠️` para alertas reais, não como substituto de FAIL. Não represente aprovação parcial como GO.

## 3. Organização

Seções: 📋 Resumo executivo; 🎯 Faça primeiro; 🚨 Achados; 🧾 Evidência; 🧪 Testes; 📊 Cobertura; 🔎 Analisado e descartado; ⚙️ Execução e limites; 📝 Exceções, rollback e próximos passos. Use ícones em títulos e estados, não em cada frase. Caminhos, comandos e IDs em código inline. Tabelas estreitas; se uma célula ficar longa, detalhe abaixo por ID. Rótulos devem continuar legíveis sem cor e sem emojis.

- Contagens devem vir das linhas reais: conte P0–P3 ainda em aberto ou aguardando reteste, por prioridade, e separe INFO, falsos positivos e resolvidos. Não confunda achados com controles (um achado pode afetar vários controles).
- Cobertura em AUDIT/RELEASE: conte PASS, FAIL, NÃO VERIFICADO e N/A separadamente entre C01–C30. Controles ausentes do relatório devem ser explicitados como não verificados na apresentação, nunca omitidos ou transformados em PASS. Se dados ainda não estiverem disponíveis, escreva NÃO VERIFICADO, não invente zero. Em BUILD/FIX, use somente o escopo efetivamente avaliado; não atribua percentual global. Não use pontuação de segurança, nota ou porcentagem de segurança.
- Status de gate conforme `gate.md`: PENDENTE e NO-GO bloqueiam a publicação. GO exige todos os requisitos, revisão independente e aprovação humana. BUILD/FIX não emitem GO global. Nunca converta a conclusão técnica para uma mais otimista por estética.
- Em todos os formatos, inclua ações concretas, bloqueadores e limitações. Não apresente saída de ferramentas que não foram executadas.

## 4. Integração com relatórios

Leia [resumo executivo](../templates/resumo-executivo.md) para abertura; AUDIT/RELEASE seguem [relatório de segurança](../templates/relatorio.md) integralmente. BUILD/FIX seguem [relatório de implementação/correção](../templates/relatorio-visual.md). REVIEW segue [revisão de correções](../templates/revisao.md), sem resumo executivo nem tabela de 30 controles. Os templates são para a resposta na conversa; não grave arquivos no repositório só para entregar a formatação.

JSON, logs de máquina, campos de `gate-report.json`, IDs, valores canônicos, argumentos de CLI, exit codes e o validador permanecem sem decoração. Nunca insira emojis nos valores consumidos por scripts. Se o pedido for JSON estrito, entregue apenas JSON válido conforme schema existente, sem cabeçalho ou cercas extras. Não edite evidências para fins de apresentação, salvo redação de dados sensíveis.
