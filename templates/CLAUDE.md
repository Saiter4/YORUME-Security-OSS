# Segurança permanente — YORUME
Trecho para mesclar no arquivo raiz existente; não substituir outras regras.
- Use `yorume-security` para AUDIT/FIX/BUILD/REVIEW/RELEASE. Segurança por design, deny by default, menor privilégio, dados e saídas de IA não confiáveis.
- Identidade, autorização por ação/objeto/tenant/campo e entrada verificadas no servidor. Não expor segredos, dados privados ou credenciais em cliente/Git/logs/prompt.
- Antes de mudanças sensíveis, modele ameaças e faça teste negativo persistente com caso permitido; revise diff e regressões. Nunca enfraqueça controle para obter PASS.
- AUDIT/REVIEW/RELEASE somente leitura. Não instale, acesse rede/banco, migre, altere credenciais, faça commit/push/deploy sem autorização separada; nunca testes ativos em produção.
- Evidência real ou NÃO VERIFICADO. P0/P1 aberto, controle obrigatório FAIL/ausente/não verificado, exceção inválida ou aprovação pendente impedem publicação. P2/P3 remanescente exige exceção formal e válida. Aprovação humana é indispensável.
