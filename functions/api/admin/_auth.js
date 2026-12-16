export async function requireOwner(request,env){
  const t=(request.headers.get('Authorization')||'').replace('Bearer ','');
  if(!t)return null;
  const r=await fetch('https://oauth2.googleapis.com/tokeninfo?id_token='+encodeURIComponent(t));
  if(!r.ok)return null;const info=await r.json();
  if(info.aud!==env.GOOGLE_CLIENT_ID)return null;
  if(info.email!==env.OWNER_EMAIL||info.email_verified!=='true')return null;
  return info;
}
export function deny(){return new Response(JSON.stringify({error:'forbidden'}),{status:403,headers:{'Content-Type':'application/json','Cache-Control':'no-store'}})}
export async function turso(env,sql,args=[]){
  const host=env.TURSO_DATABASE_URL.replace('libsql://','https://');
  const r=await fetch(host+'/v2/pipeline',{method:'POST',headers:{Authorization:'Bearer '+env.TURSO_AUTH_TOKEN,'Content-Type':'application/json'},
  body:JSON.stringify({requests:[{type:'execute',stmt:{sql,args:args.map(a=>typeof a==='number'?{type:'integer',value:String(a)}:{type:'text',value:String(a)})}},{type:'close'}]})});
  const d=await r.json();const res=d.results[0].response.result;
  return res.rows.map(row=>Object.fromEntries(res.cols.map((c,i)=>[c.name,row[i].value])));
}
