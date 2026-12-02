# Next.js e Vercel

Conferido na documentação oficial em 02/12/2026. Confira a versão instalada: no Next.js 16 o arquivo `middleware` passou a se chamar `proxy`.

## Verifique
- **Server Action é um endpoint POST público.** A checagem da página não vale para ela. Cada action valida sessão, papel, objeto e entrada.
- **`proxy`/`middleware` é conveniência, não barreira.** Um `matcher` que exclui um caminho também exclui as actions daquele caminho. Conferir só se o cookie existe não autentica.
- **Layout não protege página.** O Next executa a página mesmo quando o layout de um painel redireciona, e a resposta pode trazer os dados. Cada página privada chama a checagem antes de ler qualquer coisa. Teste pelo **corpo** da resposta anônima, não só pelo redirecionamento.
- **Props de Client Component vão ao navegador inteiras.** Passar `aluno={linha}` com `select *` envia CPF, mesmo que a tela só mostre o nome. Vale também para o retorno de Server Actions. Monte um objeto com os campos necessários.
- Módulos com banco ou segredo importam `server-only`.
- `NEXT_PUBLIC_*` é gravado no bundle durante o build. Trocar a variável exige novo build.
- `params`, `searchParams`, headers e `FormData` são entrada não confiável. `min` e `max` no HTML não validam nada no servidor.
- **Cache:** dado privado em função com cache precisa de identidade e tenant na chave. Teste duas contas em sequência.
- `serverActions.allowedOrigins` e `images.remotePatterns` sem curinga amplo.
- Route Handlers (`route.js`) com cookie não ganham a checagem de origem das Server Actions: trate CSRF.

## Vercel
- Preview com banco próprio e proteção de acesso. `noindex` não protege.
- Variáveis separadas por ambiente. Preview não recebe segredo de produção.
- Cron valida segredo próprio. A URL é pública.

## Evidência do bundle (C02)
Depois de um build autorizado, procure em `.next/static` pelos **nomes** das variáveis secretas e por prefixos de chave como `sb_secret_`, mostrando só os arquivos (`-l`). Nome ausente não prova ausência do valor, porque o build troca a variável pelo conteúdo. Compare valores apenas com scanner que redige a saída.
