import {requireOwner,deny,turso} from './_auth.js';
export async function onRequestPost({request,env}){
  if(!await requireOwner(request,env))return deny();
  const fd=await request.formData();const file=fd.get('file');
  if(!file||file.size>25*1024*1024)return Response.json({error:'file too large (max 25MB)'},{status:400});
  const ext=(file.name.split('.').pop()||'').toLowerCase();
  if(file.name.toLowerCase().split('.').some(x=>['html','htm','svg','js','php','exe','sh'].includes(x)))return Response.json({error:'type not allowed'},{status:400});
  const name=Date.now()+'_'+file.name.replace(/[^\w.\-\u4e00-\u9fa5【】]/g,'_');
  const buf=new Uint8Array(await file.arrayBuffer());let bin='';buf.forEach(b=>bin+=String.fromCharCode(b));
  const gh=await fetch(`https://api.github.com/repos/xhzsyywq/tools-hub/contents/public/materials/${encodeURIComponent(name)}`,
    {method:'PUT',headers:{Authorization:'Bearer '+env.GITHUB_TOKEN,'Content-Type':'application/json','User-Agent':'sleepywhale'},
     body:JSON.stringify({message:'上传资料 '+name,content:btoa(bin)})});
  if(!gh.ok)return Response.json({error:'github '+gh.status},{status:502});
  const title=fd.get('title')||name,cat=fd.get('category')||'未分类';
  const type=name.split('.').pop().toLowerCase();
  await turso(env,"INSERT INTO materials(title,category,type,file_url,tags,size_kb) VALUES(?,?,?,?,?,?)",
    [title,cat,type,'/materials/'+name,'',Math.round(file.size/1024)]);
  return Response.json({ok:true,file_url:'/materials/'+name});
}
