/* Scope: Microsoft native file picker in the approved Copilot tab. */
(async()=>{
 if(window===window.top||location.pathname.toLowerCase()!=='/_layouts/15/filepicker.aspx')return;
 let choice;
 try{choice=await chrome.runtime.sendMessage({kind:'picker-claim'});}catch{return;}
 if(typeof choice?.name!=='string'||!choice.name||choice.name.length>255)return;
 const selector='input[id="SearchBox2"],input[aria-label="SearchBox2"],input[type="search"],input[role="searchbox"]';
 for(let i=0;i<80;i++){
  const fields=[...document.querySelectorAll(selector)].filter(x=>x.getClientRects().length&&!x.disabled&&!x.readOnly);
  if(fields.length===1){
   const field=fields[0];
   if(field.value.trim()&&field.value!==choice.name)return;
   const setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value')?.set;
   if(!setter)return;
   field.focus();setter.call(field,choice.name);
   field.dispatchEvent(new Event('input',{bubbles:true}));
   field.dispatchEvent(new Event('change',{bubbles:true}));
   // Prepare the native search only. Never select a result based on name alone.
   return;
  }
  await new Promise(resolve=>setTimeout(resolve,250));
 }
})();
