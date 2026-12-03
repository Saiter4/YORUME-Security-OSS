# 🛡️ Política de segurança | YORUME Security

*Secure by design. Verified by evidence.*

A YORUME Security é uma skill modular de segurança para desenvolvimento assistido por IA. Valorizamos a divulgação responsável de vulnerabilidades, a privacidade e a validação baseada em evidências.

## Versões suportadas

| Versão | Suporte de segurança |
| --- | --- |
| 1.3.0 (candidata; passa a ser a estável quando publicada) | ✅ Recebe relatos e correções conforme disponibilidade |
| 1.2.1 (última release publicada) | ✅ Até a publicação da 1.3.0 |
| 1.2.0 e anteriores | ❌ Atualize para a versão estável atual |
| Branches de desenvolvimento | ⚠️ Experimentais; sem garantia de suporte |

Esta tabela deve ser atualizada pelo mantenedor a cada release. Não há SLA de atendimento nem promessa de correção em prazo fixo.

## 🔒 Como reportar uma vulnerabilidade

Use a opção **Report a vulnerability** em [Security → Advisories](https://github.com/Saiter4/YORUME-Security-OSS/security/advisories), quando o canal privado estiver habilitado. Se não estiver disponível, aguarde a disponibilização de um canal privado pelo mantenedor; não publique detalhes sensíveis em issues ou PRs.

Não publique credenciais, tokens, dados pessoais, relatórios de clientes, provas de conceito exploráveis ou detalhes de falhas ainda não corrigidas em canais públicos.

Inclua no relato privado, quando aplicável:

- Versão, commit, agente e ambiente afetados.
- Componente, controle ou arquivo afetado e descrição do comportamento.
- Impacto, pré-condições e criticidade sugerida; CWE/CVE, se pertinente.
- Reprodução mínima em ambiente isolado, com dados fictícios e evidências redigidas.
- Correção ou mitigação sugerida, caso conhecida.

## 🎯 Escopo

Relatos sobre a própria skill, scripts, templates, políticas de segurança, validação do gate, integridade da distribuição e comportamento inseguro induzido por suas instruções são bem-vindos. Vulnerabilidades de Claude, Codex, GitHub ou outras ferramentas devem ser comunicadas aos respectivos fornecedores quando não decorrerem da YORUME Security. Falhas em projetos de terceiros devem ser comunicadas aos seus responsáveis.

Não realize testes em infraestrutura de terceiros ou dados reais sem autorização. Não execute ações destrutivas, exfiltração, negação de serviço ou persistência. Utilize fixtures sintéticas e ambientes próprios e descartáveis.

## 📋 Tratamento e divulgação

O fluxo proposto é receber o relato privado, fazer triagem, reproduzir quando possível, classificar P0–P3, planejar mitigação, corrigir e retestar. Quando necessário, coordenar um advisory e comunicar a correção após reduzir o risco de divulgação. A publicação de detalhes e a atribuição de crédito devem ser combinadas com o relator, respeitando sua privacidade. Não oferecemos recompensa financeira nem garantia de prazo.

## ⚠️ Limites da ferramenta

A skill e seu Security Gate não substituem uma auditoria independente, não autenticam todas as evidências e não garantem ausência de vulnerabilidades. Testes da lógica do gate não são certificação da capacidade de detecção de Claude ou Codex. Consulte o [README](README.md) e os [critérios do gate](references/gate.md).
