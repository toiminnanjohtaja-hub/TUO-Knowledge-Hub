// Only check the magic bytes of one public PDF; never print or retain its data.
const base='https://www.googleapis.com/drive/v3/files';
const headers={'X-Goog-Api-Key':process.env.DRIVE_PUBLIC_KEY};
let budget=70;
async function request(url,h) {
 for(let i=0;i<4;i++){
  if(--budget<0)throw Error();
  let r;
  try { r=await fetch(url,{headers:h,redirect:'error',signal:AbortSignal.timeout(15000)}) } catch {}
  if(r?.ok)return r;
  if(r&&r.status<500&&r.status!==429){console.log('HTTP',r.status);throw Error()}
  await new Promise(resolve=>setTimeout(resolve,2**i*1000));
 }
 throw Error()
}
function forFile(f) {
 if(!/^[A-Za-z0-9_-]+$/.test(f.id))throw Error();
 return f.resourceKey?{...headers,'X-Goog-Drive-Resource-Keys':f.id+'/'+f.resourceKey}:headers;
}
try{
 const queue=[{id:'1SEF2-BdoH69qyV8FtQBjdjrWZJWuvBKM'}];
 let ok=false;
 for(const folder of queue){
  const h=forFile(folder);
  let pageToken;
  do{
   const p=new URLSearchParams({q:"'"+folder.id+"' in parents and trashed=false",fields:'nextPageToken,incompleteSearch,files(id,mimeType,resourceKey,capabilities(canDownload))',pageSize:'1000',supportsAllDrives:'true',includeItemsFromAllDrives:'true'});
   if(pageToken)p.set('pageToken',pageToken);
   const data=await (await request(base+'?'+p,h)).json();
   if(data.incompleteSearch)throw Error();
   const pdf=data.files.find(f=>f.mimeType==='application/pdf'&&f.capabilities?.canDownload!==false);
   if(pdf){
    const res=await request(base+'/'+pdf.id+'?alt=media&supportsAllDrives=true',{...forFile(pdf),Range:'bytes=0-4'});
    const reader=res.body.getReader();
    const first=await reader.read();
    await reader.cancel();
    if(Buffer.from(first.value).subarray(0,5).toString()!=='%PDF-')throw Error();
    console.log('TEST RESULT passed public PDF media header only');
    ok=true;break;
   }
   queue.push(...data.files.filter(f=>f.mimeType==='application/vnd.google-apps.folder'));
   pageToken=data.nextPageToken;
  }while(pageToken)
  if(ok)break;
 }
 if(!ok)throw Error();
}catch{console.error('Media check failed; publication blocked');process.exitCode=1}
