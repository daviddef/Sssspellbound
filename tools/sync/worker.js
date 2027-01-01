/* Keeps one locked record for each family. It never sees the family code or anything inside the record: the game locks it first.
   A new record needs an invite, and each invite holds one family at a time, so the public page cannot be used by strangers. */
const HEAD={'access-control-allow-origin':'*','access-control-allow-methods':'GET,POST,PUT,DELETE,OPTIONS','access-control-allow-headers':'authorization,content-type','access-control-max-age':'86400','cache-control':'no-store','content-type':'application/json'};
const out=(o,s=200)=>new Response(s===204?null:JSON.stringify(o),{status:s,headers:HEAD}),MAX=700000;
const sha=async t=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(t)))].map(b=>b.toString(16).padStart(2,'0')).join('');
const isId=s=>/^[0-9a-f]{32}$/.test(s),isToken=s=>/^[0-9a-f]{64}$/.test(s),isBody=s=>typeof s==='string'&&s.length>20&&s.length<=MAX&&/^[A-Za-z0-9+/=]+$/.test(s);
export default{async fetch(q,env){
 if(q.method==='OPTIONS')return out(null,204);
 try{const DB=env.DB,p=new URL(q.url).pathname.split('/').slice(1),now=Date.now();let j={};
  if(q.method==='POST'||q.method==='PUT'){if(+q.headers.get('content-length')>MAX+2000)return out({e:'big'},413);const t=await q.text();if(t.length>MAX+2000)return out({e:'big'},413);try{j=JSON.parse(t)}catch{return out({e:'bad'},400)}if(!j||!isBody(j.body))return out({e:'bad'},400)}
  if(q.method==='POST'&&p[0]==='new'&&p.length===1){
   if(!isId(j.id)||!isToken(j.token)||typeof j.invite!=='string'||j.invite.length>40)return out({e:'bad'},400);
   const inv=await sha(j.invite);if(!await DB.prepare('SELECT 1 FROM invites WHERE hash=?').bind(inv).first())return out({e:'invite'},403);
   const r=await DB.prepare('INSERT OR IGNORE INTO family (id,auth,inv,rev,body,at) VALUES (?,?,?,1,?,?)').bind(j.id,await sha(j.token),inv,j.body,now).run();
   return r.meta.changes?out({rev:1}):out({e:'taken'},409)}
  if(p[0]!=='f'||!isId(p[1]||''))return out({e:'none'},404);
  const id=p[1],token=(q.headers.get('authorization')||'').replace(/^Bearer /,''),f=isToken(token)&&await DB.prepare('SELECT auth,rev,body FROM family WHERE id=?').bind(id).first();
  /* a wrong code and a record that is gone look the same */
  if(!f||f.auth!==await sha(token))return out({e:'none'},404);
  if(q.method==='GET')return out(+new URL(q.url).searchParams.get('rev')===f.rev?{rev:f.rev}:{rev:f.rev,body:f.body});
  if(q.method==='PUT'&&p.length===2){
   const r=await DB.prepare('UPDATE family SET body=?,rev=rev+1,at=? WHERE id=? AND rev=?').bind(j.body,now,id,j.rev|0).run();if(r.meta.changes)return out({rev:(j.rev|0)+1});
   const n=await DB.prepare('SELECT rev,body FROM family WHERE id=?').bind(id).first();return n?out({e:'old',...n},409):out({e:'none'},404)}
  /* a new family code: the record moves to a new place, locked again, and the old code stops working */
  if(q.method==='POST'&&p[2]==='move'){if(!isId(j.id)||!isToken(j.token))return out({e:'bad'},400);
   const r=await DB.prepare('UPDATE family SET id=?,auth=?,body=?,rev=rev+1,at=? WHERE id=? AND rev=?').bind(j.id,await sha(j.token),j.body,now,id,j.rev|0).run();return r.meta.changes?out({rev:(j.rev|0)+1}):out({e:'old',rev:f.rev,body:f.body},409)}
  if(q.method==='DELETE'){await DB.prepare('DELETE FROM family WHERE id=?').bind(id).run();return out({ok:1})}
  return out({e:'none'},404)}
 catch{return out({e:'down'},500)}}};
