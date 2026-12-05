-- Operator-reviewed private execution ledger; no source/model dispatch or deployment.
begin;
create table if not exists saferev_ops.op_meta(key text primary key,value text not null);
insert into saferev_ops.op_meta values ('schema','1'),('engine','postgres-v1')
    on conflict(key) do nothing;
do $$
begin
    if (select value from saferev_ops.op_meta where key='schema') is distinct from '1'
       or (select value from saferev_ops.op_meta where key='engine') is distinct from 'postgres-v1' then
        raise exception 'Incompatible operational PostgreSQL schema';
    end if;
end;
$$;
create table if not exists saferev_ops.op_identity(native_key text primary key,entity text not null);
create table if not exists saferev_ops.op_seen(
    rowid bigint generated always as identity unique,
    id text primary key,entity text not null,observation text not null);
create index if not exists saferev_op_seen_entity on saferev_ops.op_seen(entity);
create table if not exists saferev_ops.op_catalog(
    entity text primary key,fields text not null,scope text not null,sha text not null);
create table if not exists saferev_ops.op_job(
    rowid bigint generated always as identity unique,
    id text primary key,entity text not null,family text not null,
    observation text not null,blockers text not null,status text not null default 'PENDING',
    lease text,expires text,item text,result text,analyzed_at text);
create index if not exists saferev_op_job_pending on saferev_ops.op_job(status,rowid);
create table if not exists saferev_ops.op_attempt(
    job text not null references saferev_ops.op_job(id),stage text not null,
    request text not null,status text not null default 'STARTED',
    server_complete integer not null default 0 check(server_complete in (0,1)),
    raw bytea not null default ''::bytea check(octet_length(raw)<=128000),
    result text,primary key(job,stage));
create table if not exists saferev_ops.op_intake_receipt(
    intake_id text primary key references saferev_ops.intake_v1(id),
    binding_sha256 text not null,seen_id text not null references saferev_ops.op_seen(id),
    job_id text references saferev_ops.op_job(id));

-- Preserve the existing intake row and bytes; only advance ownership state atomically
-- with a durable observation/job/receipt in this same database.
alter table saferev_ops.intake_v1 drop constraint intake_v1_status_check;
alter table saferev_ops.intake_v1 add constraint intake_v1_status_check
    check(status in ('PENDING','LEASED','TRANSFERRED'));
alter table saferev_ops.intake_v1 drop constraint intake_v1_check;
alter table saferev_ops.intake_v1 add constraint intake_v1_check
    check ((status in ('PENDING','TRANSFERRED') and lease is null and expires_at is null)
        or (status='LEASED' and lease is not null and expires_at is not null));

-- Two bounded compatibility functions keep shared business rules identical to SQLite.
create or replace function saferev_ops.json_extract(value text, selector text)
returns text language sql immutable strict set search_path='' as $$
    select value::jsonb ->> pg_catalog.substr(selector,3);
$$;
create or replace function saferev_ops.op_source_clock(value text)
returns timestamptz language sql stable strict set search_path='' as $$
    select value::timestamptz;
$$;
revoke all on function saferev_ops.json_extract(text,text) from public,anon,authenticated;
revoke all on function saferev_ops.op_source_clock(text) from public,anon,authenticated;
grant execute on function saferev_ops.json_extract(text,text) to service_role;
grant execute on function saferev_ops.op_source_clock(text) to service_role;
grant usage on schema saferev_ops to service_role;
-- Existing operator service-role bypass is unchanged. No new role or credential.
grant select,insert,update on saferev_ops.intake_v1 to service_role;
grant select,insert,update on saferev_ops.op_meta,saferev_ops.op_identity,
    saferev_ops.op_seen,saferev_ops.op_catalog,saferev_ops.op_job,
    saferev_ops.op_attempt,saferev_ops.op_intake_receipt to service_role;
grant usage,select on sequence saferev_ops.op_seen_rowid_seq,
    saferev_ops.op_job_rowid_seq to service_role;
alter table saferev_ops.op_meta enable row level security;
alter table saferev_ops.op_identity enable row level security;
alter table saferev_ops.op_seen enable row level security;
alter table saferev_ops.op_catalog enable row level security;
alter table saferev_ops.op_job enable row level security;
alter table saferev_ops.op_attempt enable row level security;
alter table saferev_ops.op_intake_receipt enable row level security;
revoke all on saferev_ops.op_meta,saferev_ops.op_identity,saferev_ops.op_seen,
    saferev_ops.op_catalog,saferev_ops.op_job,saferev_ops.op_attempt,
    saferev_ops.op_intake_receipt from public,anon,authenticated;
commit;
