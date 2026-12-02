# APIs e entradas

| Superfície | Verifique |
|---|---|
| SQL e shell | Valores por parâmetro. Nome de coluna ou ordenação por allowlist. Sem shell com texto do usuário |
| HTML | `dangerouslySetInnerHTML` com dado de usuário exige sanitização. Com constante do código, não é achado |
| CSRF | Sessão por cookie: validar `Origin` ou token. GET sem efeito colateral |
| CORS | Origens exatas. Não refletir `Origin` com credenciais. CORS não é autorização |
| URL fornecida pelo usuário | Allowlist. Se não for possível: só HTTPS, bloquear IP privado, loopback, link-local e metadata em IPv4 e IPv6, conectar ao IP já validado, revalidar cada redirect |
| Upload | Limite de tamanho, tipo conferido pelo conteúdo, nome gerado, storage privado, URL curta após checar o dono |
| Erros | Sem stack, SQL ou dado de terceiros |
| Custo | Limite antes de chamar o provedor. Teto por tenant, paginação máxima e timeout |

## Webhook
1. Assinatura sobre o corpo **bruto**, com comparação em tempo constante.
2. Janela de tempo, se o provedor assinar o timestamp.
3. Gravar o ID do evento com `UNIQUE` **na mesma transação** do efeito. Evento repetido responde 2xx sem novo efeito.
4. Validar o schema mesmo com assinatura correta. Valor pago vem do provedor ou do pedido salvo, não de um campo livre.

Assinatura correta sem o passo 3 ainda permite crédito em dobro: provedores reenviam eventos.

## Testes negativos
Assinatura inválida · mesmo evento duas vezes, inclusive em paralelo · valor negativo · corpo enorme · outra origem · URL apontando para rede interna, só com destino simulado.

## Outras superfícies
NoSQL/template injection: schemas estritos, não aceitar operadores/expressões livres; nunca avaliar código fornecido pelo cliente. Path traversal: use identificadores opacos, normalize e garanta confinamento real ao diretório, inclusive symlinks. Open redirect: allowlist de destinos/rotas internas; desserialização: formatos simples, sem instanciar classes arbitrárias. SSRF: egress restrito, resolução DNS e redirects revalidados, política para proxies; não testar metadata real. GraphQL/RPC: autorização em resolvers/métodos, limites de profundidade/complexidade e campos. Teste inputs inertes em ambiente isolado. Prioridade depende do impacto conforme gate.
