-- Run only after 001 on the selected new project, using the SQL editor.
-- Read-only catalog checks. Every pass column must be true; this is not a REST audit.
begin read only;
with roles(role_name) as (values ('anon'), ('authenticated'))
select role_name,
       has_table_privilege(role_name, 'public.saferev_public', 'SELECT') as can_read,
       not has_table_privilege(role_name, 'public.saferev_public',
           'INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER')
           and not has_any_column_privilege(role_name, 'public.saferev_public',
               'INSERT, UPDATE, REFERENCES') as no_write_or_reference,
       not has_function_privilege(role_name,
           'public.saferev_publish_projection(jsonb,text,text)', 'EXECUTE') as no_publish,
       not pg_has_role(role_name, 'service_role', 'MEMBER') as no_service_membership
from roles;
select c.relrowsecurity as rls_enabled,
       exists (select 1 from pg_policies p where p.schemaname = 'public'
           and p.tablename = 'saferev_public' and p.policyname = 'saferev_public_read'
           and p.cmd = 'SELECT' and p.roles @> array['anon','authenticated']::name[])
           as expected_read_policy,
       has_function_privilege('service_role',
           'public.saferev_publish_projection(jsonb,text,text)', 'EXECUTE') as operator_can_publish
from pg_class c where c.oid = 'public.saferev_public'::regclass;
select rolname, not rolsuper and not rolbypassrls as no_rls_bypass
from pg_roles where rolname in ('anon','authenticated');
-- Inspect only the revision and status/count, never the full payload.
select revision, payload->>'qualification' as qualification,
       payload->>'study_status' as study_status,
       jsonb_array_length(payload->'records') as records,
       payload->>'total_records' as total_records
from public.saferev_public where id = 'current';
commit;
