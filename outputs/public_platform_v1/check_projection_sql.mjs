// Disposable PostgreSQL-WASM verification, not a hosted Supabase integration test.
// Runtime: /private/tmp/saferev-public-sql-20261122/node_modules/@electric-sql/pglite
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';
const requireRuntime = createRequire('/private/tmp/saferev-public-sql-20261122/package.json');
const { PGlite } = requireRuntime('@electric-sql/pglite');
const db = new PGlite();
let checks = 0;
async function denied(sql, params = [], code = '42501') {
  await assert.rejects(() => db.query(sql, params), e => e.code === code);
  checks++;
}
try {
  await db.exec('create role anon; create role authenticated; create role service_role bypassrls;');
  await db.exec(readFileSync('deploy/supabase/001_public_projection.sql', 'utf8'));
  checks++;
  const payload = {version:'operational-public-v1',records:[],total_records:0};
  await db.exec('set role anon;');
  assert.equal((await db.query('select count(*)::int as n from public.saferev_public')).rows[0].n, 0);
  checks++;
  await denied("insert into public.saferev_public values ('current',$1,$2,now())", ['a'.repeat(64),payload]);
  await denied('select public.saferev_publish_projection($1,$2,$3)', [payload,'a'.repeat(64),null]);
  await db.exec('reset role; set role service_role;');
  const first = await db.query('select public.saferev_publish_projection($1,$2,$3) as receipt', [payload,'a'.repeat(64),null]);
  assert.equal(first.rows[0].receipt.revision, 'a'.repeat(64)); checks++;
  await denied('select public.saferev_publish_projection($1,$2,$3)', [payload,'b'.repeat(64),null], '40001');
  assert.equal((await db.query('select revision from public.saferev_public')).rows[0].revision, 'a'.repeat(64)); checks++;
  const second = await db.query('select public.saferev_publish_projection($1,$2,$3) as receipt', [payload,'b'.repeat(64),'a'.repeat(64)]);
  assert.equal(second.rows[0].receipt.revision, 'b'.repeat(64)); checks++;
  await denied('select public.saferev_publish_projection($1,$2,$3)', [{version:'forged',records:[]},'c'.repeat(64),'b'.repeat(64)], 'P0001');
  await db.exec('reset role; set role anon;');
  assert.equal((await db.query('select revision from public.saferev_public')).rows[0].revision, 'b'.repeat(64)); checks++;
  console.log(JSON.stringify({status:'PASS',checks,runtime:JSON.parse(readFileSync('/private/tmp/saferev-public-sql-20261122/node_modules/@electric-sql/pglite/package.json','utf8')).version,scope:'PostgreSQL-WASM SQL and role checks; not hosted Supabase or concurrent sessions'},null,2));
} finally { await db.close(); }
