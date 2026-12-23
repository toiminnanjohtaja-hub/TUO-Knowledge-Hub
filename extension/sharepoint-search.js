/* SharePoint metadata-only candidate search. No document text, credentials, or persistent storage. */
function sharePointTerms(question){
 if(typeof question!=='string'||question.length>2000)return [];
 const stop=new Set('mitä mikä miten kuinka on ovat ja tai sekä tästä tuon tuo sharepoint sharepointista sharepointissa sharepointiin sharepointin tiedosto tiedostot aineisto etsi hae kerro minulle voisitko mitä missä milloin mukaan'.split(' '));
 return [...new Set((question.normalize('NFKC').toLowerCase().match(/[\p{L}\p{N}-]{3,48}/gu)||[]).filter(x=>!stop.has(x)))].slice(0,8);
}
async function sharePointCandidates(question,config,fetcher=fetch){
 const terms=sharePointTerms(question);
 if(!terms.length)return [];
 const {origin,site}=getProbeConfig(config);
 const scope=origin+site;
 const url=new URL(scope+'/_api/search/query');
 url.searchParams.set('querytext',"'("+terms.map(w=>'"'+w+'"').join(' OR ')+") Path:\""+scope+"\" IsDocument:True'");
 url.searchParams.set('selectproperties',"'Title,Path,FileType'");
 url.searchParams.set('rowlimit','12');
 const res=await fetcher(url.href,{credentials:'include',cache:'no-store',redirect:'error',headers:{Accept:'application/json;odata=nometadata'},signal:AbortSignal.timeout(12000)});
 if(!res.ok||res.redirected||!res.headers.get('content-type')?.includes('json'))throw Error('Search unavailable');
 const reader=res.body?.getReader();if(!reader)throw Error('No response');
 let size=0,body='';const decoder=new TextDecoder('utf-8',{fatal:true});
 while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>262144){await reader.cancel();throw Error('Search response too large');}body+=decoder.decode(value,{stream:true});}body+=decoder.decode();
 const result=JSON.parse(body),rows=(result.d?.query||result)?.PrimaryQueryResult?.RelevantResults?.Table?.Rows;
 const out=[],seen=new Set();
 for(const row of (Array.isArray(rows)?rows:rows?.results||[])){
  const cells=Array.isArray(row?.Cells)?row.Cells:row?.Cells?.results||[];
  const p=Object.fromEntries(cells.filter(c=>c&&typeof c.Key==='string').map(c=>[c.Key,c.Value]));
  try{
   const u=new URL(p.Path);
   if(u.origin!==origin||!decodeURIComponent(u.pathname).toLowerCase().startsWith(site.toLowerCase()+'/')||u.username||u.password||u.search||u.hash||seen.has(u.href))continue;
   const title=String(p.Title||decodeURIComponent(u.pathname.split('/').pop())).slice(0,180);
   if(!title||/[\x00-\x1f<>]/.test(title))continue;
   seen.add(u.href);out.push({title,url:u.href});
  }catch{}
 }
 return out.slice(0,8);
}
