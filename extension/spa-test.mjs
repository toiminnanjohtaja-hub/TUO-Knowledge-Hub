import vm from 'node:vm';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const origin='https://copilot.cloud.microsoft';
const routes=Array.from({length:4},(_,i)=>origin+'/chat/agent/T_fixture'+i);
const manifest={content_scripts:[{matches:[origin+'/*']}]};
let listener, clicks=0, menuClicks=0;
const button={getAttribute:k=>k==='aria-label'?'Add and manage sources':null,getClientRects:()=>[1],click:()=>clicks++};
const item={getAttribute:k=>k==='aria-label'?'Attach cloud files':null,getClientRects:()=>[1],click:()=>menuClicks++};
const sandbox={URL,tuoAgentRoutes:routes,location:{href:origin+'/'},chrome:{runtime:{id:'fixture',getManifest:()=>manifest,onMessage:{addListener:x=>listener=x}}},window:{addEventListener(){}},setInterval(){},setTimeout,document:{querySelectorAll:s=>s==='button'?[button]:[item]}};
vm.createContext(sandbox);
vm.runInContext(readFileSync('extension/draft.js','utf8'),sandbox);
assert.equal(vm.runInContext('agentIndex()',sandbox),-1);
for(let i=0;i<4;i++){sandbox.location.href=routes[i]+'/conversation/abc?x=1';assert.equal(vm.runInContext('agentIndex()',sandbox),i);}
for(const u of [origin+'/chat/agent/T_other',routes[0]+'extra','https://other.example'+new URL(routes[0]).pathname]){sandbox.location.href=u;assert.equal(vm.runInContext('agentIndex()',sandbox),-1);}
assert.equal(await vm.runInContext('openNativePicker(()=>true)',sandbox),true);
assert.equal(clicks,1);assert.equal(menuClicks,1);
assert.equal(await vm.runInContext('openNativePicker(()=>false)',sandbox),false);
assert.equal(clicks,1);assert.equal(menuClicks,1);
let currentTab=origin+'/';
const worker={URL,tuoAgentRoutes:routes,chrome:{...sandbox.chrome,tabs:{get:async()=>({url:currentTab})}},sharePointPilotConfig:{},sharePointCandidates:async()=>['fixture']};
vm.createContext(worker);
vm.runInContext(readFileSync('extension/source.js','utf8'),worker);
const msg={kind:'sharepoint-candidates',question:'synthetic test'};
const sender={id:'fixture',url:origin+'/',frameId:0,tab:{id:123}};
for(const u of [origin+'/',origin+'/chat/agent/T_other',routes[0]+'extra']){
 currentTab=u; await new Promise(resolve=>assert.equal(listener(msg,sender,v=>{assert.equal(v,null);resolve()}),true));
}
assert.equal(listener(msg,{...sender,frameId:1},()=>assert.fail()),false);
assert.equal(listener(msg,{...sender,url:'https://other.example'},()=>assert.fail()),false);
for(const u of routes){currentTab=u+'/conversation/abc';await new Promise(resolve=>assert.equal(listener(msg,sender,v=>{assert.equal(v[0],'fixture');resolve()}),true));}

console.log('PASS: SPA navigation to all four agents, exact routes, native picker menu selection and worker rejection outside approved routes');
