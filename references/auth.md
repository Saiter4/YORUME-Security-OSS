# Autenticação e sessão

## Verifique
- **Identidade vem de sessão validada**, nunca de body, query, header do cliente ou cookie apenas decodificado.
- **JWT:** assinatura, algoritmo permitido, `iss`, `aud` e `exp`. Decodificar não é verificar.
- **OAuth:** biblioteca madura, PKCE, `state` e redirect URI exata.
- **Cookie:** `HttpOnly`, `Secure`, `SameSite` e escopo mínimo. Novo ID após login ou ganho de privilégio.
- **Saída e troca de senha** revogam as sessões. JWT de curta duração continua válido até expirar: para ação crítica, consulte o estado no servidor.
- **Recuperação:** token de uso único, curto, com resposta igual para conta existente e inexistente.
- **Ações críticas** (senha, e-mail, chaves, papéis) pedem reautenticação.

## Quando o limitador cai
Se o armazenamento do rate limit falhar, o código precisa ter uma decisão explícita:

| Ação | Na falha |
|---|---|
| Login, recuperação, código por SMS, chamada paga | Negar com 503 ou usar limite local mais restrito |
| Leitura pública barata | Pode liberar, com alerta |

`catch { return true }` em login é achado. Limite só por e-mail também: permite bloquear a vítima e não contém quem testa uma senha em muitas contas. Combine conta e IP, lendo o IP de um header que a plataforma controla.

## Testes negativos
Sem sessão · cookie inventado · token expirado · assinatura trocada · `aud` de outro app · sessão após logout · reset usado duas vezes · limitador fora do ar.

## Complementos
MFA para administração conforme gate; teste recuperação sem fator, revogação e reautenticação de ações críticas. OIDC: validar nonce quando aplicável. JWT: validar também nbf quando usado, chaves de emissor confiável e rotação; não permitir algoritmo/chave escolhidos por entrada arbitrária. Sessão: duração ociosa e absoluta conforme risco. Para senhas e tokens, veja [criptografia.md](criptografia.md).
