-- Reviewed-project preparation only; no model execution or destructive acknowledgment.
begin;
create schema if not exists saferev_ops;
revoke all on schema saferev_ops from public,anon,authenticated;
create table if not exists saferev_ops.intake_v1 (
    id text primary key check (id ~ '^[0-9a-f]{64}$'),
    ordinal bigint generated always as identity unique,
    observation jsonb not null,
    blob jsonb not null,
    binding_sha256 text not null check (binding_sha256 ~ '^[0-9a-f]{64}$'),
    status text not null default 'PENDING' check(status in ('PENDING','LEASED')),
    seen_count bigint not null default 1,
    last_collected_at timestamptz not null,
    lease uuid,
    expires_at timestamptz,
    check ((status='PENDING' and lease is null and expires_at is null)
        or (status='LEASED' and lease is not null and expires_at is not null))
);
alter table saferev_ops.intake_v1 enable row level security;
revoke all on saferev_ops.intake_v1 from public,anon,authenticated;
create index if not exists saferev_intake_pending_v1
    on saferev_ops.intake_v1(status,expires_at,ordinal);

create or replace function public.saferev_enqueue_intake_v1(
    p_observation jsonb, p_blob jsonb, p_binding text
) returns jsonb language plpgsql security definer set search_path='' as $$
declare
    identifier text;
    duplicate boolean;
    retained saferev_ops.intake_v1%rowtype;
    object_name text;
    collected timestamptz;
begin
    if p_observation is null or p_blob is null
       or pg_catalog.octet_length(p_observation::text)+pg_catalog.octet_length(p_blob::text)>490000
       or p_binding is null or p_binding !~ '^[0-9a-f]{64}$'
       or p_observation->>'family' is null
       or p_observation->>'family' not in ('NWS','IPAWS','GTFS','WZDX')
       or p_observation->>'material' is null
       or p_observation->>'material' not in ('AUTHORED','OPERATIONAL_CAPTURE')
       or p_observation->>'native_key' is null
       or (p_observation->>'native_key') !~ '^[0-9a-f]{64}$'
       or p_blob->>'bucket' is distinct from 'saferev-raw-v1'
       or p_blob->>'sha256' is null or (p_blob->>'sha256') !~ '^[0-9a-f]{64}$'
       or p_blob->>'sha256' is distinct from p_observation->>'raw_sha256'
       or pg_catalog.jsonb_typeof(p_blob->'size') is distinct from 'number'
       or (p_blob->>'size')::numeric not between 0 and 20000000
       or (p_blob->>'size')::numeric <> pg_catalog.trunc((p_blob->>'size')::numeric)
       or p_observation->>'source_time' is null
       or p_observation->>'collected_at' is null then
        raise exception 'Invalid intake source binding';
    end if;
    collected := (p_observation->>'collected_at')::timestamptz;
    object_name := 'sha256/' || pg_catalog.substr(p_blob->>'sha256',1,2) || '/' || (p_blob->>'sha256');
    -- Object metadata is necessary, not a substitute for the client's byte readback.
    if not exists(select 1 from storage.buckets where id='saferev-raw-v1' and public=false)
       or not exists(select 1 from storage.objects where bucket_id='saferev-raw-v1'
          and name=object_name and (metadata->>'size')::bigint=(p_blob->>'size')::bigint) then
        raise exception 'Required private raw object is not retained';
    end if;
    -- UTC timestamptz conversion preserves microseconds and ignores arrival order.
    identifier := pg_catalog.encode(pg_catalog.sha256(pg_catalog.convert_to(
        pg_catalog.jsonb_build_array(p_observation->>'native_key',
          ((p_observation->>'source_time')::timestamptz at time zone 'UTC')::text,
          p_blob->>'sha256')::text,'UTF8')),'hex');
    insert into saferev_ops.intake_v1(id,observation,blob,binding_sha256,last_collected_at)
        values(identifier,p_observation,p_blob,p_binding,collected)
        on conflict(id) do nothing;
    duplicate := not found;
    select * into strict retained from saferev_ops.intake_v1 where id=identifier for update;
    if retained.binding_sha256 <> p_binding
       or retained.observation - 'collected_at' <> p_observation - 'collected_at'
       or retained.blob <> p_blob then
        raise exception 'Conflicting source at retained intake identity';
    end if;
    if duplicate then
        update saferev_ops.intake_v1 set seen_count=seen_count+1,
            last_collected_at=greatest(last_collected_at,collected) where id=identifier
            returning * into retained;
    end if;
    return pg_catalog.jsonb_build_object('id',identifier,'binding_sha256',retained.binding_sha256,
        'duplicate',duplicate,'status',retained.status,'seen_count',retained.seen_count,
        'last_collected_at',retained.last_collected_at);
end;
$$;

create or replace function public.saferev_claim_intake_v1(p_limit integer default 20)
returns jsonb language plpgsql security definer set search_path='' as $$
declare result jsonb;
begin
    if p_limit is null or p_limit not between 1 and 20 then
        raise exception 'Intake claim bound must be one to twenty';
    end if;
    with available as (
        select id from saferev_ops.intake_v1
        where status='PENDING' or (status='LEASED' and expires_at<=pg_catalog.clock_timestamp())
        order by ordinal for update skip locked limit p_limit
    ), claimed as (
        update saferev_ops.intake_v1 q set status='LEASED',lease=pg_catalog.gen_random_uuid(),
            expires_at=pg_catalog.clock_timestamp()+interval '30 minutes'
        from available a where q.id=a.id returning q.*
    ) select coalesce(pg_catalog.jsonb_agg(pg_catalog.jsonb_build_object(
        'id',id,'observation',observation,'blob',blob,'binding_sha256',binding_sha256,
        'lease',lease,'expires_at',expires_at,'execution_authorized',false) order by ordinal),'[]'::jsonb)
        into result from claimed;
    return result;
end;
$$;

create or replace function public.saferev_release_intake_v1(p_id text,p_lease uuid)
returns jsonb language plpgsql security definer set search_path='' as $$
begin
    update saferev_ops.intake_v1 set status='PENDING',lease=null,expires_at=null
        where id=p_id and status='LEASED' and lease=p_lease
          and expires_at>pg_catalog.clock_timestamp();
    if not found then
        raise exception 'Stale or expired intake lease' using errcode='40001';
    end if;
    return pg_catalog.jsonb_build_object('released',p_id);
end;
$$;

create or replace function public.saferev_inspect_intake_v1(p_id text)
returns jsonb language sql stable security definer set search_path='' as $$
    select pg_catalog.jsonb_build_object('id',id,'status',status,'seen_count',seen_count,
        'last_collected_at',last_collected_at,'expires_at',expires_at)
    from saferev_ops.intake_v1 where id=p_id;
$$;
revoke all on function public.saferev_enqueue_intake_v1(jsonb,jsonb,text) from public,anon,authenticated;
revoke all on function public.saferev_claim_intake_v1(integer) from public,anon,authenticated;
revoke all on function public.saferev_release_intake_v1(text,uuid) from public,anon,authenticated;
revoke all on function public.saferev_inspect_intake_v1(text) from public,anon,authenticated;
grant execute on function public.saferev_enqueue_intake_v1(jsonb,jsonb,text) to service_role;
grant execute on function public.saferev_claim_intake_v1(integer) to service_role;
grant execute on function public.saferev_release_intake_v1(text,uuid) to service_role;
grant execute on function public.saferev_inspect_intake_v1(text) to service_role;
commit;
