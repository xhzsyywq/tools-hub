// Isolated handler test: stub global fetch BEFORE importing handlers (turso/github/backup all go through fetch).
const calls = [];
let tursoRows = []; // behavior switched per test via tursoResponder
let tursoResponder = null;
let githubOk = true;
const store = new Map(); // id -> {id,title,category,type,file_url,tags,size_kb,created_at}
store.set(1, {id:1,title:'花生600题',category:'行测',type:'pdf',file_url:'/materials/x.pdf',tags:'片段阅读,花生',size_kb:100,created_at:'2026-12-26 00:00:00'});
store.set(7, {id:7,title:'文革简论',category:'政治',type:'pdf',file_url:'/materials/y.pdf',tags:'',size_kb:100,created_at:'2026-12-26 00:00:00'});
const origFetch = globalThis.fetch;
globalThis.fetch = async (url, opts={}) => {
  const u = String(url);
  calls.push({url:u, method:opts.method||'GET', body: typeof opts.body==='string'? opts.body.slice(0,600): String(opts.body||'')});
  if (u.includes('oauth2.googleapis.com/tokeninfo')) {
    return new Response(JSON.stringify({aud:'test-client', iss:'https://accounts.google.com', email:'owner@test', email_verified:'true', exp: Math.floor(Date.now()/1000)+3600}), {status:200, headers:{'Content-Type':'application/json'}});
  }
  if (u.includes('/v2/pipeline')) {
    const payload = JSON.parse(opts.body);
    const stmt = payload.requests[0].stmt; const sql = stmt.sql; const args = (stmt.args||[]).map(a=>a.value);
    const rows = tursoResponder ? tursoResponder(sql, args) : [];
    const cols = rows.length? Object.keys(rows[0]).map(name=>({name})) : [{name:'id'}];
    const hranaRows = rows.map(r=> cols.map(c=>({type:'text', value: String(r[c.name] ?? '')})));
    return new Response(JSON.stringify({results:[{response:{result:{cols, rows:hranaRows}}}]}), {status:200, headers:{'Content-Type':'application/json'}});
  }
  if (u.includes('api.github.com')) {
    if (!githubOk) return new Response('{}', {status:500});
    if ((opts.method||'GET')==='PUT') return new Response(JSON.stringify({content:{sha:'abc123'}}), {status:201, headers:{'Content-Type':'application/json'}});
    return new Response(JSON.stringify({sha:'abc123'}), {status:200, headers:{'Content-Type':'application/json'}});
  }
  if (u.includes('-pooler') || u.includes('/sql') || u.includes('v1beta/sql')) {
    // backup neon/tidb + consistency neon/tidb fetches: record only, return plausible ok
    return new Response(JSON.stringify({rows:[{id:'1'}], rowsAffected:1}), {status:200, headers:{'Content-Type':'application/json'}});
  }
  return origFetch(url, opts);
};
function tursoDefault(sql, args){
  if (/^UPDATE materials SET tags/.test(sql)) {
    const [tags, id] = args; const row = store.get(Number(id)); if(!row) return [];
    row.tags = String(tags); return [{...row}];
  }
  if (/SELECT title FROM materials WHERE size_kb/.test(sql)) return [...store.values()].map(r=>({title:r.title}));
  if (/SELECT COALESCE\(SUM/.test(sql)) return [{kb:'0'}];
  if (/INSERT INTO materials/.test(sql)) {
    const [title,cat,ext,file_url,tags,sizeKb] = args;
    const row={id:99,title,category:cat,type:ext,file_url,tags,size_kb:sizeKb,created_at:'2026-12-27 00:00:00'};
    store.set(99,row); return [{...row}];
  }
  if (/SELECT id, title, tags FROM materials/.test(sql)) return [...store.values()].map(r=>({id:String(r.id),title:r.title,tags:r.tags}));
  return [];
}
tursoResponder = tursoDefault;
const env = { OWNER_EMAIL:'owner@test', GOOGLE_CLIENT_ID:'test-client', SESSION_SECRET:'test-secret-please-change', TURSO_DATABASE_URL:'https://db.example.invalid', TURSO_AUTH_TOKEN:'fake-token', GITHUB_TOKEN:'fake-gh', NEON_DATABASE_URL:'https://user:pass@ep-test-pooler.aws.neon.tech/db', TIDB_DATABASE_URL:'https://user:pass@tidb.example.invalid/testdb' };
// session cookie path: use Bearer tokeninfo path instead (requireOwner falls back to Bearer). Simpler & isolated.
function reqJSON(body){ return new Request('http://local/api/admin/material-tags', {method:'POST', headers:{'Content-Type':'application/json', Authorization:'Bearer faketoken'}, body: JSON.stringify(body)}); }
function reqNoAuth(body){ return new Request('http://local/api/admin/material-tags', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body)}); }
const mt = await import('/tmp/tagmerged/functions/api/admin/material-tags.js');
const up = await import('/tmp/tagmerged/functions/api/admin/upload.js');
const cons = await import('/tmp/tagmerged/functions/api/admin/consistency.js');
async function txt(res){ return {status:res.status, body: await res.text()}; }
const out=[];
// 3.1 unauth
calls.length=0; let r = await mt.onRequestPost({request:reqNoAuth({id:1,tags:'花生'}), env}); out.push({id:'3.1-unauth', ...(await txt(r)), storeTags:store.get(1).tags});
// 3.2 legal mixed
r = await mt.onRequestPost({request:reqJSON({id:1,tags:' Foo，FOO,花生 '}), env}); out.push({id:'3.2-legal', ...(await txt(r)), storeTags:store.get(1).tags, backupCalls: calls.filter(c=>c.url.includes('/sql')||c.url.includes('v1beta')).map(c=>c.body.slice(0,300))});
// reset
store.get(1).tags='片段阅读,花生';
// 3.3 errors
for (const [label,body] of [['id-missing-row',{id:999,tags:'abc'}],['single-21',{id:1,tags:'汉'.repeat(21)}],['count-9',{id:1,tags:'a,b,c,d,e,f,g,h,i'}],['no-id',{tags:'abc'}],['tags-number',{id:1,tags:123}],['tags-array',{id:1,tags:['a']}],['tags-null',{id:1,tags:null}]]){
  const before=store.get(1).tags; const res=await mt.onRequestPost({request:reqJSON(body), env}); out.push({id:'3.3-'+label, ...(await txt(res)), before, after:store.get(1).tags});
}
// 3.4 clear
r = await mt.onRequestPost({request:reqJSON({id:1,tags:''}), env}); out.push({id:'3.4-clear', ...(await txt(r)), storeTags:store.get(1).tags});
// 3.6 idempotent x2
store.get(1).tags='old';
r = await mt.onRequestPost({request:reqJSON({id:1,tags:'PDF,花生'}), env}); const a=store.get(1).tags;
r = await mt.onRequestPost({request:reqJSON({id:1,tags:'PDF,花生'}), env}); out.push({id:'3.6-idempotent', first:a, second:store.get(1).tags, ...(await txt(r))});
// invalid json
{ const bad=new Request('http://local/x',{method:'POST',headers:{Authorization:'Bearer faketoken','Content-Type':'application/json'}, body:'{oops'}); const res=await mt.onRequestPost({request:bad, env}); out.push({id:'3.3-invalid-json', ...(await txt(res)), after:store.get(1).tags}); }
// 2.x upload: valid txt file (magic: no NUL, not html)
async function uploadWith(tagsVal, includeTags=true){
  const fd=new FormData();
  fd.append('file', new File(['hello world plain text'], 'note.txt', {type:'text/plain'}));
  fd.append('title','隔离测试标题'); fd.append('category','行测');
  if(includeTags) fd.append('tags', tagsVal);
  return await up.onRequestPost({request:new Request('http://local/api/admin/upload',{method:'POST', headers:{Authorization:'Bearer faketoken'}, body:fd}), env});
}
calls.length=0; store.delete(99);
r = await uploadWith('Foo，FOO,花生'); out.push({id:'2.1-upload-tags', ...(await txt(r)), insertedTags: store.get(99)?.tags ?? null, ghPut: calls.some(c=>c.url.includes('api.github.com')&&c.method==='PUT')});
store.delete(99);
r = await uploadWith('', false); out.push({id:'2.2-upload-notags-field', ...(await txt(r)), insertedTags: store.get(99)?.tags ?? null});
store.delete(99);
r = await uploadWith('汉'.repeat(21)); out.push({id:'2.3-upload-overlimit', ...(await txt(r)), inserted: store.has(99), ghPutAfterReset: 'see calls count check separately'});
// check github PUT count for overlimit: reset counters around one call
{ calls.length=0; const res=await uploadWith('汉'.repeat(21)); const puts=calls.filter(c=>c.url.includes('api.github.com')).length; out.push({id:'2.3-gh-put-count', puts, status:res.status}); }
// 2.5 backup failure does not rollback: make backup fetch throw by pointing neon/tidb hosts to failing fetch? Our stub returns ok; instead test syncMaterialBackup swallow: env without urls -> attempt throws unconfigured, caught. Upload still 200.
{ const env2={...env, NEON_DATABASE_URL:'', TIDB_DATABASE_URL:''}; store.delete(99); const fd=new FormData(); fd.append('file', new File(['hello again text'],'note2.txt',{type:'text/plain'})); fd.append('title','备份失败测试'); fd.append('category','行测'); fd.append('tags','abc');
  const res=await up.onRequestPost({request:new Request('http://local/api/admin/upload',{method:'POST',headers:{Authorization:'Bearer faketoken'},body:fd}), env:env2}); out.push({id:'2.5-backup-unconfigured', status:res.status, body:await res.text(), inserted:store.has(99)}); }
console.log(JSON.stringify(out,null,1));
