# Fluxos equivalentes

Um achado confirmado raramente está sozinho. Conferir quem chama a função corrigida não basta, porque o mesmo erro costuma ter sido escrito de novo em outro arquivo.

1. **Descreva a operação, não o arquivo.** "Concede cargo sem checar privilégio", e não "bug em `reaction.js`".
2. **Busque pela ação perigosa** em todo o projeto, inclusive jobs, scripts e painéis:

| Achado | Procure todos os pontos que |
|---|---|
| Cargo, papel ou permissão | concedem, alteram ou sincronizam papel |
| Conteúdo privado copiado | enviam, registram, exportam, notificam ou guardam em cache esse conteúdo |
| Falta de vínculo com dono ou tenant | leem ou alteram a mesma tabela |
| Download ou URL externa | fazem requisição a destino variável |
| Página sem checagem | leem dados na mesma área protegida |
| Efeito repetido | creditam, cobram ou enviam a partir de evento |

3. **Classifique cada ocorrência:** mesmo defeito, protegida (onde está a proteção) ou não aplicável (motivo).
4. **Agrupe** as que têm a mesma causa e a mesma correção em um achado, com todos os locais.

Registre no achado o padrão buscado, o total de ocorrências e a classificação. Se o resultado tiver só o arquivo original, amplie o padrão uma vez: nomes de método variam.

Em FIX, corrija apenas o que foi pedido e liste os equivalentes encontrados para o usuário decidir.
