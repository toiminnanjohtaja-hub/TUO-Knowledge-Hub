const matches=chrome.runtime.getManifest().content_scripts[0].matches.map(x=>x.slice(0,-1));
const agents=['TUO Knowledge Test','HR & Employment Expert','IT & Digitalization Expert','Legal, Governance & Audit'];
const agentIndex=()=>matches.indexOf(location.origin+location.pathname.split('/conversation/')[0]);
const clean=s=>s.replace(/[\u200b\u200c]/g,'').trim();
const send=()=>document.querySelector('button[aria-label="Lähetä"],button[aria-label="Send"],button[aria-label="Lähetä viesti"],button[data-testid="submit-button"]');
let busy=false;
function note(text){
 const n=document.createElement('div');
 n.setAttribute('role','status');n.textContent=text;
 n.style.cssText='position:fixed;top:12%;right:1rem;background:#fff3cd;color:#222;padding:1rem;z-index:2147483647';
 document.body.append(n);setTimeout(()=>n.remove(),8000);
}
async function intercept(e){
 const idx=agentIndex();
 if(!agents[idx]||!e.isTrusted||e.defaultPrevented)return;
 const box=document.querySelector('[contenteditable="true"][aria-label*="'+agents[idx]+'"]');
 if(!box)return;
 if(e.type==='keydown'){
  if(e.key!=='Enter'||e.shiftKey||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||!box.contains(e.target))return;
 }else if(!send()?.contains(e.target))return;
 const q=clean(box.innerText);

 if(!q||q.includes('TUO | Tarkistettu')||q.includes('TUO-haku ei löytänyt'))return;
 e.preventDefault();e.stopImmediatePropagation();
 if(busy)return;
 busy=true;
 const url=location.href;
 try{
  const result=await chrome.runtime.sendMessage({question:q.replace(/^TUO\?\s+/i,'')});
  if(location.href!==url||!box.isConnected||clean(box.innerText)!==q||!document.hasFocus())return;
  if(result==null&&idx===0)throw Error();
  if(result==null)note('TUO-haku ei vastannut. Normaalit agenttilähteet käytössä.');
  if(!result&&idx!==0&&!/^TUO\?\s/i.test(q)){
   await new Promise(resolve=>setTimeout(resolve,400));
   if(location.href!==url||!box.isConnected||clean(box.innerText)!==q||!document.hasFocus())return;
   const b=send();
   if(b&&!b.disabled)b.click();else note('Ei TUO-osumia. Tarkista luonnos.');
   return;
  }
  const context=result?result.replace(/Kysymys:\s*$/,''):'TUO-haku ei löytänyt osumia tarkistetuista otteista. Kerro tästä rajauksesta.';
  box.focus();
  const nodes=[...box.querySelectorAll('[data-lexical-text]')].filter(n=>!n.closest('[aria-hidden=true]')&&n.lastChild?.nodeType===3);
  const end=nodes.at(-1)?.lastChild;
  if(!end)throw Error();
  const range=document.createRange();range.setStart(end,end.length);range.collapse(true);
  const sel=getSelection();sel.removeAllRanges();sel.addRange(range);
  const suffix=' | '+context.trim();
  await new Promise(resolve=>requestAnimationFrame(resolve));
  if(location.href!==url||!document.hasFocus()||!box.isConnected||clean(box.innerText)!==q||!box.contains(sel.anchorNode))return;
  if(!document.execCommand('insertText',false,suffix))throw Error();
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  if(location.href!==url||!box.isConnected||!document.hasFocus()||clean(box.innerText)!==clean(q+suffix))return note('Tarkista luonnos ennen lähettämistä.');
  let button;
  for(let i=0;i<30;i++){
   await new Promise(resolve=>setTimeout(resolve,100));
   if(location.href!==url||!box.isConnected||!document.hasFocus()||clean(box.innerText)!==clean(q+suffix))return;
   button=send();
   if(i>=3&&button&&!button.disabled&&button.getClientRects().length)break;
  }
  if(!button||button.disabled||!button.getClientRects().length)return note('Otteet lisätty. Tarkista luonnos ja lähetä.');
  button.click();
 }catch{note('TUO-haku epäonnistui. Viestiä ei lähetetty.')}
 finally{busy=false}
}
for(const type of ['keydown','click'])window.addEventListener(type,intercept,true);