-- Operator-reviewed preparation only. No network, model or schedule activation.
begin;
create table if not exists saferev_ops.op_child_meta(key text primary key,value text not null);
insert into saferev_ops.op_child_meta values('schema','1') on conflict(key) do nothing;
do $$ begin
 if (select value from saferev_ops.op_child_meta where key='schema') is distinct from '1' then
  raise exception 'Incompatible NWS child campaign schema';
 end if;
end $$;
create table if not exists saferev_ops.op_child_policy(
 id text primary key,sha text unique not null,policy text not null,approval_sha text,
 requests integer not null default 0 check(requests>=0),
 transport bigint not null default 0 check(transport>=0),
 decoded bigint not null default 0 check(decoded>=0),last_clock text);
create table if not exists saferev_ops.op_child_cycle(
 policy text not null references saferev_ops.op_child_policy(id),cycle text not null,
 plan_sha text not null,lease text not null,status text not null,receipt_sha text,
 primary key(policy,cycle));
alter table saferev_ops.op_child_meta enable row level security;
alter table saferev_ops.op_child_policy enable row level security;
alter table saferev_ops.op_child_cycle enable row level security;
revoke all on saferev_ops.op_child_meta,saferev_ops.op_child_policy,
 saferev_ops.op_child_cycle from public,anon,authenticated;
grant select,insert,update on saferev_ops.op_child_meta,saferev_ops.op_child_policy,
 saferev_ops.op_child_cycle to service_role;
commit;
