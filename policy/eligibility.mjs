// Synthetic policy checks only. An external reviewer must establish every approval.
// Drive fields and document text are never accepted as approval records.
import assert from 'node:assert/strict';
function date(s){
 if(typeof s!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(s))throw Error('unknown date');
 const d=new Date(s+'T00:00:00Z');
 if(!Number.isFinite(+d)||d.toISOString().slice(0,10)!==s)throw Error('invalid date');
 return s;
}
export function plan(snapshot,approvals,day){
 date(day);
 if(!snapshot.complete)throw Error('incomplete');
 const pages=new Map();
 for(const file of snapshot.files){
  const a=approvals.get(file.id);
  if(!a||!file.revision||a.revision!==file.revision||!file.digest||a.digest!==file.digest)continue;
  if(file.anonymousRead!==true||file.downloadable!==true||file.extractionVerified!==true)continue;
  if(a.republication!==true||a.noPersonalData!==true||a.noConfidentialData!==true||a.status!=='approved')continue;
  if(!/^[a-z0-9-]{1,60}$/.test(a.slug||''))throw Error('invalid slug');
  if(date(a.approved)>day||date(a.effective)>day||day>=date(a.reviewBy))continue;
  if(a.expiresExclusive!==null&&date(a.expiresExclusive)<=day)continue;
  if(pages.has(a.slug))throw Error('overlapping versions');
  pages.set(a.slug,file.id);
 }
 return pages;
}
const old={id:'prior',revision:'2',digest:'example-a',anonymousRead:true,downloadable:true,extractionVerified:true};
const next={...old,id:'next',digest:'example-b'};
const approval={revision:'2',digest:'example-a',slug:'example',approved:'2026-10-01',effective:'2026-11-01',reviewBy:'2027-05-01',expiresExclusive:'2027-01-01',republication:true,noPersonalData:true,noConfidentialData:true,status:'approved'};
const future={...approval,digest:'example-b',effective:'2027-01-01',expiresExclusive:null};
const run=(files=[old,next],day='2027-01-01',extra={})=>plan({complete:true,files},new Map([['prior',approval],['next',{...future,...extra}]]),day);
assert.equal(run(undefined,'2026-12-31').get('example'),'prior');
assert.equal(run().get('example'),'next');
assert.equal(run([]).size,0);
for(const patch of [{anonymousRead:false},{downloadable:false},{revision:'3'},{digest:'different'},{extractionVerified:false}])assert.equal(run([{...next,...patch}]).size,0);
for(const patch of [{republication:false},{noPersonalData:false},{noConfidentialData:false},{status:'draft'}])assert.equal(run(undefined,undefined,patch).size,0);
assert.throws(()=>run(undefined,undefined,{effective:'2026-02-31'}));
assert.throws(()=>run(undefined,'2026-12-31',{effective:'2026-12-01'}));
assert.throws(()=>plan({complete:false},new Map(),'2027-01-01'));
assert.equal(run(undefined,'2027-05-01').size,0);
console.log('TEST RESULT 16 synthetic publication and date assertions passed. No publication.');
