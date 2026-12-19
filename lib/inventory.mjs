// Store only opaque tags. Never upload Drive identifiers, names, text or keys.
import {createHmac} from 'node:crypto';
import {writeFileSync,appendFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
const name='tuo-inventory-v1';
async function previous(){
 const base='https://api.github.com/repos/'+process.env.GITHUB_REPOSITORY+'/actions/';
 const headers={Authorization:'Bearer '+process.env.GH_TOKEN,Accept:'application/vnd.github+json'};
 const r=await fetch(base+'artifacts?name='+name+'&per_page=50',{headers,redirect:'error',signal:AbortSignal.timeout(20000)});
 assert(r.ok);
 const {artifacts}=await r.json();
 const item=artifacts.filter(x=>!x.expired&&x.name===name&&x.workflow_run?.head_branch==='main'&&x.workflow_run.head_repository_id===Number(process.env.GITHUB_REPOSITORY_ID)).sort((a,b)=>b.id-a.id)[0];
 if(!item)return null;
 assert(item.size_in_bytes<2000000);
 const link=await fetch(base+'artifacts/'+item.id+'/zip',{headers,redirect:'manual',signal:AbortSignal.timeout(20000)});
 assert(link.status===302);
 const url=new URL(link.headers.get('location'));
 assert(url.protocol==='https:');
 const zip=await fetch(url,{signal:AbortSignal.timeout(30000)});
 assert(zip.ok);
 const archive=process.env.RUNNER_TEMP+'/prior.zip';
 writeFileSync(archive,Buffer.from(await zip.arrayBuffer()),{flag:'wx'});
 const raw=execFileSync('unzip',['-p',archive,'inventory.json'],{maxBuffer:4000000,env:{PATH:'/usr/bin:/bin'},stdio:['pipe','pipe','ignore']});
 return JSON.parse(raw);
}
export function compare(files,old,secret,delta){
 const tag=v=>createHmac('sha256',secret).update(v).digest('hex');
 const rows=[...files].map(([id,v])=>[tag('id:'+id),tag('data:'+id+':'+v)]).sort();
 const sign=x=>tag('snapshot:'+JSON.stringify(x));
 const state={rows,signature:sign(rows)};
 if(old===null)return {state,summary:'baseline created'};
 if(!Array.isArray(old.rows)||old.signature!==sign(old.rows))throw Error('invalid snapshot');
 const d=delta(new Map(old.rows),new Map(rows));
 return {state,summary:'added='+d.added.length+' changed='+d.changed.length+' no-longer-visible='+d.removed.length};
}
export async function persist(result,delta){
 const a=compare(new Map([['a','1'],['b','2']]),null,'test',delta);
 const b=compare(new Map([['a','2'],['c','1']]),JSON.parse(JSON.stringify(a.state)),'test',delta);
 assert.equal(b.summary,'added=1 changed=1 no-longer-visible=1');
 assert.throws(()=>compare(new Map(),{...a.state,rows:[]},'test',delta));
 const {state,summary}=compare(result.files,await previous(),process.env.DRIVE_PUBLIC_KEY,delta);
 writeFileSync('inventory.json',JSON.stringify(state),{flag:'wx',mode:0o600});
 const line='Inventory: '+summary+'; skipped shortcuts='+result.blocked+'; files='+result.files.size+'; pages='+result.pages;
 console.log(line);
 appendFileSync(process.env.GITHUB_STEP_SUMMARY,line+'\n');
}
