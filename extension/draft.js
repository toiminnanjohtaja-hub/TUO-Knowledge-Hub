function configuredAgentRoutes(){
 if(typeof tuoAgentRoutes!=='undefined')return tuoAgentRoutes;
 return (chrome.runtime.getManifest().content_scripts?.[0]?.matches||[]).filter(x=>/^https:\/\/copilot\.cloud\.microsoft\/chat\/agent\/T_[^/*?]+\*$/.test(x)).map(x=>x.slice(0,-1));
}
function routeAgentIndex(value){
 try{const u=new URL(value);if(u.origin!=='https://copilot.cloud.microsoft')return -1;return configuredAgentRoutes().indexOf(u.origin+u.pathname.split('/conversation/')[0]);}catch{return -1;}
}
const agents=['TUO Knowledge Test','HR & Employment Expert','IT & Digitalization Expert','Legal, Governance & Audit'];
const agentIndex=()=>routeAgentIndex(location.href);
const clean=s=>s.replace(/[\u200b\u200c]/g,'').trim();
const send=()=>document.querySelector('button[aria-label="L\u00e4het\u00e4"],button[aria-label="Send"],button[aria-label="L\u00e4het\u00e4 viesti"],button[data-testid="submit-button"]');
// A native cloud/file attachment is handled only by Copilot itself. Never copy
// the attachment or interfere with its sensitivity labels and policy checks.
function hasNativeAttachment(box){
 const selector='[role="toolbar"][aria-label="Liitteet"],[role="toolbar"][aria-label="Attachments"],button[aria-label^="Poista liite"],button[aria-label^="Remove attachment"]';
 for(let scope=box.parentElement,i=0;scope&&i<5&&scope!==document.body;i++,scope=scope.parentElement){
  if(scope.querySelector(selector))return true;
 }
 return false;
}
let busy=false;
function note(text){
 const n=document.createElement('div');
 n.setAttribute('role','status');n.textContent=text;
 n.style.cssText='position:fixed;top:12%;right:1rem;background:#fff3cd;color:#222;padding:1rem;z-index:2147483647';
 document.body.append(n);setTimeout(()=>n.remove(),8000);
}

// A metadata-only suggestion is never added to a Copilot prompt. The native
// picker is opened only by the user's click; Microsoft decides attachment rights.
let suggestionPanel=null, suggestionSequence=0;
function clearSuggestions(){suggestionSequence++;suggestionPanel?.remove();suggestionPanel=null;}
async function openNativePicker(stillValid){
 const btn=[...document.querySelectorAll('button')].find(x=>['Lisää ja hallitse lähteitä','Add and manage sources'].includes(x.getAttribute('aria-label'))&&x.getClientRects().length);
 if(!btn||!stillValid())return false;
 btn.click();
 for(let i=0;i<12;i++){
  if(!stillValid())return false;
  const item=[...document.querySelectorAll('[role="menuitem"],button')].find(x=>x.getClientRects().length&&['Liitä pilvitiedostoja','Attach cloud files'].includes((x.getAttribute('aria-label')||x.innerText||'').trim()));
  if(item&&!item.disabled&&item.getAttribute('aria-disabled')!=='true'){item.click();return true;}
  await new Promise(resolve=>setTimeout(resolve,100));
 }
 return false;
}
function showSharePointSuggestions(rows,box,q,url){
 clearSuggestions();
 if(!Array.isArray(rows))rows=[];
 const panel=document.createElement('section');suggestionPanel=panel;
 panel.setAttribute('aria-label','TUO SharePoint -lähde-ehdotukset');
 panel.style.cssText='position:fixed;right:1rem;bottom:7rem;max-width:min(420px,90vw);max-height:50vh;overflow:auto;background:white;color:#222;border:1px solid #999;border-radius:8px;padding:12px;z-index:2147483647;box-shadow:0 4px 16px #0003';
 const title=document.createElement('strong');title.textContent='SharePoint – ehdotetut tiedostot';panel.append(title);
 const desc=document.createElement('p');desc.textContent='Lähde-ehdotukset, ei vielä sisältöä. Valitse ehdotus: täsmällinen tiedosto pyritään liittämään Microsoftin omassa valitsimessa. Jos tunnistus ei onnistu, valitse tiedosto käsin. Viestiä ei lähetetä automaattisesti.';panel.append(desc);
 if(!rows.length){const empty=document.createElement('p');empty.textContent='Ei osumia tai hakuyhteys ei ole käytettävissä. Voit jatkaa ilman SharePointia.';panel.append(empty);}
 for(const row of rows){
  if(typeof row.title!=='string'||typeof row.url!=='string')continue;
  const line=document.createElement('div'), label=document.createElement('span');label.textContent=row.title+' ';line.append(label);
  let safe;try{safe=new URL(row.url);if(safe.protocol!=='https:'||!/^[-a-z0-9]+\.sharepoint\.com$/i.test(safe.hostname)||safe.username||safe.password)continue;}catch{continue;}
  const a=document.createElement('a');a.textContent='Avaa';a.href=safe.href;a.target='_blank';a.rel='noopener noreferrer';line.append(a);
  const pick=document.createElement('button');pick.type='button';pick.textContent='Liitä Copilotissa';pick.addEventListener('click',async e=>{
   if(!e.isTrusted||location.href!==url||!box.isConnected||clean(box.innerText)!==q)return clearSuggestions();
   let armed=false;try{armed=await chrome.runtime.sendMessage({kind:'picker-arm',url:safe.href});}catch{}
   let copied=false;try{await navigator.clipboard.writeText(decodeURIComponent(safe.pathname.split('/').pop()));copied=true;}catch{}
   const valid=()=>agentIndex()>=0&&location.href===url&&box.isConnected&&clean(box.innerText)===q;
   const opened=await openNativePicker(valid);
   if(!valid())return clearSuggestions();
   note((copied?'Tiedoston nimi kopioitu. ':'')+(opened?(armed?'Tarkista liite tai täydennä valinta Microsoftin valitsimessa.':'Hae ja valitse tiedosto Microsoftin valitsimessa.'):'Valitse Liitä pilvitiedostoja, hae tiedoston nimi ja valitse tiedosto.'));
  });line.append(pick);panel.append(line);
 }
 const proceed=document.createElement('button');proceed.type='button';proceed.textContent='Jatka ilman SharePointia';proceed.addEventListener('click',e=>{if(!e.isTrusted||location.href!==url||!box.isConnected||clean(box.innerText)!==q)return clearSuggestions();clearSuggestions();const b=send();if(b&&!b.disabled)b.click();});panel.append(proceed);
 const close=document.createElement('button');close.type='button';close.textContent='Sulje';close.addEventListener('click',clearSuggestions);panel.append(close);
 document.body.append(panel);
}
async function suggestSharePoint(box,q,url){
 const sequence=++suggestionSequence;
 try{
  const rows=await chrome.runtime.sendMessage({kind:'sharepoint-candidates',question:q});
  if(sequence!==suggestionSequence||location.href!==url||!box.isConnected||clean(box.innerText)!==q)return;
  showSharePointSuggestions(rows,box,q,url);
 }catch{if(sequence===suggestionSequence&&location.href===url&&box.isConnected&&clean(box.innerText)===q)showSharePointSuggestions([],box,q,url);}
}
function wantsSharePoint(q){return /\bsharepoint(?:ista|issa|iin|in)?\b/i.test(q)&&!/\bkuparipilv/i.test(q);}

async function intercept(e){
 const idx=agentIndex();
 if(!agents[idx]||!e.isTrusted||e.defaultPrevented)return;
 const box=document.querySelector('[contenteditable="true"][aria-label*="'+agents[idx]+'"]');
 if(box&&hasNativeAttachment(box))clearSuggestions();
 if(!box||hasNativeAttachment(box))return;
 if(e.type==='keydown'){
  if(e.key!=='Enter'||e.shiftKey||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||!box.contains(e.target))return;
 }else if(!send()?.contains(e.target))return;
 const q=clean(box.innerText);

 if(!q||q.includes('TUO | Tarkistettu')||q.includes('TUO-haku ei l\u00f6yt\u00e4nyt'))return;
 e.preventDefault();e.stopImmediatePropagation();
 if(busy)return;
 if(wantsSharePoint(q)){await suggestSharePoint(box,q,location.href);return;}
 busy=true;
 const url=location.href;
 try{
  const result=await chrome.runtime.sendMessage({question:q.replace(/^TUO\?\s+/i,'')});
  if(location.href!==url||!box.isConnected||hasNativeAttachment(box)||clean(box.innerText)!==q||!document.hasFocus())return;
  if(result==null&&idx===0)throw Error();
  if(result==null)note('TUO-haku ei vastannut. Normaalit agenttil\u00e4hteet k\u00e4yt\u00f6ss\u00e4.');
  if(!result&&idx!==0&&!/^TUO\?\s/i.test(q)){
   await new Promise(resolve=>setTimeout(resolve,400));
   if(location.href!==url||!box.isConnected||hasNativeAttachment(box)||clean(box.innerText)!==q||!document.hasFocus())return;
   const b=send();
   if(b&&!b.disabled)b.click();else note('Ei TUO-osumia. Tarkista luonnos.');
   return;
  }
  const context=result?result.replace(/Kysymys:\s*$/,''):'TUO-haku ei l\u00f6yt\u00e4nyt osumia tarkistetuista otteista. Kerro t\u00e4st\u00e4 rajauksesta.';
  box.focus();
  const nodes=[...box.querySelectorAll('[data-lexical-text]')].filter(n=>!n.closest('[aria-hidden=true]')&&n.lastChild?.nodeType===3);
  const end=nodes.at(-1)?.lastChild;
  if(!end)throw Error();
  const range=document.createRange();range.setStart(end,end.length);range.collapse(true);
  const sel=getSelection();sel.removeAllRanges();sel.addRange(range);
  const suffix=' | '+context.trim();
  await new Promise(resolve=>requestAnimationFrame(resolve));
  if(location.href!==url||!document.hasFocus()||!box.isConnected||hasNativeAttachment(box)||clean(box.innerText)!==q||!box.contains(sel.anchorNode))return;
  if(!document.execCommand('insertText',false,suffix))throw Error();
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  if(location.href!==url||!box.isConnected||hasNativeAttachment(box)||!document.hasFocus()||clean(box.innerText)!==clean(q+suffix))return note('Tarkista luonnos ennen l\u00e4hett\u00e4mist\u00e4.');
  let button;
  for(let i=0;i<30;i++){
   await new Promise(resolve=>setTimeout(resolve,100));
   if(location.href!==url||!box.isConnected||hasNativeAttachment(box)||!document.hasFocus()||clean(box.innerText)!==clean(q+suffix))return;
   button=send();
   if(i>=3&&button&&!button.disabled&&button.getClientRects().length)break;
  }
  if(!button||button.disabled||!button.getClientRects().length)return note('Otteet lis\u00e4tty. Tarkista luonnos ja l\u00e4het\u00e4.');
  button.click();
 }catch{note('TUO-haku ep\u00e4onnistui. Viesti\u00e4 ei l\u00e4hetetty.')}
 finally{busy=false}
}
for(const type of ['keydown','click'])window.addEventListener(type,intercept,true);
window.addEventListener('input',e=>{if(suggestionPanel&&!suggestionPanel.contains(e.target))clearSuggestions();},true);
window.addEventListener('popstate',clearSuggestions);
// SPA navigation can change URL without loading a new document.
let lastRoute=location.href;
setInterval(()=>{if(location.href!==lastRoute){lastRoute=location.href;clearSuggestions();}},500);
