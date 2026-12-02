-- YORUME Security v1.2: inspeção de PostgreSQL. Só lê o catálogo, sem dados das tabelas.
-- Rode em ambiente autorizado: psql -X -v ON_ERROR_STOP=1 -f inspect-db.sql (conexão via serviço/variáveis seguras; não passe segredo em argv)
-- Em editores web, rode um bloco por vez: muitos mostram só o último resultado.
begin transaction read only;

-- 1. Papel desta conexão. Rode também com o papel que a aplicação usa.
select current_user, r.rolsuper, r.rolbypassrls, r.rolcreaterole, r.rolcreatedb
from pg_roles r where r.rolname = current_user;

-- 2. Papéis que ignoram RLS e seus membros diretos (não prova de SET ROLE).
select r.rolname, r.rolsuper, r.rolbypassrls, r.rolcanlogin,
       array(select m.member::regrole::text from pg_auth_members m where m.roleid = r.oid) as membros
from pg_roles r where r.rolsuper or r.rolbypassrls order by 1;

-- 3. Tabelas: RLS, dono e papéis com acesso.
select n.nspname as esquema, c.relname as tabela, c.relowner::regrole as dono,
       c.relrowsecurity as rls, c.relforcerowsecurity as rls_vale_para_o_dono,
       (select count(*) from pg_policy p where p.polrelid = c.oid) as politicas,
       (select string_agg(distinct case when a.grantee = 0 then 'PUBLIC' else a.grantee::regrole::text end
                          || ':' || a.privilege_type, ', ')
        from aclexplode(coalesce(c.relacl, acldefault('r', c.relowner))) a where a.grantee <> c.relowner) as acessos
from pg_class c join pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('r', 'p') and n.nspname <> 'information_schema' and n.nspname !~ '^pg_'
order by c.relrowsecurity, 1, 2;

-- 4. Políticas, com alertas para revisão. Alerta não é achado confirmado.
select schemaname, tablename, policyname, permissive, roles, cmd, qual, with_check,
       concat_ws('; ',
         case when coalesce(qual, '') || coalesce(with_check, '') ~ 'user_meta_?data' then 'usa metadado editavel pelo usuario' end,
         case when qual = 'true' then 'USING true' end,
         case when with_check = 'true' then 'WITH CHECK true' end) as alerta
from pg_policies order by 1, 2, 3;

-- 5. Views que usam os privilégios do dono. Views materializadas nunca aplicam RLS.
select n.nspname as esquema, c.relname as view, c.relkind as tipo, c.relowner::regrole as dono, c.reloptions
from pg_class c join pg_namespace n on n.oid = c.relnamespace
where n.nspname <> 'information_schema' and n.nspname !~ '^pg_'
  and (c.relkind = 'm' or (c.relkind = 'v' and not exists (
    select 1 from pg_options_to_table(c.reloptions) o
    where o.option_name = 'security_invoker' and lower(o.option_value) in ('true', 'on', 'yes', '1'))))
order by 1, 2;

-- 6. Funções SECURITY DEFINER: search_path e quem pode executar.
select p.oid::regprocedure as funcao, p.proowner::regrole as dono,
       coalesce((select s from unnest(p.proconfig) s where s like 'search_path=%'), 'SEM search_path FIXO') as search_path,
       exists (select 1 from aclexplode(coalesce(p.proacl, acldefault('f', p.proowner))) a
               where a.grantee = 0 and a.privilege_type = 'EXECUTE') as executavel_por_todos,
       (select string_agg(a.grantee::regrole::text, ', ')
        from aclexplode(coalesce(p.proacl, acldefault('f', p.proowner))) a where a.grantee not in (0, p.proowner)) as outros_papeis
from pg_proc p join pg_namespace n on n.oid = p.pronamespace
where p.prosecdef and n.nspname <> 'information_schema' and n.nspname !~ '^pg_'
order by 1;

-- 7. Schemas que todos os papéis podem usar ou alterar.
select n.nspname as esquema, string_agg(a.privilege_type, ', ') as privilegios_de_public
from pg_namespace n cross join lateral aclexplode(coalesce(n.nspacl, acldefault('n', n.nspowner))) a
where a.grantee = 0 and n.nspname <> 'information_schema' and n.nspname !~ '^pg_'
group by 1 order by 1;

-- 8. Privilégios que objetos futuros receberão automaticamente.
select d.defaclrole::regrole as criado_por, n.nspname as esquema, d.defaclobjtype as tipo, d.defaclacl as acessos
from pg_default_acl d left join pg_namespace n on n.oid = d.defaclnamespace order by 1, 2;

-- 9. Associação direta/indireta, privilégios herdados imediatamente.
-- MEMBER não é prova de SET ROLE em PG16+; opções por aresta/versionamento importam.
select r.rolname, pg_has_role(current_user, r.oid, 'MEMBER') as membro,
       pg_has_role(current_user, r.oid, 'USAGE') as herda_agora,
       r.rolsuper, r.rolbypassrls, r.rolcreaterole
from pg_roles r where pg_has_role(current_user, r.oid, 'MEMBER') order by 1;
-- Mostrar opções de membership disponíveis na versão (PG16+ inclui set/inherit).
select m.roleid::regrole as papel, m.member::regrole as membro,
       m.admin_option, to_jsonb(m)->>'inherit_option' as inherit_option,
       to_jsonb(m)->>'set_option' as set_option
from pg_auth_members m order by 1, 2;

-- 10. Acesso efetivo do current_user: grants diretos, PUBLIC, herança e owner.
-- RLS ainda restringe linhas; privilégios de coluna podem existir sem grant da tabela.
select n.nspname as esquema, c.relname as objeto, c.relkind,
       has_schema_privilege(current_user,n.oid,'USAGE') as uso_schema,
       has_schema_privilege(current_user,n.oid,'CREATE') as criar_no_schema,
       has_table_privilege(current_user,c.oid,'SELECT') as ler_tabela,
       has_table_privilege(current_user,c.oid,'INSERT') as inserir_tabela,
       has_table_privilege(current_user,c.oid,'UPDATE') as editar_tabela,
       has_table_privilege(current_user,c.oid,'DELETE') as excluir,
       has_table_privilege(current_user,c.oid,'TRUNCATE') as truncar,
       has_table_privilege(current_user,c.oid,'REFERENCES') as referencia,
       has_table_privilege(current_user,c.oid,'TRIGGER') as gatilho,
       has_any_column_privilege(current_user,c.oid,'SELECT') as alguma_coluna_leitura,
       has_any_column_privilege(current_user,c.oid,'INSERT') as alguma_coluna_insercao,
       has_any_column_privilege(current_user,c.oid,'UPDATE') as alguma_coluna_edicao,
       case when c.relkind in ('r','p') then row_security_active(c.oid) end as rls_ativa_nesta_conexao
from pg_class c join pg_namespace n on n.oid=c.relnamespace
where c.relkind in ('r','p','v','m','f') and n.nspname <> 'information_schema' and n.nspname !~ '^pg_'
order by 1,2;

-- 11. Colunas com privilégio efetivo; não consulta valores das tabelas.
select n.nspname as esquema,c.relname as objeto,a.attname as coluna,
       has_column_privilege(current_user,c.oid,a.attnum,'SELECT') as ler,
       has_column_privilege(current_user,c.oid,a.attnum,'INSERT') as inserir,
       has_column_privilege(current_user,c.oid,a.attnum,'UPDATE') as editar,
       has_column_privilege(current_user,c.oid,a.attnum,'REFERENCES') as referencia
from pg_attribute a join pg_class c on c.oid=a.attrelid join pg_namespace n on n.oid=c.relnamespace
where a.attnum>0 and not a.attisdropped and c.relkind in ('r','p','v','m','f')
  and n.nspname <> 'information_schema' and n.nspname !~ '^pg_' order by 1,2,3;

-- 12. Funções e sequências acessíveis ao papel real, inclusive grants implícitos.
select n.nspname as esquema,p.oid::regprocedure as rotina,p.prosecdef,
       has_schema_privilege(current_user,n.oid,'USAGE') as uso_schema,
       has_function_privilege(current_user,p.oid,'EXECUTE') as executar
from pg_proc p join pg_namespace n on n.oid=p.pronamespace
where n.nspname <> 'information_schema' and n.nspname !~ '^pg_' order by 1,2;
select n.nspname as esquema,c.relname as sequencia,
       has_sequence_privilege(current_user,c.oid,'USAGE') as uso,
       has_sequence_privilege(current_user,c.oid,'SELECT') as ler,
       has_sequence_privilege(current_user,c.oid,'UPDATE') as editar
from pg_class c join pg_namespace n on n.oid=c.relnamespace
where c.relkind='S' and n.nspname <> 'information_schema' and n.nspname !~ '^pg_' order by 1,2;
rollback;
