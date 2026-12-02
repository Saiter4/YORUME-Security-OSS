# Segredos, dependências e CI

## Segredo exposto: ordem
1. **Dono revoga ou rotaciona.** Apagar o arquivo não desfaz a exposição.
2. Restringir acesso e examinar o uso desde o primeiro commit que contém o segredo.
3. Atualizar os consumidores e confirmar que o valor antigo falhou.
4. Remover do Git e adicionar ao `.gitignore`. Reescrever histórico só com aprovação: afeta todos os clones.

No relatório: nome da variável, arquivo, commit e tipo. Nunca o valor, nem parte dele.

## Pacote novo ou desconhecido
IA inventa nomes de pacotes plausíveis, e atacantes registram esses nomes. Antes de instalar:

1. O código usa o pacote? Dependência declarada e nunca importada é suspeita.
2. O nome está na documentação oficial da ferramenta, e não só na resposta da IA?
3. Com rede autorizada: `npm view <pacote> name version time.created repository.url scripts`. Desconfie de 404, criação recente, repositório ausente ou `postinstall`.
4. Dá para resolver com o que já existe?

Um nome que dá 404 hoje pode ser registrado por um atacante amanhã. Remova a dependência; não espere que ela apareça.

## Dependências existentes
- Lockfile versionado e `npm ci` no CI.
- `npm audit` envia a lista de pacotes ao registro: peça autorização de rede.
- Confirme a correspondência da versão instalada com o advisory; investigue separadamente se o caminho vulnerável é alcançável. Sem consulta, escreva NÃO VERIFICADO em vez de citar CVE de memória.
- Correção mínima. Não use `npm audit fix --force`.

## CI
Permissões mínimas · actions fixadas por SHA · código de fork sem segredos · cuidado com `pull_request_target` · texto de PR ou issue nunca interpolado em `run:`.

## Evidência e cadeia de fornecimento
Scanner de nomes não comprova ausência de valores. Use secret scan redigido em histórico, working tree e artefato final. Distinguir CVE aplicável à versão (confirmável por advisory) de alcançabilidade/exploração na aplicação (pode ser provável ou não verificada). Não reduzir prioridade sem evidência. Fixar imagens por digest quando apropriado; revisar scripts de instalação, dependências transitivas, provenance/assinaturas disponíveis e SBOM. Ver [ferramentas.md](ferramentas.md).
