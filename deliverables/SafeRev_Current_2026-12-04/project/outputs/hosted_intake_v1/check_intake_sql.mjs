// Offline SQL contract tests; metadata stands in for object storage, never real source bytes.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';
const requireRuntime=createRequire('/private/tmp/saferev-public-sql-20261122/package.json');
const {PGlite}=requireRuntime('@electric-sql/pglite');
const fixtures=JSON.parse(readFileSync('outputs/hosted_intake_v1/authored_contract_fixtures.json','utf8'));
const db=new PGlite();let checks=0;
async function rejected(query,params=[],code='P0001') {
 await assert.rejects(()=>db.query(query,params),e=>e.code===code);checks++;
}
async function enqueue(f) {
 return (await db.query('select public.saferev_enqueue_intake_v1($1,$2,$3) as value',[f.observation,f.blob,f.binding])).rows[0].value;
}
async function claim(limit) {
 return (await db.query('select public.saferev_claim_intake_v1($1) as value',[limit])).rows[0].value;
}
async function release(item) {
 return (await db.query('select public.saferev_release_intake_v1($1,$2) as value',[item.id,item.lease])).rows[0].value;
}
try {
 await db.exec(`create role anon;create role authenticated;create role service_role bypassrls;
 create schema storage;
 create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
 create table storage.objects(bucket_id text,name text,metadata jsonb);
 alter table storage.objects enable row level security;`);
 await db.exec(readFileSync('deploy/supabase/002_private_raw_vault.sql','utf8'));
 await db.exec(readFileSync('deploy/supabase/003_private_intake.sql','utf8'));checks++;
 await db.exec(readFileSync('deploy/supabase/003_private_intake.sql','utf8'));checks++;
 const f=fixtures[0];
 for(const role of ['anon','authenticated']) {
  await db.exec('set role '+role);
  await rejected('select * from saferev_ops.intake_v1',[],'42501');
  await rejected('select public.saferev_enqueue_intake_v1($1,$2,$3)',[f.observation,f.blob,f.binding],'42501');
  await rejected('select public.saferev_claim_intake_v1(1)',[],'42501');
  await rejected('select public.saferev_inspect_intake_v1($1)',['a'.repeat(64)],'42501');
  await rejected('select public.saferev_release_intake_v1($1,$2)',['a'.repeat(64),'00000000-0000-4000-8000-000000000000'],'42501');
  await db.exec('reset role;');
 }
 await rejected('select public.saferev_enqueue_intake_v1($1,$2,$3)',[f.observation,f.blob,f.binding]);
 for(const fixture of fixtures) {
  const sha=fixture.blob.sha256;
  await db.query("insert into storage.objects values ('saferev-raw-v1',$1,$2)",['sha256/'+sha.slice(0,2)+'/'+sha,{size:42}]);
 }
 const wrongSize={...f.blob,size:43};
 await rejected('select public.saferev_enqueue_intake_v1($1,$2,$3)',[f.observation,wrongSize,f.binding]);
 await db.exec('set role service_role;');
 const receipts=[];
 for(const fixture of fixtures) {const r=await enqueue(fixture);assert.equal(r.duplicate,false);assert.match(r.id,/^[a-f0-9]{64}$/);receipts.push(r);checks++;}
 assert.equal(new Set(receipts.map(r=>r.id)).size,4);checks++;
 const duplicate=structuredClone(f);duplicate.observation.collected_at='2026-11-22T16:00:00Z';
 const repeated=await enqueue(duplicate);
 assert.equal(repeated.id,receipts[0].id);assert.equal(repeated.duplicate,true);assert.equal(repeated.seen_count,2);checks++;
 const conflict=structuredClone(f);conflict.observation.headline='Conflicting bound source metadata';
 await rejected('select public.saferev_enqueue_intake_v1($1,$2,$3)',[conflict.observation,conflict.blob,conflict.binding]);
 await rejected('select public.saferev_claim_intake_v1(21)');
 const first=await claim(2);const second=await claim(20);
 assert.equal(first.length,2);assert.equal(second.length,2);assert.equal(new Set([...first,...second].map(x=>x.id)).size,4);checks++;
 assert.ok([...first,...second].every(x=>x.execution_authorized===false));checks++;
 assert.deepEqual(await claim(20),[]);checks++;
 await rejected('select public.saferev_release_intake_v1($1,$2)',[first[0].id,'00000000-0000-4000-8000-000000000000'],'40001');
 assert.deepEqual(await release(first[0]),{released:first[0].id});checks++;
 const renewed=(await claim(1))[0];assert.equal(renewed.id,first[0].id);assert.notEqual(renewed.lease,first[0].lease);checks++;
 await rejected('select public.saferev_release_intake_v1($1,$2)',[first[0].id,first[0].lease],'40001');
 const inspected=(await db.query('select public.saferev_inspect_intake_v1($1) as value',[first[0].id])).rows[0].value;
 assert.equal(inspected.status,'LEASED');assert.equal(inspected.seen_count,2);checks++;
 await db.exec('reset role;');
 await db.query("update saferev_ops.intake_v1 set expires_at=now()-interval '1 minute' where id=$1",[renewed.id]);
 await db.exec('set role service_role;');
 const recovered=(await claim(1))[0];assert.equal(recovered.id,renewed.id);assert.notEqual(recovered.lease,renewed.lease);checks++;
 await rejected('select public.saferev_release_intake_v1($1,$2)',[renewed.id,renewed.lease],'40001');
 await db.exec('reset role;');
 assert.equal((await db.query('select count(*)::int as n from saferev_ops.intake_v1')).rows[0].n,4);checks++;
 console.log(JSON.stringify({status:'PASS',checks,scope:'PostgreSQL-WASM representative Storage metadata and intake RPC; no hosted/multi-session/storage-byte proof'},null,2));
} finally {await db.close();}
