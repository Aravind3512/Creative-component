-- Operator-reviewed preparation only. No activation, network, model or scheduler.
begin;
create table if not exists saferev_ops.op_collection_meta(key text primary key,value text not null);
insert into saferev_ops.op_collection_meta values('schema','1') on conflict(key) do nothing;
do $$ begin
 if (select value from saferev_ops.op_collection_meta where key='schema') is distinct from '1' then
  raise exception 'Incompatible collection campaign schema';
 end if;
end $$;
create table if not exists saferev_ops.op_collection_campaign(
 id text primary key,sha text unique not null,plan text not null,approval_sha text,
 charged_requests integer not null default 0 check(charged_requests>=0),
 charged_transport bigint not null default 0 check(charged_transport>=0),
 charged_decoded bigint not null default 0 check(charged_decoded>=0),last_clock text);
create table if not exists saferev_ops.op_collection_cycle(
 id text primary key,campaign text not null references saferev_ops.op_collection_campaign(id),
 ordinal integer not null,cycle text not null,due_at text not null,ends_at text not null,
 status text not null default 'PENDING',lease text,expires text,completion text,
 unique(campaign,ordinal));
create index if not exists saferev_collection_due on saferev_ops.op_collection_cycle(campaign,status,ordinal);
alter table saferev_ops.op_collection_meta enable row level security;
alter table saferev_ops.op_collection_campaign enable row level security;
alter table saferev_ops.op_collection_cycle enable row level security;
revoke all on saferev_ops.op_collection_meta,saferev_ops.op_collection_campaign,
 saferev_ops.op_collection_cycle from public,anon,authenticated;
grant select,insert,update on saferev_ops.op_collection_meta,saferev_ops.op_collection_campaign,
 saferev_ops.op_collection_cycle to service_role;
commit;
