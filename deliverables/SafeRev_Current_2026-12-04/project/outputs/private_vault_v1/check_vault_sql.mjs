// SQL/role verification against representative Supabase storage tables only.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';
const requireRuntime = createRequire('/private/tmp/saferev-public-sql-20261122/package.json');
const { PGlite } = requireRuntime('@electric-sql/pglite');
const migration = readFileSync('deploy/supabase/002_private_raw_vault.sql','utf8');
let checks=0;
async function setup(rls=true) {
 const db=new PGlite();
 await db.exec(`create role anon; create role authenticated; create role service_role bypassrls;
 create schema storage;
 create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
 create table storage.objects(bucket_id text,name text);
 grant usage on schema storage to anon,authenticated,service_role;
 grant all on storage.objects to anon,authenticated,service_role;
 create policy broader_existing_policy on storage.objects for all to anon,authenticated using(true) with check(true);
 insert into storage.objects values ('saferev-raw-v1','PRIVATE_AUTHORED'),('other','UNCHANGED_OTHER');`);
 if(rls) await db.exec('alter table storage.objects enable row level security;');
 return db;
}
const db=await setup();
try {
 await db.exec(migration);checks++;
 await db.exec(migration);checks++; // Reapplication validates instead of changing bucket configuration.
 for(const role of ['anon','authenticated']) {
  await db.exec('set role '+role);
  const visible=await db.query('select name from storage.objects order by name');
  assert.deepEqual(visible.rows,[{name:'UNCHANGED_OTHER'}]);checks++;
  await assert.rejects(()=>db.query("insert into storage.objects values ('saferev-raw-v1','FORBIDDEN')"),e=>e.code==='42501');checks++;
  assert.equal((await db.query("update storage.objects set name='FORBIDDEN' where bucket_id='saferev-raw-v1'")).affectedRows,0);checks++;
  assert.equal((await db.query("delete from storage.objects where bucket_id='saferev-raw-v1'")).affectedRows,0);checks++;
  await db.exec('reset role;');
 }
 await db.exec('set role service_role;');
 assert.equal((await db.query("select count(*)::int as n from storage.objects where bucket_id='saferev-raw-v1'")).rows[0].n,1);checks++;
 await db.exec("insert into storage.objects values ('saferev-raw-v1','ALLOWED_OPERATOR'); reset role;");checks++;
 const bucket=(await db.query("select public,file_size_limit,allowed_mime_types from storage.buckets where id='saferev-raw-v1'")).rows[0];
 assert.equal(bucket.public,false); assert.equal(Number(bucket.file_size_limit),20000000);
 assert.deepEqual(bucket.allowed_mime_types,['application/octet-stream']);checks++;
} finally { await db.close(); }
for(const kind of ['incompatible_bucket','rls_disabled']) {
 const test=await setup(kind!=='rls_disabled');
 try {
  if(kind==='incompatible_bucket') await test.exec("insert into storage.buckets values ('saferev-raw-v1','PREEXISTING',true,100,null);");
  await assert.rejects(()=>test.exec(migration),e=>e.code==='P0001');checks++;
  await test.exec('rollback;');
  if(kind==='incompatible_bucket') {
   assert.equal((await test.query("select public from storage.buckets where id='saferev-raw-v1'")).rows[0].public,true);checks++;
  } else {
   assert.equal((await test.query('select count(*)::int as n from storage.buckets')).rows[0].n,0);checks++;
  }
 } finally { await test.close(); }
}
console.log(JSON.stringify({status:'PASS',checks,scope:'PostgreSQL-WASM representative tables/RLS; actual Supabase Storage gateway NOT_RUN'},null,2));
