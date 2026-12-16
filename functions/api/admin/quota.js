import {requireOwner,deny,turso} from './_auth.js';
export async function onRequestGet({request,env}){
  try{
  if(!await requireOwner(request,env))return deny();
  const rows=await turso(env,"SELECT COUNT(*) c, COALESCE(SUM(size_kb),0) kb FROM materials");
  const used=Math.round(rows[0].kb/1024*100)/100;
  return Response.json({count:Number(rows[0].c),used_mb:used,limit_mb:5120},{headers:{'Cache-Control':'no-store'}});
  }catch(e){return Response.json({error:'Internal server error'},{status:500})}
}
