import {createHash} from 'node:crypto';
// Verify a bounded public PDF stream against Drive metadata. Never store or log content.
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
   const p=new URLSearchParams({q:"'"+folder.id+"' in parents and trashed=false",fields:'nextPageToken,incompleteSearch,files(id,size,md5Checksum,mimeType,resourceKey,capabilities(canDownload))',pageSize:'1000',supportsAllDrives:'true',includeItemsFromAllDrives:'true'});
   if(pageToken)p.set('pageToken',pageToken);
   const data=await (await request(base+'?'+p,h)).json();
   if(data.incompleteSearch)throw Error();
   const pdf=data.files.find(f=>f.mimeType==='application/pdf'&&f.capabilities?.canDownload===true&&+f.size>0&&+f.size<=4000000&&f.md5Checksum);
   if(pdf){
    const res=await request(base+'/'+pdf.id+'?alt=media&supportsAllDrives=true',forFile(pdf));
    const hash=createHash('md5');
    let bytes=0;
    for await(const part of res.body){
     if(!bytes&&Buffer.from(part).subarray(0,5).toString()!=='%PDF-')throw Error();
     bytes+=part.length;
     if(bytes>+pdf.size)throw Error();
     hash.update(part);
    }
    if(bytes!==+pdf.size||hash.digest('hex')!==pdf.md5Checksum)throw Error();
    console.log('TEST RESULT passed full public PDF stream, length and Drive checksum');
    ok=true;break;
   }
   queue.push(...data.files.filter(f=>f.mimeType==='application/vnd.google-apps.folder'));
   pageToken=data.nextPageToken;
  }while(pageToken)
  if(ok)break;
 }
 if(!ok)throw Error();
}catch{console.error('Media check failed; publication blocked');process.exitCode=1}
