/* Local-only native picker assistance; no direct API calls or message submission. */
function pickerPath(value){
 try{const u=new URL(value);if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash)return null;
 return u.origin+decodeURIComponent(u.pathname).replace(/\/$/,'');
 }catch{return null;}
}
function pickerRowMatches(row,choice){
 const target=pickerPath(choice.url);
 if(!target||!target.endsWith('/'+choice.name))return false;
 const folder=target.slice(0,-choice.name.length-1);
 const dot=choice.name.lastIndexOf('.');
 if(dot<1)return false;
 const stem=choice.name.slice(0,dot),ext=choice.name.slice(dot+1).toLowerCase();
 const links=[...row.querySelectorAll('a,[role="link"]')];
 const exact=links.filter(a=>[choice.name,stem].includes((a.textContent||'').trim()));
 // A filename without extension is accepted only with the native filetype icon.
 const full=exact.some(a=>(a.textContent||'').trim()===choice.name);
 const icon=[...row.querySelectorAll('img,[role="img"]')].some(x=>(x.getAttribute('alt')||x.getAttribute('aria-label')||'').trim().toLowerCase()===ext);
 if(exact.length!==1||(!full&&!icon))return false;
 // Microsoft exposes the full parent URL on the breadcrumb's title.
 return [...row.querySelectorAll('[title],[aria-label],a[href]')].some(x=>['title','aria-label','href'].some(a=>pickerPath(x.getAttribute(a))===folder));
}
(async()=>{
 if(window===window.top||location.pathname.toLowerCase()!=='/_layouts/15/filepicker.aspx')return;
 let choice;
 try{choice=await chrome.runtime.sendMessage({kind:'picker-claim'});}catch{return;}
 if(typeof choice?.name!=='string'||!choice.name||choice.name.length>255||!pickerPath(choice.url))return;
 const visible=x=>x.getClientRects().length&&!x.disabled&&x.getAttribute('aria-disabled')!=='true';
 const selector='input[id="SearchBox2"],input[aria-label="SearchBox2"],input[type="search"],input[role="searchbox"]';
 let field;
 for(let i=0;i<80;i++){
  const fields=[...document.querySelectorAll(selector)].filter(x=>visible(x)&&!x.readOnly);
  if(fields.length===1){field=fields[0];break;}
  await new Promise(resolve=>setTimeout(resolve,250));
 }
 if(!field||field.value.trim()&&field.value!==choice.name)return;
 const setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value')?.set;
 if(!setter)return;
 field.focus();setter.call(field,choice.name);
 field.dispatchEvent(new Event('input',{bubbles:true}));
 field.dispatchEvent(new Event('change',{bubbles:true}));
 // Trigger the native UI search. If the application does not accept a
 // synthetic key, retain the prefilled field; do not navigate or use private APIs.
 field.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true,cancelable:true}));
 field.dispatchEvent(new KeyboardEvent('keyup',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true}));
 const start=Date.now();
 for(let i=0;i<48;i++){
  await new Promise(resolve=>setTimeout(resolve,250));
  if(Date.now()-start>12000||!field.isConnected||field.value!==choice.name)return;
  // Do not touch the recent-file view or any non-search table.
  if(![...document.querySelectorAll('h2,[role="heading"]')].some(x=>['Hakutulokset','Search results'].includes((x.textContent||'').trim())))continue;
  const rows=[...document.querySelectorAll('[role="row"],tr')].filter(visible);
  const hits=rows.filter(row=>pickerRowMatches(row,choice));
  if(hits.length!==1)continue;
  const selected=rows.filter(r=>r.getAttribute('aria-selected')==='true'||r.querySelector('[role="checkbox"][aria-checked="true"],input[type="checkbox"]:checked'));
  if(selected.length)return;
  const row=hits[0],checks=[...row.querySelectorAll('[role="checkbox"],input[type="checkbox"]')].filter(x=>['Valitse rivi','Select row'].includes(x.getAttribute('aria-label')));
  if(checks.length!==1)return;
  // User's explicit click on the exact candidate authorizes only this one
  // native selection. Never use document text or automatically send a prompt.
  checks[0].click();
  await new Promise(resolve=>setTimeout(resolve,250));
  if(!row.isConnected||!pickerRowMatches(row,choice))return;
  const current=[...document.querySelectorAll('[role="row"],tr')].filter(r=>r.getAttribute('aria-selected')==='true'||r.querySelector('[role="checkbox"][aria-checked="true"],input[type="checkbox"]:checked'));
  if(current.length!==1||current[0]!==row)return;
  const buttons=[...document.querySelectorAll('button')].filter(x=>visible(x)&&['Valitse','Select'].includes((x.textContent||'').trim()));
  if(buttons.length===1)buttons[0].click();
  return;
 }
})();
