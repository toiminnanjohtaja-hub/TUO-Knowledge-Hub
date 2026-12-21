const matches=chrome.runtime.getManifest().content_scripts[0].matches.map(x=>x.slice(0,-1));
const agents=['TUO Knowledge Test','HR & Employment Expert','IT & Digitalization Expert','Legal, Governance & Audit'];
const agentIndex=()=>matches.indexOf(location.origin+location.pathname.split('/conversation/')[0]);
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
async function intercept(e){
 const idx=agentIndex();
 if(!agents[idx]||!e.isTrusted||e.defaultPrevented)return;
 const box=document.querySelector('[contenteditable="true"][aria-label*="'+agents[idx]+'"]');
 if(!box||hasNativeAttachment(box))return;
 if(e.type==='keydown'){
  if(e.key!=='Enter'||e.shiftKey||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||!box.contains(e.target))return;
 }else if(!send()?.contains(e.target))return;
 const q=clean(box.innerText);

 if(!q||q.includes('TUO | Tarkistettu')||q.includes('TUO-haku ei l\u00f6yt\u00e4nyt'))return;
 e.preventDefault();e.stopImmediatePropagation();
 if(busy)return;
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