const target=chrome.runtime.getManifest().content_scripts[0].matches[0].slice(0,-1);
const eligible=()=>location.origin+location.pathname===target;
const field=()=>document.querySelector('[contenteditable="true"][aria-label*="TUO Knowledge Test"]');
let attempted=false;
function warn(){
  const note=document.createElement('p');
  note.textContent='TUOn lähdeotetta ei voitu varmistaa. Päivitä sivu ja tarkista lähde.';
  note.style.cssText='position:fixed;top:10%;right:1rem;background:#fff3cd;color:#222;padding:1rem;z-index:2147483647';
  document.body.append(note);
  setTimeout(()=>note.remove(),12000);
}
setInterval(async()=>{
  if(!eligible()){attempted=false;return}
  const input=field();
  if(attempted||!input||!input.getClientRects().length||!document.hasFocus())return;
  attempted=true;
  if(input.innerText.replace(/[\u200b\u200c]/g,'').trim())return;
  try{
    const text=await chrome.runtime.sendMessage('test');
    if(!eligible()||field()!==input||input.innerText.replace(/[\u200b\u200c]/g,'').trim())return;
    if(!text||!document.hasFocus())return warn();
    input.focus();
    if(!document.execCommand('insertText',false,text))warn();
  }catch{warn()}
},800);
