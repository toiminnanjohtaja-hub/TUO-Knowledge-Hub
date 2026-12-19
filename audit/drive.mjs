// Metadata only. No filenames, file IDs or resource keys may enter logs.
import assert from 'node:assert/strict';
const root='1SEF2-BdoH69qyV8FtQBjdjrWZJWuvBKM';
const folder='application/vnd.google-apps.folder';
const shortcut='application/vnd.google-apps.shortcut';
export async function scan(list){
 const queue=[root],seen=new Set(), files=new Map();
 let blocked=0, pages=0;
 while(queue.length){
 await Promise.all(queue.splice(0,5).map(async id=>{
  if(seen.has(id)) return;
  seen.add(id);
  let pageToken;
  do {
   if(++pages>900) throw Error('budget');
   const p=await list(id,pageToken);
   if(p.incompleteSearch||!Array.isArray(p.files))throw Error('incomplete');
   for(const f of p.files){
    if(!f.id||!f.mimeType)throw Error('invalid');
    if(f.trashed)continue;
    if(f.mimeType===shortcut){blocked++;continue}
    if(f.mimeType===folder){queue.push(f.id);continue}
    files.set(f.id,JSON.stringify([id,f.version,f.modifiedTime,f.mimeType,f.capabilities?.canDownload]));
   }
   pageToken=p.nextPageToken;
  }while(pageToken)
 }))
 }
 return {files,blocked,pages};
}
export function delta(old,current){
 const changed=[],added=[],removed=[];
 for(const [id,v] of current)if(!old.has(id))added.push(id);else if(old.get(id)!==v)changed.push(id);
 for(const id of old.keys())if(!current.has(id))removed.push(id);
 return {changed,added,removed};
}
async function check(){
 const doc={id:'a',mimeType:'application/pdf',version:'1'};
 const first=await scan(async(id,t)=>id===root?t?{files:[{id:'s',mimeType:shortcut}]}:{files:[{id:'sub',mimeType:folder}],nextPageToken:'2'}:{files:[doc,{...doc,id:'b'},{...doc,id:'c'}]});
 assert.equal(first.pages,3);assert.equal(first.blocked,1);
 const second=await scan(async()=>({files:[{...doc,version:'2'},{...doc,id:'b',capabilities:{canDownload:false}},{...doc,id:'d'}]}));
 assert.deepEqual(delta(first.files,second.files),{changed:['a','b'],added:['d'],removed:['c']});
 await assert.rejects(scan(async()=>({incompleteSearch:true,files:[]})));
 const moved=await scan(async()=>({files:[doc]}));
 assert.deepEqual(delta(first.files,moved.files),{changed:['a'],added:[],removed:['b','c']});
 const same=await scan(async()=>({files:[doc]}));
 assert.deepEqual(delta(moved.files,same.files),{changed:[],added:[],removed:[]});
 const cyclic=await scan(async()=>({files:[{id:root,mimeType:folder},{...doc,trashed:true}]}));
 assert.equal(cyclic.pages,1);
 assert.equal(cyclic.files.size,0);
 console.log('TEST RESULT passed move, unchanged, cycle and trash tests');
 console.log('Synthetic metadata checks passed. Publication disabled.');
}
let requests=0;
const keys=new Map();
async function list(id,pageToken){
 if(!/^[a-zA-Z0-9_-]+$/.test(id))throw Error();
 const params=new URLSearchParams({q:"'"+id+"' in parents and trashed=false",pageSize:'1000',supportsAllDrives:'true',includeItemsFromAllDrives:'true',fields:'nextPageToken,incompleteSearch,files(id,mimeType,version,modifiedTime,resourceKey,capabilities(canDownload))'});
 if(pageToken)params.set('pageToken',pageToken);
 const headers={'X-Goog-Api-Key':process.env.DRIVE_PUBLIC_KEY};
 if(keys.has(id))headers['X-Goog-Drive-Resource-Keys']=id+'/'+keys.get(id);
 for(let i=0;i<4;i++){
  if(++requests>1000)throw Error();
  await new Promise(resolve=>setTimeout(resolve,350));
  let r;
  try{r=await fetch('https://www.googleapis.com/drive/v3/files?'+params,{headers,redirect:'error',signal:AbortSignal.timeout(20000)})}catch{}
  if(r?.ok){
   const p=await r.json();
   for(const f of p.files||[])if(f.resourceKey)keys.set(f.id,f.resourceKey);
   return p;
  }
  if(r&&r.status!==429&&r.status<500){
   console.error('Drive HTTP '+r.status+' during inventory. Check API restrictions and public folder access.');
   throw Error();
  }
  await new Promise(resolve=>setTimeout(resolve,1000*2**i));
 }
 throw Error();
}
await check();
if(process.env.DRIVE_PUBLIC_KEY){
 try{
  const result=await scan(list);
  if(!result.files.size){console.error('No files visible.');throw Error()}
  if(process.env.GH_TOKEN){
   console.log('Checking previous snapshot');
   await (await import('../lib/inventory.mjs')).persist(result,delta);
  }
  console.log('Metadata traversal completed. Publication disabled.');
 }catch{console.error('Drive read incomplete. All publication blocked.');process.exitCode=1}
}else console.log('Drive NOT tested: missing DRIVE_PUBLIC_KEY. No publication.');
