# Ambiente e verificações locais

Faça antes de investigar. Um teste que falha numa instalação errada não prova nada sobre o projeto.

## 1. Confira o ambiente
Rode `python <pasta-da-skill>/scripts/preflight.py <raiz-do-projeto>`. Ele só lê arquivos: não executa código do projeto, não usa rede e não abre `.env*`. Sem Python, confira à mão os mesmos pontos:

- commit e arquivos modificados;
- versões instaladas contra o lockfile (em pnpm, só os dois lockfiles);
- variáveis do terminal que o projeto ou suas dependências usam, só pelo nome;
- nomes dos scripts declarados e ferramentas de verificação já instaladas.

Leia o campo `situacao`: código de saída 0 significa "sem divergência detectada", não "conferido". Em **npm** (lockfile 2 e 3), o script compara a versão de cada pacote instalado, com transitivas e workspaces. Em **pnpm**, compara só o lockfile do projeto com o lockfile gravado na instalação: lockfiles iguais não provam que os pacotes em `node_modules` estão íntegros ou nas versões certas. Não confere integridade dos arquivos, Yarn, Bun nem outras linguagens. Dependências de desenvolvimento omitidas na instalação aparecem como ausentes.

**Se o instalado diverge do lockfile:** a falha é do ambiente até prova em contrário. Registre em "Execução e limites", não como achado. Para atribuí-la ao projeto, repita com as versões do lockfile em cópia isolada. Instalar pacotes exige autorização. Sem ela, o teste afetado fica NÃO VERIFICADO.

**Se uma variável do terminal interfere:** repita o teste sem ela, só naquele processo, por exemplo `env -u LOG_FORMAT npm test`.

**Se o sandbox do agente impede o executor:** no Node, `spawn EPERM` significa que ele não pode criar subprocessos. Repita com `node --test --test-isolation=none` e os mesmos arquivos (em versões antigas, `--experimental-test-isolation=none`) e registre a diferença. Não é falha do projeto.

## 2. Esgote o que é local antes do relatório
Leia cada script e classifique:

| Situação | Ação |
|---|---|
| Só lê ou usa dados sintéticos, sem rede e sem banco | **Rode agora** |
| Usa rede, banco, credencial ou instala algo | Peça autorização em um pedido único, com a lista do que cada item resolveria |
| Altera dados ou produção | Não rode |

Costumam ser locais: testes unitários, type-check, lint, build sem credenciais, scanner já instalado com saída redigida, busca de segredos por padrão mostrando só os arquivos (`-l`), threat model, matriz ator × recurso e leitura dos workflows.

## 3. Tipo de cada pendência
Todo NÃO VERIFICADO informa tipo, motivo e o que falta:

| Tipo | Significa | Exemplo |
|---|---|---|
| `LOCAL` | Dava para verificar nesta sessão | Rodar a suíte unitária |
| `TESTE` | Exige um teste que o projeto ainda não tem. AUDIT não cria arquivos; resolve-se em FIX ou BUILD | Evento repetido ou concorrente |
| `AUTORIZACAO` | Falta permissão para rede, instalação ou banco de teste. Inclui scanner não instalado | `npm audit`, Gitleaks ausente |
| `AMBIENTE` | Depende de configuração ou sistema externo | Permissões reais do canal no Discord |
| `REGISTRO` | Depende de documento ou pessoa | Data da última restauração de backup |

O threat model (C24) é trabalho do agente: monte o mapa e a matriz ator × recurso no próprio relatório. Não o trate como documento que falta.

`LOCAL` não deve sobrar na entrega: volte e verifique. Só permanece se a tentativa falhou, e o motivo descreve a falha.
