# Supabase

Leia também [postgres.md](postgres.md). Conferido na documentação oficial em 02/12/2026.

| Ponto | Regra |
|---|---|
| Servidor | Não autorize com `getSession()`: ele lê o cookie sem revalidar. Use `getClaims()`, que verifica a assinatura. Use `getUser()` quando precisar do estado atual do usuário |
| Claims em políticas | `user_metadata` (`raw_user_meta_data`) é editável pelo próprio usuário. Autorize por `app_metadata` ou por tabela de membership |
| Claims desatualizadas | `app_metadata` no JWT só muda quando o token é renovado. Remoção imediata de acesso exige consultar a membership |
| Chaves | `sb_publishable_...` e a antiga `anon` podem ir ao navegador. `sb_secret_...` e a antiga `service_role` nunca: ignoram RLS |
| Chaves antigas | O Supabase anunciou o fim de `anon` e `service_role` para o início de 2027. Planeje a troca |
| Data API | Tabela em schema exposto sem RLS fica acessível a qualquer papel com grant |
| RPC | Função em schema exposto pode ser chamada pelo cliente. Confira `EXECUTE` e a autorização interna |
| Views | `security_invoker = true`, ou fora do schema exposto |
| Storage | Bucket público serve qualquer arquivo pela URL. Bucket privado precisa de política por pasta ou dono em `storage.objects` |
| Realtime | Canal privado também precisa de política |

Prefixo `NEXT_PUBLIC_` em uma chave secreta é P0 mesmo sem uso no código: o nome convida à exposição e basta uma referência em componente para publicá-la.

## Testes
Com o cliente publicável: anônimo, usuário do tenant 1 e do tenant 2. Troque o próprio `user_metadata` para o outro tenant e repita. Chame cada RPC e cada view diretamente.
