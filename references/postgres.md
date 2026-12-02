# PostgreSQL e Neon

Rode [`scripts/inspect-db.sql`](../scripts/inspect-db.sql) só em ambiente autorizado. Ele apenas lê o catálogo. Migração mostra a intenção; o catálogo mostra o estado real.

## RLS protege este caminho?
RLS **não** vale para superusuário, papel com `BYPASSRLS` e, sem `FORCE ROW LEVEL SECURITY`, para o dono da tabela. Se a aplicação conecta como `postgres`, `neondb_owner` ou outro dono, as políticas podem não proteger nada ali. Nesse caso o filtro no código é a única barreira.

Use um papel de runtime sem DDL, que não seja dono, e outro para migrações.

## Tenant com pool de conexões
`SET` e `set_config(..., false)` duram a sessão. Com pool, a próxima requisição pode herdar o tenant anterior. Use escopo de transação:

```js
export async function comTenant(pool, tenantId, executar) {
  const cliente = await pool.connect();
  let conexaoRuim;
  try {
    await cliente.query("begin");
    await cliente.query("select set_config('app.tenant_id', $1, true)", [tenantId]);
    const resultado = await executar(cliente);
    await cliente.query("commit");
    return resultado;
  } catch (erro) {
    await cliente.query("rollback").catch((falha) => { conexaoRuim = falha; });
    throw erro;
  } finally {
    cliente.release(conexaoRuim);
  }
}
```

```sql
create policy alunos_do_tenant on app.alunos for all to app_runtime
  using (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid);
```

O `nullif` importa: depois da transação, a configuração pode voltar como texto vazio em vez de nula. Sem tenant definido, a política nega tudo.

## Armadilhas
- **View** usa os privilégios e a RLS do dono. No PG 15+, use `with (security_invoker = true)`.
- **`SECURITY DEFINER`**: fixe `search_path`, qualifique os nomes, confira o chamador dentro da função e faça `revoke execute ... from public`. O padrão do Postgres é `EXECUTE` para todos.
- **RLS ligada sem política** nega tudo. **Política sem RLS ligada** não faz nada.
- Políticas permissivas se somam com **OU**: uma `using (true)` anula as outras do mesmo comando e papel.
- Chave estrangeira e `UNIQUE` não passam pela RLS e podem revelar existência de linhas.

## Não são achados por si só
- `FOR ALL` ou `FOR UPDATE` sem `WITH CHECK`: o Postgres reaplica o `USING` à linha nova. `WITH CHECK` explícito é clareza.
- RLS desligada em schema sem acesso para os papéis da aplicação, se os grants comprovarem.
- `using (true)` para leitura de dado realmente público.

## Testes
Conecte com o **papel de runtime**, não com o dono. Dois tenants, leitura e escrita cruzadas, e consulta sem tenant definido (esperado: zero linhas).

## Inspeção efetiva (v1.2)
O script agora inclui ACL padrão, memberships, privilégios efetivos de tabelas, colunas, funções e sequências, além de `row_security_active` para current_user. Rode no papel de runtime em banco descartável autorizado e compare papéis expostos. `MEMBER` não prova `SET ROLE` no PG16+; revise opções set/inherit por aresta e caminhos possíveis. Catálogo não prova autorização por linha, privilégios efetivos após troca de papel, configuração de pool ou efeitos de função; teste com identidade real e fixtures. Qualificadores de políticas e nomes de objetos podem conter dados sensíveis: revise/redija saída antes de compartilhar. Não execute em produção nem passe senha por argumentos. [Documentação PostgreSQL](https://www.postgresql.org/docs/16/functions-info.html).
