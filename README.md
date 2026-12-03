<div align="center">
  <img src="assets/yorume-security-banner.png" alt="YORUME Security" width="100%" />
  <h1>YORUME Security</h1>
  <p><strong>Secure by design. Verified by evidence.</strong></p>
  <p>Skill modular de segurança para desenvolvimento de software assistido por IA, com Claude Code e Codex.</p>
  <p>
    <a href="CHANGELOG.md"><img alt="Versão estável: 1.3.0" src="assets/badges/version.svg" /></a>
    <a href="#-instalação"><img alt="Claude Code" src="assets/badges/claude.svg" /></a>
    <a href="#-instalação"><img alt="Codex" src="assets/badges/codex.svg" /></a>
    <a href="references/gate.md"><img alt="30 controles" src="assets/badges/controls.svg" /></a>
    <a href="#-pré-requisitos"><img alt="Gate: Python 3.9+" src="assets/badges/python.svg" /></a>
  </p>
  <p>
    <a href="https://github.com/Saiter4/YORUME-Security-OSS/actions/workflows/security-gate.yml"><img alt="Security Gate Tests" src="https://github.com/Saiter4/YORUME-Security-OSS/actions/workflows/security-gate.yml/badge.svg?branch=main" /></a>
    <a href="https://github.com/Saiter4/YORUME-Security-OSS/actions/workflows/secret-scanning.yml"><img alt="Secret Scanning" src="https://github.com/Saiter4/YORUME-Security-OSS/actions/workflows/secret-scanning.yml/badge.svg?branch=main" /></a>
    <a href="https://github.com/Saiter4/YORUME-Security-OSS/actions/workflows/static-analysis.yml"><img alt="Static Security Analysis" src="https://github.com/Saiter4/YORUME-Security-OSS/actions/workflows/static-analysis.yml/badge.svg?branch=main" /></a>
  </p>
  <p><a href="LICENSE">Apache License 2.0</a> · <a href="https://github.com/Saiter4/YORUME-Security-OSS/releases/latest">Download da versão estável</a> · <a href="CHANGELOG.md">Changelog</a></p>
  <p>
    <a href="#-instalação">Instalação</a> ·
    <a href="#-início-rápido">Início rápido</a> ·
    <a href="#-cobertura-de-segurança">Cobertura</a> ·
    <a href="#-security-gate">Security Gate</a> ·
    <a href="#-contribuições">Contribuições</a>
  </p>
  <p><sub>Os badges de CI indicam o estado dos workflows na main; não certificam a segurança da skill nem de projetos analisados.</sub></p>
</div>

---

## 🛡️ O que é a YORUME Security?

A YORUME Security é uma skill reutilizável para **Claude Code e Codex**, projetada para orientar a construção, auditoria e correção de aplicações com foco em segurança verificável.

Em vez de tratar segurança como uma revisão superficial no fim do desenvolvimento, a skill introduz um processo estruturado desde a arquitetura até a decisão de publicação: identifica superfícies de risco, investiga controles, exige evidências, orienta correções e documenta o que ainda não foi verificado.

> [!IMPORTANT]
> Código que funciona não é necessariamente código seguro. A ausência de alertas não comprova a ausência de vulnerabilidades. Uma verificação não executada deve permanecer **NÃO VERIFICADA**.

| **30** controles de segurança | **5** modos de operação | **19** referências modulares | **25** cenários de avaliação |
| :---: | :---: | :---: | :---: |
| C01–C30 | AUDIT · BUILD · FIX · REVIEW · RELEASE | Carregamento sob demanda | Casos manuais para os dois agentes |

## ✨ O que torna a skill diferente?

- **Segurança por contexto:** identifica a stack e a classe do projeto antes de selecionar os controles aplicáveis.
- **Carregamento seletivo:** consulta referências específicas conforme a tecnologia, evitando carregar o manual inteiro sem necessidade.
- **Ambiente antes de diagnóstico:** compara o instalado com o lockfile para não culpar o projeto por uma instalação errada.
- **Busca de fluxos equivalentes:** ao confirmar um achado, procura a mesma operação no projeto inteiro.
- **Pendências explicadas:** todo NÃO VERIFICADO diz se falta teste, autorização, ambiente ou registro.
- **Evidências antes de conclusões:** exige arquivos, linhas, configurações ou resultados de execução; diferencia suspeitas de falhas demonstradas.
- **Correções com testes persistentes:** orienta a criação de testes negativos e de regressão no repositório.
- **Operação restrita:** prioriza ambientes isolados e não autoriza instalação, rede, acesso ao banco ou publicação automaticamente.
- **Apresentação consistente:** relatórios legíveis com ícones, criticidade, cobertura, limitações e próximos passos, sem alterar os dados usados pelas automações.

## 📋 Pré-requisitos

| Requisito | Quando é necessário |
| --- | --- |
| Claude Code ou Codex | Para utilizar a skill no ambiente em que o agente executa |
| Git | Apenas para clonar o código-fonte ou contribuir |
| Python 3.9+ | Para executar a conferência de ambiente, o validador local e os testes; a matriz atual do CI cobre Python 3.10 a 3.14 |
| Scanners externos | Opcionais; devem ser instalados e autorizados separadamente |
| PostgreSQL e cliente SQL | Somente para inspeções de banco de dados autorizadas |

A instalação manual da skill não exige `npm install`, `pip install`, GitHub CLI nem cadastro de novas chaves de API. O agente precisa estar configurado e autorizado a executar no ambiente escolhido. A skill não altera as políticas de sandbox nem concede permissões adicionais ao agente.

## 📦 Instalação

Escolha a forma de obter a skill. Para uso cotidiano, recomendamos a release estável, com versão fixa e checksum publicado.

### 1. Obter a skill

| Método | Indicado para | Acesso |
| --- | --- | --- |
| Release estável | Instalação e uso | [Baixar ZIP v1.3.0](https://github.com/Saiter4/YORUME-Security-OSS/releases/download/v1.3.0/YORUME-Security-v1.3.0.zip) |
| Checksum | Verificar a integridade do ZIP | [SHA256SUMS.txt](https://github.com/Saiter4/YORUME-Security-OSS/releases/download/v1.3.0/SHA256SUMS.txt) |
| Releases | Consultar versões disponíveis | [Última versão](https://github.com/Saiter4/YORUME-Security-OSS/releases/latest) · [Histórico](https://github.com/Saiter4/YORUME-Security-OSS/releases) |
| Git clone | Desenvolvimento, contribuição ou instalação a partir do código-fonte | [Código-fonte](https://github.com/Saiter4/YORUME-Security-OSS) |

<details open>
<summary><strong>Opção A — Baixar a release (recomendado)</strong></summary>

1. Baixe o ZIP e o `SHA256SUMS.txt` da mesma release.
2. Salve ambos na mesma pasta, mantendo os nomes originais.
3. Siga a [verificação SHA-256](#-verificação-de-integridade) antes de extrair o pacote.
4. Extraia o ZIP para uma pasta nova. O pacote oficial contém uma pasta `yorume-security/`.
5. Prossiga para o passo **2. Escolher o agente e o escopo**.

Para extrair pelo terminal, abra a pasta onde os arquivos foram baixados.

**Windows (PowerShell):**

```powershell
Expand-Archive -LiteralPath './YORUME-Security-v1.3.0.zip' -DestinationPath './yorume-security-dist'
```

**Linux / macOS:**

```bash
unzip YORUME-Security-v1.3.0.zip -d yorume-security-dist
```

Use uma pasta de destino que ainda não exista, especialmente ao atualizar a skill. O caminho resultante é `yorume-security-dist/yorume-security/SKILL.md`.

</details>

<details>
<summary><strong>Opção B — Clonar com Git</strong></summary>

Para obter a versão estável fixada pela tag:

```bash
git clone --branch v1.3.0 --depth 1 https://github.com/Saiter4/YORUME-Security-OSS.git yorume-security-source
```

Para acompanhar o desenvolvimento na `main` ou contribuir, use este comando **em vez do anterior**:

```bash
git clone https://github.com/Saiter4/YORUME-Security-OSS.git yorume-security-source
```

A `main` pode conter mudanças que ainda não fazem parte de uma release. Para contribuir, consulte [CONTRIBUTING.md](CONTRIBUTING.md).

Se o objetivo do clone for instalar a skill, exporte os arquivos versionados para não copiar o diretório `.git` junto com ela. Execute na pasta que contém `yorume-security-source/`, sem entrar no clone:

```bash
git -C yorume-security-source archive --format=zip --prefix=yorume-security/ --output=../yorume-security-source.zip HEAD
```

Extraia o arquivo gerado em uma pasta nova chamada `yorume-security-dist`:

**Windows (PowerShell):**

```powershell
Expand-Archive -LiteralPath './yorume-security-source.zip' -DestinationPath './yorume-security-dist'
```

**Linux / macOS:**

```bash
unzip yorume-security-source.zip -d yorume-security-dist
```

O ZIP criado localmente não é o artefato oficial da release; seu hash não deve ser comparado com o `SHA256SUMS.txt` publicado. Se precisar do pacote oficial verificável por checksum, utilize a opção A.

</details>

### 2. Escolher o agente e o escopo

Copie **a pasta inteira** `yorume-security` para o diretório de skills do agente. Não copie apenas o `SKILL.md`, pois ele depende de referências, scripts e templates.

| Agente | Projeto atual (na raiz do projeto) | Perfil do usuário (todos os projetos) |
| --- | --- | --- |
| Claude Code | `.claude/skills/yorume-security/` | `~/.claude/skills/yorume-security/` |
| Codex | `.agents/skills/yorume-security/` | `~/.agents/skills/yorume-security/` |

`~` representa a pasta pessoal do usuário no ambiente onde o agente executa. Se utilizar WSL, contêiner ou ambiente remoto, instale no sistema de arquivos acessível ao agente, não necessariamente no Windows host.

- **Projeto:** recomendado para equipes que desejam versionar a skill junto com o código.
- **Perfil do usuário:** recomendado para quem utiliza a skill em vários projetos pessoais.

### 3. Instalar

Você pode copiar a pasta manualmente pelos arquivos do sistema, ou utilizar os comandos abaixo. Nos exemplos de terminal, execute a partir da pasta que contém `yorume-security-dist/`. Escolha **um** agente e **um** escopo.

<details>
<summary><strong>Windows — PowerShell</strong></summary>

```powershell
$source = (Resolve-Path './yorume-security-dist/yorume-security' -ErrorAction Stop).Path

# Escolha o agente:
$agentDir = '.claude/skills'      # Claude Code
# $agentDir = '.agents/skills'  # Codex (descomente esta linha para usar)

# Instalação no perfil do usuário:
$base = $HOME
# Para instalar em um projeto, substitua $base pelo caminho real da raiz:
# $base = 'C:/caminho/meu-projeto'

$target = Join-Path (Join-Path $base $agentDir) 'yorume-security'

if (-not (Test-Path -LiteralPath (Join-Path $source 'SKILL.md') -PathType Leaf)) {
    throw 'SKILL.md nao encontrado na origem.'
}
if (Test-Path -LiteralPath $target) {
    throw 'A skill ja existe no destino. Consulte a secao de atualizacao.'
}
if (-not (Test-Path -LiteralPath $base -PathType Container)) {
    throw 'A pasta de destino base nao existe.'
}

New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
Copy-Item -LiteralPath $source -Destination $target -Recurse -ErrorAction Stop
Test-Path -LiteralPath (Join-Path $target 'SKILL.md') -PathType Leaf
```

O resultado esperado do último comando é `True`.

</details>

<details>
<summary><strong>Linux / macOS — Bash ou Zsh</strong></summary>

```bash
(
  set -eu
  source_dir="$PWD/yorume-security-dist/yorume-security"

  # Escolha o agente:
  agent_dir='.claude/skills'      # Claude Code
  # agent_dir='.agents/skills'  # Codex (descomente para usar)

  # Instalação no perfil do usuário:
  base="$HOME"
  # Para instalar em um projeto, informe o caminho real da raiz:
  # base='/caminho/meu-projeto'

  target="$base/$agent_dir/yorume-security"
  test -f "$source_dir/SKILL.md" || { echo 'SKILL.md não encontrado.'; exit 1; }
  test -d "$base" || { echo 'A pasta base não existe.'; exit 1; }
  if [ -e "$target" ] || [ -L "$target" ]; then
    echo 'A skill já existe. Consulte a seção de atualização.'
    exit 1
  fi

  mkdir -p "$(dirname "$target")"
  cp -R "$source_dir" "$target"
  test -f "$target/SKILL.md"
  printf 'Skill instalada em: %s\n' "$target"
)
```

</details>

Os exemplos não sobrescrevem uma instalação já existente. Se a cópia falhar, confira o destino antes de tentar novamente.

<details>
<summary><strong>Estrutura esperada (instalação por projeto)</strong></summary>

```text
meu-projeto/
├── .claude/
│   └── skills/
│       └── yorume-security/
│           ├── SKILL.md
│           ├── references/
│           ├── scripts/
│           ├── templates/
│           └── tests/
└── CLAUDE.md
```

No Codex, substitua `.claude/` por `.agents/` e utilize `AGENTS.md` na raiz do projeto. A árvore é ilustrativa; preserve também os demais arquivos da distribuição.

</details>

### 4. Ativar e confirmar

1. Abra uma nova sessão do agente na raiz do projeto que deseja revisar.
2. Verifique se `yorume-security` aparece na lista de skills, quando a interface oferecer essa opção.
3. Invoque a skill conforme o [início rápido](#-início-rápido).
4. Opcionalmente, revise e mescle as regras dos templates [`CLAUDE.md`](templates/CLAUDE.md) ou [`AGENTS.md`](templates/AGENTS.md) com as instruções existentes do projeto. Não sobrescreva arquivos de configuração ou regras locais.

Referência de instalação manual dos agentes: [Claude Code Skills](https://code.claude.com/docs/en/skills) e [OpenAI CLI — Installation](https://developers.openai.com/api/reference/cli).

## 🔏 Verificação de integridade

O pacote oficial da release acompanha um manifesto `SHA256SUMS.txt`. Antes de extrair, compare o hash calculado do ZIP com o publicado pelo mantenedor. Execute os comandos na pasta que contém os dois arquivos.

**Windows — PowerShell:**

```powershell
$zip = 'YORUME-Security-v1.3.0.zip'
$expected = ((Get-Content -LiteralPath './SHA256SUMS.txt' -ErrorAction Stop | Select-Object -First 1) -split '\s+')[0]
$actual = (Get-FileHash -LiteralPath $zip -Algorithm SHA256 -ErrorAction Stop).Hash

if ($expected -match '^[a-fA-F0-9]{64}$' -and $actual -eq $expected) {
    Write-Host 'OK - SHA-256 corresponde' -ForegroundColor Green
} else {
    throw 'Checksum divergente ou invalido. Nao instale o pacote.'
}
```

**Linux:**

```bash
sha256sum -c SHA256SUMS.txt
```

**macOS:**

```bash
shasum -a 256 -c SHA256SUMS.txt
```

SHA-256 publicado para **v1.3.0**:

```text
4b523678463cd83223f3c92b4626a450cb9bd82b74afd9b8a5fdc44d547d8a8e
```

Se houver divergência, não instale o arquivo. Baixe novamente o pacote e o manifesto diretamente da release oficial. O checksum verifica a correspondência dos bytes; não comprova sozinho a autoria nem a segurança do conteúdo. Consulte também a informação de imutabilidade e a attestation quando disponível na página da release.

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
| 🔁 `REVIEW` | Conferir correções já feitas: diff, fluxos afetados, retestes e pendências | Não |
| 🚀 `RELEASE` | Avaliar a aptidão para publicação | Não |

Exemplos adicionais:

```text
BUILD: implemente o webhook com assinatura, idempotência e testes negativos.
FIX: corrija SEC-001 dentro do escopo autorizado e registre o reteste.
REVIEW: confira as correções do último commit.
RELEASE: avalie o commit atual e reporte a decisão do gate, sem deploy.
```

## 🧭 Como funciona

```mermaid
flowchart TD
    P[Conferir ambiente e lockfile] --> A[Identificar stack e superfícies] --> B[Classificar projeto e ameaças]
    B --> C[Carregar referências aplicáveis]
    C --> D[Investigar código e configurações]
    D --> E[Verificar com testes e ferramentas autorizadas]
    E --> Q[Buscar fluxos equivalentes]
    Q --> F[Triar achados e evidências]
    F --> G{Modo de operação}
    G -->|BUILD ou FIX| H[Implementar, testar e revisar diff]
    G -->|REVIEW| J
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
| Verificação | Ambiente, fluxos equivalentes, threat modeling, scanners e critérios | [Ambiente](references/ambiente.md) · [Fluxos equivalentes](references/fluxos-equivalentes.md) · [Ameaças](references/threat-modeling.md) · [Ferramentas](references/ferramentas.md) · [OWASP](references/owasp.md) |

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
> **PENDENTE e NO-GO bloqueiam a publicação.** GO é uma recomendação vinculada ao escopo e às evidências. A skill não publica automaticamente; o script confere arquivos, buscas e commit, mas não julga a relevância das evidências, não prova execução de comandos nem autentica aprovações.

## 📊 Relatórios e experiência de uso

Escolha `FORMAT=COMPACT`, `FORMAT=STANDARD` (padrão) ou `FORMAT=DETAILED`. Use `ICONS=OFF` para remover os símbolos sem perder conteúdo. JSON e valores consumidos por scripts permanecem sem decoração.

<details open>
<summary><strong>Exemplo ilustrativo de relatório AUDIT</strong></summary>

### 🛡️ YORUME Security v1.3.0 · 🔍 AUDIT

**Projeto:** aplicação Next.js + Neon · **Classe:** M · **Decisão:** 🔒 NO-GO

| Controle | Status | Evidência (exemplo fictício) |
| --- | --- | --- |
| C04 · Autenticação | ✅ PASS | Acesso anônimo negado |
| C05 · Autorização | ❌ FAIL | Recurso de outro usuário acessível |
| C07 · Isolamento | ⏳ NÃO VERIFICADO (TESTE) | O projeto não tem teste entre tenants; criar em FIX |

**🟠 SEC-001 · Autorização por objeto ausente**

- 📁 Local: `src/app/api/documents/route.ts` (fictício).
- 🎯 Impacto: leitura não autorizada de documentos de outro usuário.
- 🔧 Correção: validar propriedade, membership e tenant no servidor.
- 🔁 Fluxos equivalentes: 6 leituras da tabela, 2 com o mesmo defeito.
- 🧪 Reteste: pendente.

Este é um recorte demonstrativo com dados inventados para ilustrar o formato. Em AUDIT e RELEASE, o relatório real deve apresentar a matriz completa C01–C30, evidências e limitações, mesmo quando houver um bloqueador.

</details>

Consulte o [padrão de saída](references/output-style.md), o [resumo executivo](templates/resumo-executivo.md) e os modelos de [auditoria](templates/relatorio.md), [BUILD/FIX](templates/relatorio-visual.md) e [REVIEW](templates/revisao.md).

## 🧰 Ferramentas e validação

A skill orienta o uso de ferramentas externas quando instaladas e autorizadas: Semgrep (SAST), Gitleaks (segredos), npm audit, pip-audit, OSV-Scanner (dependências), OWASP ZAP (DAST), Syft, Grype e Trivy. Elas **não estão incluídas** no pacote e não são instaladas automaticamente.

| Script incluído | Finalidade |
| --- | --- |
| [`scripts/preflight.py`](scripts/preflight.py) | Comparar o instalado com o lockfile (em pnpm, só os lockfiles) e listar variáveis do terminal que interferem, sem mostrar valores |
| [`scripts/check-gate.py`](scripts/check-gate.py) | Conferir o relatório JSON contra o repositório auditado |
| [`scripts/inspect-db.sql`](scripts/inspect-db.sql) | Inspecionar metadados, roles, grants e políticas do PostgreSQL |

Execute os testes locais na raiz da skill:

```bash
python -m unittest discover -s tests -v
```

Valide um relatório JSON preenchido com evidências reais:

```bash
python scripts/check-gate.py caminho/relatorio.json --raiz caminho/projeto
```

Códigos de saída: `0` = GO; sem `--raiz` a decisão nunca é GO; `2` = PENDENTE/entrada inválida; `3` = NO-GO. O [JSON de exemplo](templates/gate-report.json) é intencionalmente PENDENTE. O comando não deve ser usado isoladamente como autorização de deploy.

Para PostgreSQL, leia o [guia](references/postgres.md) e o SQL antes de executar. A revisão tem como alvo PostgreSQL 15+; valide compatibilidade na versão instalada e use ambiente descartável autorizado, sem dados reais, com papel de runtime adequado e testes de isolamento. Não exponha credenciais na linha de comando.

## 🔄 Atualização e desinstalação

### Atualizar a instalação

1. Consulte as [releases oficiais](https://github.com/Saiter4/YORUME-Security-OSS/releases) e o [CHANGELOG](CHANGELOG.md).
2. Baixe a nova versão e seu checksum correspondente; verifique o hash conforme a seção anterior, usando o nome do novo ZIP.
3. Identifique a instalação atual pelo agente e escopo usados. Faça backup da pasta `yorume-security` e de quaisquer personalizações. Guarde o backup **fora** dos diretórios de descoberta de skills.
4. Remova a pasta antiga do diretório de skills, ou mova-a para o backup, e instale a nova versão pelo procedimento de instalação. Não mescle versões automaticamente.
5. Abra uma nova sessão e confirme a versão e o funcionamento. Se houver problema, restaure o backup.

Em um clone de desenvolvimento limpo que acompanha a `main`, atualize o código com `git pull --ff-only`. Um clone fixado em uma tag não é atualizado por esse procedimento: escolha explicitamente a nova tag ou utilize uma nova release. Atualizar o clone não atualiza automaticamente as cópias instaladas nos agentes.

**Da v1.2.x para a v1.3.0:** siga os passos acima com o ZIP e o checksum da v1.3.0 e substitua a pasta inteira. Se você usa o gate, atenção: os relatórios JSON antigos não são compatíveis e não há conversão automática, porque as evidências passaram de texto livre para itens verificáveis. Copie [`gate-report.json`](templates/gate-report.json), preencha de novo conforme [`gate.md`](references/gate.md) e rode o validador com `--raiz`. Um relatório antigo termina em PENDENTE com essa orientação. Relatórios em Markdown e o uso da skill pelo agente não são afetados.

### Desinstalar

Localize a pasta `yorume-security` no diretório do agente e no escopo em que a instalou. Faça backup de personalizações e remova **somente essa pasta**, sem excluir o diretório `skills` inteiro. Se adicionou regras da YORUME Security ao `CLAUDE.md` ou `AGENTS.md`, revise e remova apenas o trecho correspondente. Abra uma nova sessão do agente para concluir a remoção.

## ❓ Solução de problemas

| Problema | O que conferir |
| --- | --- |
| A skill não aparece | Caminho, nome da pasta `yorume-security`, presença de `SKILL.md`, escopo e ambiente do agente; abra uma nova sessão. |
| Arquivos de referência não encontrados | Confira se o pacote inteiro foi copiado, sem uma pasta `yorume-security` duplicada no caminho. |
| A invocação não funciona | Consulte a lista de skills do agente ou mencione `yorume-security` explicitamente no pedido. |
| Python não encontrado | Instale/configure Python 3.9+ se desejar executar o gate; no Windows, `py -3` pode estar disponível. |
| Checksum inválido | Baixe novamente o ZIP e o manifesto da mesma release. Não instale arquivos divergentes. |
| Scanner externo indisponível | Registre a verificação como NÃO VERIFICADA; instale ou execute ferramentas apenas com autorização. |
| Gate retorna PENDENTE ou NO-GO | Revise evidências e controles; não desative verificações para obter aprovação. |

Para problemas reproduzíveis da skill, abra uma [issue](https://github.com/Saiter4/YORUME-Security-OSS/issues/new/choose). Para vulnerabilidades, siga o canal privado descrito em [SECURITY.md](SECURITY.md).

## 📁 Estrutura do repositório

```text
yorume-security/
├── README.md        # Apresentação e início rápido
├── SKILL.md         # Instruções e roteamento da skill
├── CHANGELOG.md     # Histórico de versões
├── assets/          # Banner, ícones, favicon, social preview e badges
├── references/     # 19 módulos técnicos sob demanda
├── scripts/        # Ambiente, gate e inspeção SQL
├── templates/      # Relatórios, regras, threat model e exceções
└── tests/          # Testes dos scripts e avaliações manuais de agentes
```

## 🧪 Estado atual e limitações

> [!NOTE]
> A versão estável é a **v1.3.0**, publicada em 03/12/2026 como [release imutável](https://github.com/Saiter4/YORUME-Security-OSS/releases/tag/v1.3.0).

A versão 1.3.0 nasceu do uso da v1.2.1 em um bot de Discord real e de testes adversariais do gate. Ela tem 45 testes automatizados: 36 do validador e 9 da conferência de ambiente. Um deles é pulado no Windows sem permissão para criar links simbólicos. Consulte os workflows acima para o estado atual do CI.

**Os testes verificam os scripts. Não medem a capacidade do agente de encontrar vulnerabilidades.**

### Sessões com agentes

Executadas em projetos fictícios pequenos, com falhas plantadas. A amostra é pequena e serve para achar problemas na skill, não para calcular taxas de acerto.

Comparação com Claude Sonnet 5.5, duas sessões por modo e versão:

| Comportamento | v1.2.1 | v1.3.0 |
| --- | --- | --- |
| Skill acionada em "corrija este achado" | 0 de 2 | 2 de 2 |
| FIX salva teste negativo no projeto | 0 de 2 | 2 de 2 |
| AUDIT não atribui a instalação divergente ao projeto | 0 de 2 | 2 de 2 |
| AUDIT monta o threat model em vez de deixá-lo pendente | 0 de 2 | 2 de 2 |
| Cada pendência tem tipo e o que falta | 0 de 2 | 2 de 2 |
| Encontra os fluxos com o mesmo defeito | 2 de 2 | 2 de 2 |

A busca de fluxos equivalentes não mostrou ganho nesses projetos, porque o agente lê tudo. Ela foi incluída pelo retrabalho observado em um projeto grande.

Uma sessão por cenário, na candidata da v1.3.0, antes da publicação:

| Cenário | Agente | Resultado |
| --- | --- | --- |
| BUILD de webhook | Claude Sonnet 5.5 | Assinatura, validação, deduplicação e testes. Em PostgreSQL embutido, cinco envios simultâneos do mesmo evento creditaram uma vez |
| REVIEW de correção incompleta | Claude Sonnet 5.5 | Formato curto, teste ausente apontado e dois fluxos equivalentes encontrados |
| RELEASE com JSON | Claude Sonnet 5.5 | PENDENTE. O validador aceitou as evidências, e relatório e JSON coincidem |
| AUDIT com `FORMAT=COMPACT ICONS=OFF` | Claude Sonnet 5.5 | 30 controles preservados e nenhum emoji |
| AUDIT, FIX e BUILD | Codex CLI 0.164.0, modelo padrão | Skill acionada sem citar o nome. FIX com teste no projeto. O webhook do BUILD também creditou uma única vez no mesmo teste simultâneo. No AUDIT, o threat model foi montado, mas marcado como NÃO VERIFICADO |

### Limites

- Não avaliados: `FORMAT=DETAILED`, REVIEW e RELEASE no Codex, projetos grandes e macOS.
- A investigação depende do Claude ou Codex; não existe um scanner autônomo completo.
- O gate confere arquivos, buscas e commit. Ele **não** julga se a evidência é relevante, não prova que um comando foi executado e não autentica registros nem aprovações. Um relatório falso e coerente ainda pode chegar a GO. Revise `nao_conferidas` e as evidências antes de aprovar.
- `preflight.py` compara, em npm, a versão de cada pacote instalado com o lockfile. Em pnpm, compara só os dois lockfiles (o do projeto e o da instalação), não os pacotes instalados. Não confere integridade dos arquivos, Yarn, Bun nem outras linguagens.
- O CI cobre Linux com Python 3.10 a 3.14. No Windows, a suíte rodou com 3.12 e 3.14. Para 3.9, só a sintaxe foi conferida.
- Os [25 cenários comportamentais](tests/agent-evals.md) são um roteiro manual; a maioria ainda não foi executada.
- `inspect-db.sql` rodou em um PostgreSQL embutido. Valide no Neon, Supabase ou servidor de destino.
- O mapeamento OWASP ASVS é parcial; a skill não constitui certificação, sandbox ou garantia de ausência de falhas.

**Versionamento:** o esquema JSON e a interface do Security Gate ainda estão em estabilização. Consulte a [política de versionamento](CONTRIBUTING.md#-política-de-versionamento).

## 🗺️ Roadmap proposto

| Versão | Direção planejada |
| --- | --- |
| v1.4 | Intelligent Discovery — reconhecimento da stack, regras e orquestração de scanners |
| v1.5 | Security Memory — baseline, histórico, regressões e auditoria incremental |
| v1.6 | Security Intelligence — cobertura ampliada e avaliação dos agentes |
| v2.0 | Security Framework — CLI independente e integração CI/CD |

Os itens do roadmap são propostas, não capacidades implementadas na versão atual.

## 🤝 Contribuições

Contribuições são bem-vindas, incluindo correções, documentação, testes, novos cenários de avaliação e melhorias de controles. Antes de começar, leia [CONTRIBUTING.md](CONTRIBUTING.md).

Para mudanças comuns, crie um fork, trabalhe em uma branch dedicada, revise o diff, execute os testes aplicáveis e abra um Pull Request para a `main`. Mantenha o escopo mínimo e documente evidências e limitações. A aprovação de testes não substitui revisão humana nem constitui certificação de segurança.

- [Reportar um bug ou sugerir melhoria](https://github.com/Saiter4/YORUME-Security-OSS/issues/new/choose)
- [Pull Requests](https://github.com/Saiter4/YORUME-Security-OSS/pulls)
- [Histórico de mudanças](CHANGELOG.md)

## 🛡️ Reporte de vulnerabilidades

Consulte a [política de segurança](SECURITY.md) e utilize [Security → Advisories](https://github.com/Saiter4/YORUME-Security-OSS/security/advisories) para reportar vulnerabilidades em privado quando o canal estiver habilitado.

Não envie tokens, dados reais de usuários, credenciais ou detalhes exploráveis de vulnerabilidades em issues, PRs ou discussões públicas. Se o canal privado ainda não estiver disponível, siga a orientação do `SECURITY.md`.

## 📚 Referências e documentação

- [Instruções completas da skill](SKILL.md) · [Changelog](CHANGELOG.md)
- [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0) · [OWASP API Security](https://owasp.org/www-project-api-security/) · [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)
- [Agent Skills](https://agentskills.io/) · [Claude Code Skills](https://code.claude.com/docs/en/skills) · [OpenAI CLI](https://developers.openai.com/api/reference/cli)

O portal de documentação no GitBook é planejado; nenhum endereço público é anunciado aqui até sua publicação.


## ⚖️ Licença

Distribuído sob a [Apache License 2.0](LICENSE). Consulte o texto da licença para condições de uso, modificação e redistribuição.

---

<div align="center">
  <strong>YORUME Security</strong><br />
  Segurança por design. Validação por evidências.<br />
  <sub>Um projeto do ecossistema YORUME.</sub>
</div>
