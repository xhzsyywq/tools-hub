import {requireOwner,deny,turso} from './_auth.js';
export async function onRequestGet({request,env}){
  try{
  if(!await requireOwner(request,env))return deny();
  return Response.json(await turso(env,"SELECT id,title,category,type,file_url,size_kb,created_at FROM materials ORDER BY id DESC LIMIT 100"),{headers:{'Cache-Control':'no-store'}});
  }catch(e){return Response.json({error:'Internal server error'},{status:500})}
}
