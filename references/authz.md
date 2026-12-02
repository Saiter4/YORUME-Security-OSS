# Autorização e isolamento

## Verifique
- Cada leitura, escrita, exclusão, exportação e job aplica **função** (o papel pode fazer isto?) e **objeto** (é deste usuário ou tenant?).
- O tenant vem da sessão ou de membership consultada no servidor. Parâmetro `tenant`, `escola` ou `org` só escolhe **entre** as memberships do usuário.
- Papéis prometidos na documentação existem no código.
- O filtro de tenant está na própria mutação, não só na leitura que abriu a tela.
- **Campos de entrada:** `role`, `ownerId`, `tenantId`, `price` e `status` são definidos pelo servidor.
- **Campos de saída:** `select *` e o objeto inteiro do ORM são suspeitos. Siga o retorno até o navegador, mesmo que a tela só mostre o nome.
- Operações críticas resistem a repetição e concorrência: constraint, transação e idempotência.

## Padrão

```js
const ator = await exigirSessao();
exigirPapel(ator, "professor");
const entrada = NotaSchema.parse(dados);

const { rowCount } = await db.query(
  "update alunos set nota = $1 where id = $2 and tenant_id = $3",
  [entrada.nota, entrada.alunoId, ator.tenantId]
);
if (rowCount !== 1) throw new NaoEncontrado();
```

## Testes negativos
Crie os usuários A e B no mesmo tenant e C em outro. Com cada um, tente ler, alterar, excluir e exportar o recurso dos demais. Confira **também o banco**: status 403 com a linha alterada é falha. Inclua um caso permitido, para provar que o teste não passa só porque tudo está quebrado.
