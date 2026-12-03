# 🤝 Contribuindo com a YORUME Security

Obrigado por ajudar a tornar o desenvolvimento assistido por IA mais seguro. Contribuições devem preservar a precisão técnica, a compatibilidade entre agentes e o princípio de validação por evidências.

## 📌 Antes de começar

- Consulte o [README](README.md), o [SKILL.md](SKILL.md), o [changelog](CHANGELOG.md) e as referências relevantes.
- Procure issues existentes. Para alterações extensas, proponha o escopo antes de implementar.
- Para falhas de segurança, siga a [política de divulgação privada](SECURITY.md); não abra uma issue pública com detalhes exploráveis.
- Não inclua dados reais, segredos, configurações privadas ou resultados fabricados.

## 🔧 Fluxo de trabalho

1. Faça um fork do repositório e clone sua cópia.
2. Crie uma branch a partir de `main` (`fix/descricao`, `feat/descricao` ou `docs/descricao`).
3. Implemente uma alteração pequena e revisável, com testes e documentação pertinentes.
4. Execute a suíte local e confira o diff.
5. Envie a branch ao seu fork e abra um pull request para `main`.

```bash
git clone https://github.com/SEU-USUARIO/YORUME-Security-OSS.git
cd YORUME-Security-OSS
git switch -c fix/minha-alteracao
python -m unittest discover -s tests -v
git diff
```

Substitua `SEU-USUARIO` pelo login do seu fork. Os testes do gate usam a biblioteca padrão do Python e fixtures sintéticas; não necessitam de credenciais ou banco de dados. Use uma versão mantida do Python, preferencialmente 3.12 ou superior.

## 🧩 Padrões técnicos

| Área | Requisito |
| --- | --- |
| Skill | Preservar frontmatter, carregamento seletivo e compatibilidade Claude/Codex. |
| Referências | Documentar aplicabilidade, detecção, correção, reteste e limitações. Priorizar documentação oficial. |
| Gate | Preservar decisões conservadoras, adicionar casos negativos e manter compatibilidade ou documentar a mudança. |
| Scripts | Usar menor privilégio, evitar efeitos externos inesperados e tratar entradas inválidas. |
| Relatórios | Preservar estados estruturados; emojis apenas na apresentação humana. |
| Segurança | Não afrouxar permissões, desabilitar proteções ou suprimir falhas para aprovar testes. |

Mantenha PT-BR como idioma principal da documentação atual. Utilize commits claros, por exemplo `fix: valida exceções expiradas` ou `docs: esclarece limite do gate`. Não adicione dependências sem justificar necessidade e risco. Atualize o changelog quando a alteração impactar o comportamento ou distribuição.

## 🔢 Política de versionamento

As versões seguem o formato `MAJOR.MINOR.PATCH`, com uma ressalva para o Security Gate.

| Parte | Estado | Compromisso |
| --- | --- | --- |
| Uso da skill: nome, instalação e modos de operação | Estável | Mudança incompatível exige nova versão MAJOR |
| Esquema JSON do gate e interface de `check-gate.py` (argumentos, campos de saída e códigos de saída) | **Em estabilização** | Pode haver mudança incompatível em versão MINOR, nunca em PATCH |

Toda mudança incompatível no gate deve:

1. aparecer no [changelog](CHANGELOG.md) com o rótulo **Incompatível**;
2. alterar o campo `esquema` do relatório, quando o formato do JSON mudar;
3. explicar como gerar um relatório compatível;
4. fazer o validador recusar o formato antigo com uma mensagem clara, sem retornar GO.

Se você automatiza o gate, fixe a versão da skill e leia o changelog antes de atualizar. O fim da estabilização será anunciado no changelog; a partir daí, mudanças incompatíveis no gate também exigirão versão MAJOR.

## 🧪 Testes e evidências

Inclua resultados efetivamente executados, versão da ferramenta, escopo e limitações. Mudanças na lógica do gate exigem testes de regressão em `tests/test_gate.py` ou novos módulos descobertos pelo unittest. Mudanças nas instruções do agente devem incluir cenários apropriados em `tests/agent-evals.md` e declarar se foram executados em Claude/Codex. Mudanças em SQL devem ser verificadas em PostgreSQL descartável, com dados sintéticos; não use produção.

A CI aprovada indica apenas que os testes configurados passaram. Não representa aprovação de um projeto externo pelo Security Gate.

## ✅ Revisão de pull requests

O mantenedor avalia escopo, clareza, testes, regressões, compatibilidade, privacidade e impacto de segurança. Achados P0/P1 ou verificações essenciais não resolvidas devem impedir a aprovação da alteração. Não há garantia de aceitação nem prazo de resposta.

Contribua com respeito e foco técnico. Não publique assédio, spam ou dados de terceiros.

## ⚖️ Licenciamento

As contribuições destinam-se aos termos da [Apache License 2.0](LICENSE), caso adotada pelo mantenedor. Envie apenas material que você tem direito de licenciar; preserve avisos de terceiros e informe dependências ou conteúdo de outras origens. A licença não concede direito de uso de marcas além dos limites previstos em sua seção 6. Não implique endosso da YORUME.
