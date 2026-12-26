const calls=[]; const store=new Map(); store.set('7',{id:'7',title:'文革简论',category:'政治',type:'pdf',file_url:'/materials/y.pdf',tags:'',size_kb:'100',created_at:'2026-12-26 00:00:00'}); store.set('1',{id:'1',title:'花生600题',category:'行测',type:'pdf',file_url:'/materials/x.pdf',tags:'片段阅读,花生',size_kb:'100',created_at:'2026-12-26 00:00:00'});
let nextId=99; let lastInsertArgs=null; let consMode='consistent';
function decodeHex(h){ const b=Buffer.from(h,'hex'); return b.toString('utf8'); }
globalThis.fetch=async(url,opts={})=>{ const u=String(url); calls.push({url:u,method:opts.method||'GET',body:typeof opts.body==='string'?opts.body:''});
 if(u.includes('tokeninfo')) return new Response(JSON.stringify({aud:'test-client',iss:'https://accounts.google.com',email:'owner@test',email_verified:'true',exp:Math.floor(Date.now()/1000)+3600}),{status:200,headers:{'Content-Type':'application/json'}});
 if(u.includes('/v2/pipeline')){ const p=JSON.parse(opts.body); const stmt=p.requests[0].stmt; const args=(stmt.args||[]).map(a=>a.value); let rows=[]; let cols=[{name:'id'}];
   if(stmt.sql.includes('UPDATE materials SET tags')){ const row=store.get(args[1]); if(row){row.tags=args[0]; rows=[{...row}];} cols=['id','title','category','type','file_url','tags','size_kb','created_at'].map(name=>({name})); }
   else if(stmt.sql.includes('INSERT INTO materials')){ lastInsertArgs=args; const row={id:String(nextId++),title:args[0],category:args[1],type:args[2],file_url:args[3],tags:args[4],size_kb:String(args[5]),created_at:'2026-12-27 00:00:00'}; store.set(row.id,row); rows=[{...row}]; cols=['id','title','category','type','file_url','tags','size_kb','created_at'].map(name=>({name})); }
   else if(stmt.sql.includes('SELECT title FROM materials WHERE size_kb')){ cols=[{name:'title'}]; rows=[...store.values()].map(r=>({title:r.title})); }
   else if(stmt.sql.includes('SELECT COALESCE')){ cols=[{name:'kb'}]; rows=[{kb:'0'}]; }
   else if(stmt.sql.includes('SELECT id, title, tags FROM materials')){ cols=['id','title','tags'].map(name=>({name})); rows=[...store.values()].filter(r=>r.id==='1'||r.id==='7').map(r=>({id:r.id,title:r.title,tags:r.tags})); }
   const hr=rows.map(r=>cols.map(c=>({type:'text',value:String(r[c.name]??'')})));
   return new Response(JSON.stringify({results:[{response:{result:{cols,rows:hr}}}]}),{status:200,headers:{'Content-Type':'application/json'}}); }
 if(u.includes('api.github.com')){ if((opts.method||'GET')==='PUT') return new Response(JSON.stringify({content:{sha:'abc123'}}),{status:201,headers:{'Content-Type':'application/json'}}); return new Response(JSON.stringify({sha:'abc123'}),{status:200,headers:{'Content-Type':'application/json'}}); }
 if(u.includes('ep-test.aws.neon.tech/sql')){
   const b=JSON.parse(opts.body); const q=b.query||'';
   if(q.includes('SELECT id, title, tags FROM materials_backup')){ let rows;
     if(consMode==='consistent') rows=[{id:'1',title:'花生600题',tags:'片段阅读,花生'},{id:'7',title:'文革简论',tags:''}];
     else if(consMode==='tagsdiff') rows=[{id:'1',title:'花生600题',tags:'片段阅读'},{id:'7',title:'文革简论',tags:''}];
     else if(consMode==='missing-and-tagsdiff') rows=[{id:'1',title:'花生600题',tags:'片段阅读'}];
     else if(consMode==='neonfail') return new Response('{}',{status:500});
     return new Response(JSON.stringify({rows}),{status:200,headers:{'Content-Type':'application/json'}}); }
   return new Response(JSON.stringify({rows:[{id:'1'}]}),{status:200,headers:{'Content-Type':'application/json'}}); }
 if(u.includes('v1beta/sql')){
   const b=JSON.parse(opts.body); const q=b.query||'';
   if(q.includes('SELECT id, title, tags FROM materials_backup')){ let rows;
     if(consMode==='consistent'||consMode==='tagsdiff'||consMode==='neonfail') rows=[{id:'1',title:'花生600题',tags:'片段阅读,花生'},{id:'7',title:'文革简论',tags:''}];
     else rows=[{id:'1',title:'花生600题',tags:'片段阅读,花生'}]; // missing id7
     // tidb shape: types with names + rows arrays
     return new Response(JSON.stringify({types:[{name:'id'},{name:'title'},{name:'tags'}], rows: rows.map(r=>[r.id,r.title,r.tags])}),{status:200,headers:{'Content-Type':'application/json'}}); }
   return new Response(JSON.stringify({rowsAffected:1}),{status:200,headers:{'Content-Type':'application/json'}}); }
 throw new Error('unexpected '+u); };
const env={OWNER_EMAIL:'owner@test',GOOGLE_CLIENT_ID:'test-client',SESSION_SECRET:'s',TURSO_DATABASE_URL:'https://db.example.invalid',TURSO_AUTH_TOKEN:'t',GITHUB_TOKEN:'g',NEON_DATABASE_URL:'https://user:pass@ep-test-pooler.aws.neon.tech/db',TIDB_DATABASE_URL:'https://user:pass@tidb.example.invalid/testdb'};
const up=await import('/tmp/tagmerged/functions/api/admin/upload.js');
const cons=await import('/tmp/tagmerged/functions/api/admin/consistency.js');
const out=[];
async function upCall(label,tagsVal,include=true,envx=env,title='隔离标题X'){
  lastInsertArgs=null; const ghBefore=calls.filter(c=>c.url.includes('api.github.com')).length; const szB=store.size;
  const fd=new FormData(); fd.append('file',new File(['hello world plain text'],'note.txt',{type:'text/plain'})); fd.append('title',title); fd.append('category','行测'); if(include) fd.append('tags',tagsVal);
  const res=await up.onRequestPost({request:new Request('http://local/api/admin/upload',{method:'POST',headers:{Authorization:'Bearer faketoken'},body:fd}),env:envx});
  out.push({id:label,status:res.status,body:await res.text(),insertTags:lastInsertArgs?lastInsertArgs[4]:null,ghPuts:calls.filter(c=>c.url.includes('api.github.com')).length-ghBefore,rows:[szB,store.size]});
}
await upCall('2.1-upload-tags','Foo，FOO,花生');
await upCall('2.2-upload-empty','',true,env,'空标签标题A');
await upCall('2.2-upload-nofield',null,false,env,'无字段标题B');
await upCall('2.3-upload-overlimit','汉'.repeat(21),true,env,'超限标题C');
await upCall('2.5-backup-unconfigured','abc',true,{...env,NEON_DATABASE_URL:'',TIDB_DATABASE_URL:''},'备份失败标题Y');
// 2.4 backup SQL decode (tidb hex tags param position 5)
{ const tidb=calls.filter(c=>c.url.includes('v1beta/sql')).map(c=>c.body).find(b=>b.includes('materials_backup'));
  const neon=calls.filter(c=>c.url.includes('neon.tech/sql')).map(c=>c.body).find(b=>b.includes('materials_backup'));
  out.push({id:'2.4-backup-sql', neonHasTagsUpdate: neon? neon.includes('tags=EXCLUDED.tags'):null, tidbHasTagsUpdate: tidb? tidb.includes('tags=VALUES(tags)'):null, neonSample: neon? JSON.parse(neon).query.slice(0,260):null}); }
// consistency modes (turso store id1 tags currently 片段阅读,花生 ; ensure)
store.get('1').tags='片段阅读,花生';
for(const mode of ['consistent','tagsdiff','missing-and-tagsdiff','neonfail']){
  consMode=mode;
  const res=await cons.onRequestGet({request:new Request('http://local/api/admin/consistency',{headers:{Authorization:'Bearer faketoken'}}),env});
  const j=JSON.parse(await res.text());
  out.push({id:'4-'+mode, status:res.status, counts:j.counts, sources:j.sources, differences:j.differences, storeUnchanged: store.get('1').tags});
}
consMode='consistent';
{ const res=await cons.onRequestGet({request:new Request('http://local/api/admin/consistency'),env}); out.push({id:'4.5-unauth', status:res.status, body:await res.text()}); }
console.log(JSON.stringify(out,null,1));
