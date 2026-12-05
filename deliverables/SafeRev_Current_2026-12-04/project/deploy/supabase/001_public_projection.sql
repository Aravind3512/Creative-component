-- Operator-reviewed deployment preparation only. Never run by the public app.
-- Supabase-managed roles must already exist; no accounts or credentials are created.
begin;
create table if not exists public.saferev_public (
    id text primary key check (id = 'current'),
    revision text not null check (revision ~ '^[0-9a-f]{64}$'),
    payload jsonb not null,
    updated_at timestamptz not null default now()
);
alter table public.saferev_public enable row level security;
revoke all on public.saferev_public from anon, authenticated;
grant select on public.saferev_public to anon, authenticated;
grant all on public.saferev_public to service_role;
drop policy if exists saferev_public_read on public.saferev_public;
create policy saferev_public_read on public.saferev_public
    for select to anon, authenticated using (id = 'current');

create or replace function public.saferev_publish_projection(
    p_payload jsonb, p_revision text, p_expected_revision text
) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare old_revision text;
begin
    -- Serialize even initial publication when there is no row to lock yet.
    perform pg_catalog.pg_advisory_xact_lock(637418205);
    if p_revision is null or p_revision !~ '^[0-9a-f]{64}$'
       or p_payload is null
       or p_payload->>'version' is distinct from 'operational-public-v1'
       or pg_catalog.jsonb_typeof(p_payload->'records') is distinct from 'array'
       or pg_catalog.jsonb_array_length(p_payload->'records') > 1000 then
        raise exception 'Invalid public projection';
    end if;
    select revision into old_revision from public.saferev_public where id='current';
    if old_revision is distinct from p_expected_revision then
        raise exception 'Stale publication revision' using errcode='40001';
    end if;
    insert into public.saferev_public(id,revision,payload) values ('current',p_revision,p_payload)
        on conflict(id) do update set revision=excluded.revision,
            payload=excluded.payload,updated_at=pg_catalog.now();
    return pg_catalog.jsonb_build_object('revision',p_revision);
end;
$$;
revoke all on function public.saferev_publish_projection(jsonb,text,text)
    from public, anon, authenticated;
grant execute on function public.saferev_publish_projection(jsonb,text,text) to service_role;
commit;
