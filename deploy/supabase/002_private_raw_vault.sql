-- Deployment preparation: run only in the reviewed Supabase project.
-- Never overwrite an existing bucket configuration or enable public raw access.
begin;
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types)
values ('saferev-raw-v1','saferev-raw-v1',false,20000000,array['application/octet-stream'])
on conflict(id) do nothing;
do $$
begin
    if not exists (
        select 1 from pg_catalog.pg_class c join pg_catalog.pg_namespace n
          on n.oid=c.relnamespace where n.nspname='storage'
          and c.relname='objects' and c.relrowsecurity
    ) then
        raise exception 'Storage objects must already have RLS enabled';
    end if;
    if not exists (
        select 1 from storage.buckets where id='saferev-raw-v1' and public=false
          and file_size_limit=20000000
          and allowed_mime_types=array['application/octet-stream']::text[]
    ) then
        raise exception 'Existing raw bucket configuration is incompatible';
    end if;
end;
$$;
-- Restrictive policy composes with any wider permissive policies in the project.
-- Existing service-role bypass is unchanged; no credential/role is created here.
drop policy if exists saferev_raw_private on storage.objects;
create policy saferev_raw_private on storage.objects as restrictive
    for all to anon, authenticated
    using (bucket_id <> 'saferev-raw-v1') with check (bucket_id <> 'saferev-raw-v1');
commit;
