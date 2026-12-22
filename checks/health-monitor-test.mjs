import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const now=1800000000;
const good={checked:now,inventory:1668,indexed:695,content:303,counts:{}};
let state=good, status=200;
const props=new Map();
const context=vm.createContext({
  Date:{now:()=>now*1000},
  PropertiesService:{getScriptProperties:()=>({
    getProperty:k=>props.get(k)||null,setProperty:(k,v)=>props.set(k,v),deleteProperty:k=>props.delete(k)
  })},
  UrlFetchApp:{fetch:()=>({getResponseCode:()=>status,getContentText:()=>JSON.stringify(state)})}
});
vm.runInContext(fs.readFileSync('recovery/health-monitor.gs','utf8'),context);
const check=()=>vm.runInContext('checkHealth()',context);
assert.equal(check(),'OK');
state={...good,counts:{'http-403-insufficientFilePermissions':1}};
assert.equal(check(),'OK');
state={...good,blocked:true};
assert.equal(check(),'Degraded; 1 consecutive checks.');
assert.throws(check,/TUO Knowledge Hub/);
assert.equal(check(),'Degraded; 3 consecutive checks.');
state=good;assert.equal(check(),'OK');
assert.equal(props.has('alerted'),false);
state={...good,checked:now-36001};
assert.equal(check(),'Degraded; 1 consecutive checks.');
assert.throws(check,/liian vanha/);
state=good;assert.equal(check(),'OK');
state={...good,content:200};
assert.equal(check(),'Degraded; 1 consecutive checks.');
assert.throws(check,/kattavuus/);
state={...good,inventory:1000,content:200};
assert.equal(check(),'OK');
status=503;assert.equal(check(),'Degraded; 1 consecutive checks.');
assert.throws(check,/terveystilaa/);
console.log('PASS monitor: healthy, expected denial, blocked, deduplicated alert, recovery, stale, coverage loss, permitted inventory reduction, HTTP failure');

const healthIssue=(s,b)=>{context.stallState=s;context.stallBaseline=b;return vm.runInContext('healthIssue(stallState, Date.now()/1000, stallBaseline)',context);};
assert.match(healthIssue({...good,pending_content:500,counts:{deferred:500}},{inventory:1668,content:303,progressAt:now-73*3600}),/72 tuntiin/);
assert.equal(healthIssue({...good,content:304,pending_content:500,counts:{deferred:500}},{inventory:1668,content:303,progressAt:now-73*3600}),'');
assert.equal(healthIssue({...good,pending_content:500,counts:{deferred:0}},{inventory:1668,content:303,progressAt:now-73*3600}),'');
console.log('PASS stalled due queue detection and no false alert for increasing coverage or deferred holds');
