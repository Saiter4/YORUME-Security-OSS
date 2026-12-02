<div align="center">
  <img src="assets/yorume-security-banner.png" alt="YORUME Security — identidade visual roxa e branca" width="100%" />
  <h1>YORUME Security</h1>
  <p><strong>Secure by design. Verified by evidence.</strong></p>
  <p>Skill modular de segurança para desenvolvimento de software assistido por IA.</p>
  <p>
    <img alt="versão: 1.2.1" src="assets/badges/version.svg" />
    <img alt="agente: Claude Code" src="assets/badges/claude.svg" />
    <img alt="agente: Codex" src="assets/badges/codex.svg" />
    <img alt="controles: 30" src="assets/badges/controls.svg" />
    <img alt="gate: Python 3.9+" src="assets/badges/python.svg" />
    <img alt="testes locais: 23/23" src="assets/badges/tests.svg" />
  </p>
  <p><sub>Resultado local do pacote distribuído; não é status de CI contínuo.</sub></p>
  <p>
    <a href="#-instalação">Instalação</a> ·
    <a href="#-início-rápido">Início rápido</a> ·
    <a href="#-cobertura-de-segurança">Cobertura</a> ·
    <a href="#-security-gate">Security Gate</a> ·
    <a href="CHANGELOG.md">Changelog</a>
  </p>
</div>

---

## 🛡️ O que é a YORUME Security?

A YORUME Security é uma skill reutilizável para **Claude Code e Codex**, projetada para orientar a construção, auditoria e correção de aplicações com foco em segurança verificável.

Em vez de tratar segurança como uma revisão superficial no fim do desenvolvimento, a skill introduz um processo estruturado desde a arquitetura até a decisão de publicação: identifica superfícies de risco, investiga controles, exige evidências, orienta correções e documenta o que ainda não foi verificado.

> [!IMPORTANT]
> Código que funciona não é necessariamente código seguro. A ausência de alertas não comprova a ausência de vulnerabilidades. Uma verificação não executada deve permanecer **NÃO VERIFICADA**.

| **30** controles de segurança | **4** modos de operação | **17** referências modulares | **19** cenários de avaliação |
| :---: | :---: | :---: | :---: |
| C01–C30 | AUDIT · BUILD · FIX · RELEASE | Carregamento sob demanda | Casos manuais para os dois agentes |

## ✨ O que torna a skill diferente?

- **Segurança por contexto:** identifica a stack e a classe do projeto antes de selecionar os controles aplicáveis.
- **Carregamento seletivo:** consulta referências específicas conforme a tecnologia, evitando carregar o manual inteiro sem necessidade.
- **Evidências antes de conclusões:** exige arquivos, linhas, configurações ou resultados de execução; diferencia suspeitas de falhas demonstradas.
- **Correções com testes persistentes:** orienta a criação de testes negativos e de regressão no repositório.
- **Operação restrita:** prioriza ambientes isolados e não autoriza instalação, rede, acesso ao banco ou publicação automaticamente.
- **Apresentação consistente:** relatórios legíveis com ícones, criticidade, cobertura, limitações e próximos passos, sem alterar os dados usados pelas automações.

## 📦 Instalação

Baixe ou clone o repositório e copie **a pasta inteira** `yorume-security` para o diretório de skills do agente. Não copie apenas o `SKILL.md`: ele referencia os demais arquivos.

| Agente | No projeto | No perfil do usuário |
| --- | --- | --- |
| Claude Code | `.claude/skills/yorume-security/` | `~/.claude/skills/yorume-security/` |
| Codex | `.agents/skills/yorume-security/` | `~/.agents/skills/yorume-security/` |

<details>
<summary><strong>Ver estrutura de instalação</strong></summary>

```text
meu-projeto/
├── .claude/
│   └── skills/
│       └── yorume-security/
│           ├── SKILL.md
│           ├── references/
│           ├── scripts/
│           └── templates/
└── CLAUDE.md
```

Para Codex, use `.agents/skills/yorume-security/` e `AGENTS.md` na raiz do projeto. Preserve também os demais arquivos do pacote, incluindo testes e documentação.

</details>

Reinicie a sessão e confirme que a skill foi descoberta. Mescle as regras permanentes de [`CLAUDE.md`](templates/CLAUDE.md) ou [`AGENTS.md`](templates/AGENTS.md) ao arquivo existente do projeto, sem sobrescrever suas instruções. Configure permissões e sandbox do agente separadamente.

O uso das instruções da skill não exige uma instalação adicional de ferramentas. O validador local requer Python 3.9+; scanners externos e o acesso ao PostgreSQL são opcionais e exigem ambiente e permissões adequados.

## ⚡ Início rápido

**Claude Code**

```text
/yorume-security AUDIT FORMAT=STANDARD: revise este projeto sem alterar arquivos.
```

**Codex**

```text
$yorume-security AUDIT FORMAT=STANDARD: revise este projeto sem alterar arquivos.
```

A forma de invocação pode variar conforme a versão do agente. Se necessário, selecione a skill na interface ou mencione seu nome no prompt.

| Modo | Finalidade | Alterações locais |
| --- | --- | --- |
| 🔍 `AUDIT` | Investigar riscos, vulnerabilidades e evidências | Não |
| 🏗️ `BUILD` | Implementar funcionalidades sensíveis com controles de segurança | Escopo solicitado |
| 🔧 `FIX` | Corrigir um achado e adicionar testes de regressão | Escopo autorizado |
| 🚀 `RELEASE` | Avaliar a aptidão para publicação | Não |

Exemplos adicionais:

```text
BUILD: implemente o webhook com assinatura, idempotência e testes negativos.
FIX: corrija SEC-001 dentro do escopo autorizado e registre o reteste.
RELEASE: avalie o commit atual e reporte a decisão do gate, sem deploy.
```

## 🧭 Como funciona

```mermaid
flowchart TD
    A[Identificar stack e superfícies] --> B[Classificar projeto e ameaças]
    B --> C[Carregar referências aplicáveis]
    C --> D[Investigar código e configurações]
    D --> E[Verificar com testes e ferramentas autorizadas]
    E --> F[Triar achados e evidências]
    F --> G{Modo de operação}
    G -->|BUILD ou FIX| H[Implementar, testar e revisar diff]
    G -->|AUDIT ou RELEASE| I[Avaliar controles e Security Gate]
    H --> J[Relatório do escopo]
    I --> K[Relatório e decisão]
```

A skill distingue sites estáticos (**E**), aplicações dinâmicas ou APIs (**A**), sistemas multi-tenant (**M**) e o agravante **+S** para dados sensíveis ou operações de alto impacto. A classe determina a exigência dos controles; superfícies comprovadamente inexistentes podem ser registradas como N/A com justificativa e evidência.

## 🔐 Cobertura de segurança

| Domínio | O que a skill orienta a investigar | Referência |
| --- | --- | --- |
| Identidade e sessões | Login, JWT, OAuth, MFA, recuperação e revogação | [Auth](references/auth.md) |
| Autorização | BOLA/IDOR, papéis, mass assignment e isolamento entre tenants | [AuthZ](references/authz.md) |
| APIs | Injeções, XSS, CSRF, SSRF, CORS, uploads, webhooks e abuso | [API](references/api.md) |
| Bancos de dados | Privilégios, RLS, roles, funções e pools de conexão | [PostgreSQL](references/postgres.md) · [Supabase](references/supabase.md) |
| Segredos e dependências | Git, bundle, credenciais, advisories e cadeia de fornecimento | [Segredos e dependências](references/segredos-dependencias.md) |
| Criptografia | Hashing, algoritmos, gestão e rotação de chaves | [Criptografia](references/criptografia.md) |
| Infraestrutura | TLS, headers, CSP, cache e ambientes | [Infraestrutura](references/infraestrutura.md) · [Next.js/Vercel](references/nextjs-vercel.md) |
| IA e MCP | Prompt injection, permissões, ferramentas e limites de ação | [IA e MCP](references/ia-mcp.md) |
| Privacidade e operação | LGPD, incidentes, logs, alertas e recuperação | [LGPD](references/lgpd-incidentes.md) · [Observabilidade](references/observabilidade.md) |
| Verificação | Threat modeling, scanners e critérios de segurança | [Ameaças](references/threat-modeling.md) · [Ferramentas](references/ferramentas.md) · [OWASP](references/owasp.md) |

## 🚦 Security Gate

A matriz de [30 controles](references/gate.md) estabelece requisitos obrigatórios e recomendados por classe de projeto. A prioridade depende do impacto, exposição, alcance e confiança do achado.

| Prioridade | Significado | Tratamento |
| --- | --- | --- |
| 🔴 P0 | Crítica | Conter e corrigir; não admite exceção |
| 🟠 P1 | Alta | Corrigir e retestar; não admite exceção |
| 🟡 P2 | Média | Corrigir ou obter exceção formal válida, quando permitida |
| 🔵 P3 | Baixa | Corrigir ou obter exceção formal válida, quando permitida |

| Decisão | Critério resumido |
| --- | --- |
| 🛡️ **GO** | Controles obrigatórios atendidos, evidências suficientes, riscos residuais tratados, revisão e aprovação humana |
| ⚠️ **PENDENTE** | Evidências, verificações, exceções ou aprovações faltantes; inclusive suspeita P0/P1 não refutada |
| 🔒 **NO-GO** | P0/P1 confirmado ou provável em aberto/aguardando reteste, ou controle obrigatório em FAIL |

> [!CAUTION]
> **PENDENTE e NO-GO bloqueiam a publicação.** GO é uma recomendação vinculada ao escopo e às evidências. A skill não publica automaticamente; o script atual valida declarações e não autentica evidências, justificativas N/A ou aprovações.

## 📊 Relatórios e experiência de uso

Escolha `FORMAT=COMPACT`, `FORMAT=STANDARD` (padrão) ou `FORMAT=DETAILED`. Use `ICONS=OFF` para remover os símbolos sem perder conteúdo. JSON e valores consumidos por scripts permanecem sem decoração.

<details open>
<summary><strong>Exemplo ilustrativo de relatório AUDIT</strong></summary>

### 🛡️ YORUME Security v1.2.1 · 🔍 AUDIT

**Projeto:** aplicação Next.js + Neon · **Classe:** M · **Decisão:** 🔒 NO-GO

| Controle | Status | Evidência (exemplo fictício) |
| --- | --- | --- |
| C04 · Autenticação | ✅ PASS | Acesso anônimo negado |
| C05 · Autorização | ❌ FAIL | Recurso de outro usuário acessível |
| C07 · Isolamento | ⏳ NÃO VERIFICADO | Teste entre tenants ainda não executado |

**🟠 SEC-001 · Autorização por objeto ausente**

- 📁 Local: `src/app/api/documents/route.ts` (fictício).
- 🎯 Impacto: leitura não autorizada de documentos de outro usuário.
- 🔧 Correção: validar propriedade, membership e tenant no servidor.
- 🧪 Reteste: pendente.

Este é um recorte demonstrativo com dados inventados para ilustrar o formato. Em AUDIT e RELEASE, o relatório real deve apresentar a matriz completa C01–C30, evidências e limitações, mesmo quando houver um bloqueador.

</details>

Consulte o [padrão de saída](references/output-style.md), o [resumo executivo](templates/resumo-executivo.md) e os modelos de [auditoria](templates/relatorio.md) e [BUILD/FIX](templates/relatorio-visual.md).

## 🧰 Ferramentas e validação

A skill orienta o uso de ferramentas externas quando instaladas e autorizadas: Semgrep (SAST), Gitleaks (segredos), npm audit, pip-audit, OSV-Scanner (dependências), OWASP ZAP (DAST), Syft, Grype e Trivy. Elas **não estão incluídas** no pacote e não são instaladas automaticamente.

| Script incluído | Finalidade |
| --- | --- |
| [`scripts/check-gate.py`](scripts/check-gate.py) | Verificar a consistência declaratória do relatório JSON |
| [`scripts/inspect-db.sql`](scripts/inspect-db.sql) | Inspecionar metadados, roles, grants e políticas do PostgreSQL |

Execute os testes locais do gate na raiz da skill:

```bash
python -m unittest discover -s tests -v
```

Valide um relatório JSON preenchido com evidências reais:

```bash
python scripts/check-gate.py caminho/relatorio.json
```

Códigos de saída: `0` = GO declaratório; `2` = PENDENTE/entrada inválida; `3` = NO-GO. O [JSON de exemplo](templates/gate-report.json) é intencionalmente PENDENTE. O comando não deve ser usado isoladamente como autorização de deploy.

Para PostgreSQL, leia o [guia](references/postgres.md) e o SQL antes de executar. A revisão tem como alvo PostgreSQL 15+; valide compatibilidade na versão instalada e use ambiente descartável autorizado, sem dados reais, com papel de runtime adequado e testes de isolamento. Não exponha credenciais na linha de comando.

## 📁 Estrutura do repositório

```text
yorume-security/
├── README.md        # Apresentação e início rápido
├── SKILL.md         # Instruções e roteamento da skill
├── CHANGELOG.md     # Histórico de versões
├── assets/          # Banner, ícones, favicon, social preview e badges
├── references/     # 17 módulos técnicos sob demanda
├── scripts/        # Gate declaratório e inspeção SQL
├── templates/      # Relatórios, regras, threat model e exceções
└── tests/          # Testes do gate e avaliações manuais de agentes
```

## 🧪 Estado atual e limitações

A versão 1.2.1 inclui o protocolo modular, os scripts auxiliares e os formatos de saída. Na montagem deste pacote, os 23 testes locais do gate passaram. A suíte local testa a lógica do gate; não mede a capacidade de detecção de vulnerabilidades do modelo.

- A investigação contextual depende do Claude ou Codex; não existe um scanner autônomo completo.
- O gate não autentica evidências e pode aceitar declarações textuais incorretas ou N/A insuficientemente justificados.
- Os [19 cenários comportamentais](tests/agent-evals.md) são manuais e ainda precisam ser avaliados nos agentes; não são testes aprovados.
- O script PostgreSQL ainda precisa de validação de execução no ambiente de destino.
- O mapeamento OWASP ASVS é parcial; a skill não constitui certificação, sandbox ou garantia de ausência de falhas.

## 🗺️ Roadmap proposto

| Versão | Direção planejada |
| --- | --- |
| v1.3 | Evidence & Reliability — evidências estruturadas e gate mais resistente a declarações inválidas |
| v1.4 | Intelligent Discovery — reconhecimento da stack, regras e orquestração de scanners |
| v1.5 | Security Memory — baseline, histórico, regressões e auditoria incremental |
| v1.6 | Security Intelligence — cobertura ampliada e avaliação dos agentes |
| v2.0 | Security Framework — CLI independente e integração CI/CD |

Os itens do roadmap são propostas, não capacidades implementadas na versão atual.

## 🎨 Identidade visual

<details>
<summary><strong>Ver ícone e arquivos da marca</strong></summary>

<br />
<p align="center"><img src="assets/yorume-security-icon.png" alt="Símbolo Sentinel da YORUME Security: estrela roxa entre quatro cantos brancos" width="128" /></p>

| Recurso | Uso |
| --- | --- |
| [Banner](assets/yorume-security-banner.png) | Cabeçalho do README e documentação |
| [Ícone PNG](assets/yorume-security-icon.png) | Avatar, GitBook e interfaces |
| [Ícone 192 × 192](assets/yorume-security-icon-192.png) | Interfaces compactas |
| [Favicon](assets/favicon.ico) | Abas de navegador, com múltiplos tamanhos |
| [Social preview](assets/social-preview.png) | Imagem de compartilhamento para o GitHub (1280 × 640) |
| [Badges locais](assets/badges/) | Indicadores estáticos, sem serviço externo |

Para a imagem social do repositório, envie `assets/social-preview.png` em **Settings → Social preview**. O GitHub não aplica automaticamente essa imagem só porque ela está no repositório.

</details>

## 📚 Referências e documentação

- [Instruções completas da skill](SKILL.md) · [Changelog](CHANGELOG.md)
- [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0) · [OWASP API Security](https://owasp.org/www-project-api-security/) · [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)
- [Agent Skills](https://agentskills.io/) · [Claude Code Skills](https://code.claude.com/docs/en/skills) · [OpenAI CLI](https://developers.openai.com/api/reference/cli)

O portal de documentação no GitBook é planejado; nenhum endereço público é anunciado aqui até sua publicação.

---

<div align="center">
  <strong>YORUME Security</strong><br />
  Segurança por design. Validação por evidências.<br />
  <sub>Um projeto do ecossistema YORUME.</sub>
</div>
