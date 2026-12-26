// GET /api/materials — 主查 Turso，失败 fallback Neon，再失败 TiDB
// 密钥（Pages Settings -> Variables and Secrets，只在控制台填）：
//   TURSO_DATABASE_URL / TURSO_AUTH_TOKEN / TURSO_READONLY_TOKEN(可选)
//   NEON_DATABASE_URL  postgresql://...（Neon 控制台连接串）
//   TIDB_DATABASE_URL  mysql://user:pass@host/test（TiDB Connect 页）
// 调试：?source=turso|neon|tidb 强制单源（公开只读数据）
const COLS = 'id,title,category,type,file_url,tags,size_kb,created_at';
function json(data, status=200, source=''){
  return new Response(JSON.stringify(data),{status,headers:{'content-type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Materials-Source':source}});
}
async function fromTurso(env){
  const url=env.TURSO_DATABASE_URL, token=env.TURSO_READONLY_TOKEN||env.TURSO_AUTH_TOKEN;
  if(!url||!token) throw new Error('turso unconfigured');
  const base=url.replace(/^libsql:\/\//,'https://').replace(/\/$/,'');
  const res=await fetch(base+'/v2/pipeline',{method:'POST',headers:{authorization:'Bearer '+token,'content-type':'application/json'},body:JSON.stringify({requests:[{type:'execute',stmt:{sql:`SELECT ${COLS} FROM materials ORDER BY created_at DESC LIMIT 100`}},{type:'close'}]})});
  if(!res.ok) throw new Error('turso '+res.status);
  const data=await res.json();
  const result=data.results?.[0]?.response?.result;
  if(!result) throw new Error('turso shape');
  const cols=result.cols.map(c=>c.name);
  return (result.rows||[]).map(row=>{const o={};row.forEach((cell,i)=>{o[cols[i]]=cell&&cell.type!=='null'?cell.value:null;});return o;});
}
async function fromNeon(env){
  const conn=env.NEON_DATABASE_URL;
  if(!conn) throw new Error('neon unconfigured');
  const host=new URL(conn).hostname.replace('-pooler','');
  const res=await fetch(`https://${host}/sql`,{method:'POST',headers:{'Neon-Connection-String':conn,'content-type':'application/json'},body:JSON.stringify({query:`SELECT ${COLS} FROM materials_backup ORDER BY created_at DESC LIMIT 100`,params:[]})});
  if(!res.ok) throw new Error('neon '+res.status);
  const data=await res.json();
  if(!Array.isArray(data.rows)) throw new Error('neon shape');
  return data.rows;
}
async function fromTiDB(env){
  const conn=env.TIDB_DATABASE_URL;
  if(!conn) throw new Error('tidb unconfigured');
  const u=new URL(conn);
  const db=(u.pathname||'/test').slice(1)||'test';
  const auth=btoa(decodeURIComponent(u.username)+':'+decodeURIComponent(u.password));
  const res=await fetch(`https://http-${u.hostname}/v1beta/sql`,{method:'POST',headers:{authorization:'Basic '+auth,'content-type':'application/json','TiDB-Database':db},body:JSON.stringify({database:db,query:`SELECT ${COLS} FROM materials_backup ORDER BY created_at DESC LIMIT 100`})});
  if(!res.ok) throw new Error('tidb '+res.status);
  const data=await res.json();
  // serverless 驱动响应: {types:[{name}], rows:[[..]]} 或 rows 为对象数组
  if(Array.isArray(data.rows)&&data.rows.length&&!Array.isArray(data.rows[0])) return data.rows;
  const cols=(data.types||[]).map(t=>t.name);
  if(!cols.length||!Array.isArray(data.rows)) throw new Error('tidb shape');
  return data.rows.map(row=>{const o={};row.forEach((v,i)=>{o[cols[i]]=v;});return o;});
}
export async function onRequestGet({env,request}){
  const forced=new URL(request.url).searchParams.get('source');
  const chain=[['turso',fromTurso],['neon',fromNeon],['tidb',fromTiDB]].filter(([n])=>!forced||n===forced);
  let lastErr;
  for(const [name,fn] of chain){
    try{ return json(await fn(env),200,name); }catch(e){ lastErr=e; }
  }
  return json({error:'Internal server error',detail:String(lastErr&&lastErr.message||lastErr)},500,forced||'none');
}
