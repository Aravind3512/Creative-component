// Disposable test-only PostgreSQL-WASM bridge. Never opens a network port.
import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
import {createInterface} from 'node:readline';
const require = createRequire(process.env.SAFEREV_PGLITE_PREFIX+'/package.json');
const {PGlite}=require('@electric-sql/pglite');
const db=new PGlite();
await db.exec(`create role anon;create role authenticated;create role service_role bypassrls;
create schema storage;
create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(bucket_id text,name text,metadata jsonb);
alter table storage.objects enable row level security;`);
for (const file of ['001_public_projection.sql','002_private_raw_vault.sql','003_private_intake.sql','004_private_execution.sql','005_private_collection_campaign.sql','006_private_child_campaign.sql']) {
 await db.exec(readFileSync('deploy/supabase/'+file,'utf8'));
}
process.stdout.write('{"ready":true}\n');
function decode(value) {
 if(value && typeof value==='object' && value.__bytea_b64!==undefined) return Uint8Array.from(Buffer.from(value.__bytea_b64,'base64'));
 return value;
}
function encode(key,value) {
 if(value instanceof Uint8Array) return {__bytea_b64:Buffer.from(value).toString('base64')};
 if(typeof value==='bigint') return Number(value);
 return value;
}
for await (const line of createInterface({input:process.stdin,crlfDelay:Infinity})) {
 const request=JSON.parse(line);
 if(request.stop) break;
 try {
  let parameter=0;const query=request.query.replace(/%s/g,()=>'$'+(++parameter));
  const result=await db.query(query,(request.parameters||[]).map(decode));
  const columns=result.fields.map(f=>f.name);
  const rows=result.rows.map(row=>columns.map(column=>row[column]));
  process.stdout.write(JSON.stringify({columns,rows,rowcount:result.affectedRows??rows.length},encode)+'\n');
 } catch(error) {
  process.stdout.write(JSON.stringify({error:error.message,code:error.code})+'\n');
 }
}
process.stdin.destroy();
await db.close();
