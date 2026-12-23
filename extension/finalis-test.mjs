import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {webcrypto} from 'node:crypto';
import {deflateSync} from 'node:zlib';
import assert from 'node:assert/strict';
const crypto=webcrypto;
const pair=await crypto.subtle.generateKey({name:'RSA-OAEP',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'},true,['encrypt','decrypt']);
const localSearchKey=await crypto.subtle.exportKey('jwk',pair.privateKey);
const key=await crypto.subtle.generateKey({name:'AES-GCM',length:256},true,['encrypt','decrypt']);
const b64=x=>Buffer.from(x).toString('base64');
const wrap=b64(await crypto.subtle.encrypt({name:'RSA-OAEP'},pair.publicKey,await crypto.subtle.exportKey('raw',key)));
async function seal(value,aad){
 const iv=crypto.getRandomValues(new Uint8Array(12));
 return [wrap,b64(iv),b64(await crypto.subtle.encrypt({name:'AES-GCM',iv,additionalData:new TextEncoder().encode(aad)},key,deflateSync(JSON.stringify(value))))];
}
const stamp=Math.floor(Date.now()/1000),records={},sealedRecords={};
const doc={title:'Testi',source:'https://drive.google.com/file/d/testapproved0000/view',revision:'1',passages:[{page:1,text:'Erillinen hyväksytty lähde.'}]};
const context={chrome:{runtime:{onMessage:{addListener(){}}}},crypto,TextEncoder,Uint8Array,atob,Blob,Response,DecompressionStream,localSearchKey,AbortSignal,fetch:async(url)=>Response.json(url.endsWith('bank.json')?{checked:stamp,documents:[doc]}:{checked:stamp,terms,records,sealedRecords})};
const {build,queryTerms,selectPassages,vocabulary:terms}=vm.runInNewContext(readFileSync('extension/source.js','utf8')+'\n;({build,queryTerms,selectPassages,vocabulary})',context);
const keys=[];
for(let i=0;i<100;i++){
 const w='koe'+String.fromCharCode(97+Math.floor(i/26))+String.fromCharCode(97+i%26)+'seloste';
 keys.push(w);
 const p={title:'Keinotekoinen '+w,pages:{'1':['Ohjekohta '+w+' kertoo tuloksen '+i+'.']}};
 const chosen=selectPassages(p,queryTerms(w),{});
 assert.equal(chosen[0].page,'1');assert.ok(chosen[0].text.includes(w));
}
console.log('PASS 100 synthetic question-specific passage selections');
for(const [i,w] of keys.slice(0,12).entries()){
 const id='testdocument'+String(i).padStart(3,'0'),v='1';
 records[id]={v,ts:stamp,pdf:true,status:'readable',hits:{'1':[]},words:await seal({'1':w+' tulos'},id+':'+v),content:await seal({title:'Koedokumentti',pages:{'1':[w+' tulos '+i]}},id+':'+v+':content')};
}
for(const [i,w] of keys.slice(0,12).entries()){
 const r=await build(w);
 assert.ok(r.includes(w+' tulos '+i));assert.ok(r.includes('testdocument'+String(i).padStart(3,'0')));assert.ok(r.length<13800);
}
const id='testdocument000';
records[id]={v:'2',ts:stamp,pdf:true,hits:{'1':[]},words:await seal({'1':keys[0]},id+':2'),content:await seal({title:'Uusi testiversio',pages:{'1':[keys[0]+' MUUTETTU arvo 983675']}},id+':2:content')};
assert.ok((await build(keys[0])).includes('MUUTETTU arvo 983675'));
delete records[id];
assert.ok(!(await build(keys[0])).includes('983675'));
assert.ok(!selectPassages({title:'Koe',pages:{'1':['salasana '+keys[0]]}},queryTerms(keys[0]),{}).length);
assert.ok(selectPassages({title:'Koe',pages:{'1':['talousarvio sisältää menot']}},queryTerms('budjetti'),{}).length);
assert.ok(selectPassages({title:'Koe',pages:{'1':['jäsenmaksu sisältää etuja']}},queryTerms('jäsenmaksusta'),{}).length);
console.log('PASS encrypted end-to-end search, source links, changed record, deletion, privacy, synonyms and Finnish inflection');

const opaque='a'.repeat(64),privateId='privatefixture001';
sealedRecords[opaque]={v:'2',ts:stamp,opaque:true,kind:'image/png',status:'ocr-readable',words:await seal({id:privateId,pdf:false,hits:{'1':[]},rows:{'1':'sateenkaarikoe'}},opaque+':2'),content:await seal({title:'Kuvitteellinen kuva',pages:{'1':['sateenkaarikoe sisältää tunnisteen OPAL'] }},opaque+':2:content')};
assert.ok(!JSON.stringify(sealedRecords).includes(privateId));
const privateResult=await build('sateenkaarikoe');assert.ok(privateResult.includes('OPAL')&&privateResult.includes(privateId)&&privateResult.includes('OCR'));
delete sealedRecords[opaque];assert.ok(!(await build('sateenkaarikoe')).includes('OPAL'));
console.log('PASS opaque source identifiers and encrypted OCR passage lifecycle');

const focusedQuery='Mitä kuvitteellisessa poliittisessa ohjelmassa 2024–2027 sanotaan ammattikorkeakoulujen teknologiasta ja opetusmuodoista? Anna alkuperäinen lähde ja sivu.';
const fixture={title:'Keinotekoinen poliittinen ohjelma 2024–2027',pages:{'11':['Poliittinen ohjelma hyväksyttiin vuonna 2024 ja se on voimassa vuoden 2027 loppuun.'],'2':['Ammattikorkeakoulujen tulee olla ajan tasalla teknologian ja opetusmuotojen käytössä.']}};
const focusResults=selectPassages(fixture,queryTerms(focusedQuery),{});
assert.equal(focusResults[0].page,'2');
assert.ok(focusResults[0].text.includes('teknologian ja opetusmuotojen'));
const focusId='focusfixture1234',v='1';
records[focusId]={v,ts:stamp,pdf:true,status:'readable',hits:{'2':[],'11':[]},words:await seal({'11':'poliittinen ohjelma hyväksyttiin vuonna 2024 voimassa 2027 loppuun','2':'ammattikorkeakoulujen tulee olla ajan tasalla teknologian opetusmuotojen käytössä'},focusId+':'+v),content:await seal(fixture,focusId+':'+v+':content')};
const focusResult=await build(focusedQuery);
assert.ok(focusResult.includes('PDF-sivu 2')&&focusResult.includes('teknologian ja opetusmuotojen'));
console.log('PASS relevance: substantive Finnish passage beats title/year boilerplate');

const multiId='multiplepassages0001',duplicateId='duplicatepassages0002';
const multi={title:'Keinotekoinen toimintakertomus',pages:{'1':['Kivikuula meripihka kertoo ensimmäisen arvon.'],'2':['Kivikuula meripihka kertoo toisen arvon.'],'3':['Kivikuula meripihka kertoo kolmannen arvon.']}};
for(const id of [multiId,duplicateId])records[id]={v:'1',ts:stamp,pdf:true,status:'readable',hits:{'1':[]},words:await seal({'1':'kivikuula meripihka'},id+':1'),content:await seal(multi,id+':1:content')};
const distinct=await build('Kivikuula meripihka');
assert.ok(distinct.includes('ensimmäisen arvon')&&distinct.includes('toisen arvon')&&distinct.includes('kolmannen arvon'));
assert.equal(distinct.split('ensimmäisen arvon').length,2);
assert.ok(distinct.length<13800);
console.log('PASS multiple relevant passages per source, duplicate copies suppressed, budget respected');
const shortFocus=selectPassages(fixture,queryTerms('Mitä poliittinen ohjelma sanoo teknologiasta ja opetusmuodoista?'),{});
assert.equal(shortFocus[0].page,'2');
console.log('PASS shorter natural Finnish query');


const namedQuery='Mit\u00e4 kuvitteellisessa strategiassa 2024-2028 sanotaan henkil\u00f6st\u00f6st\u00e4? Anna alkuper\u00e4inen l\u00e4hde ja sivu.';
const strategyId='namedstrategy0001',minutesId='namedminutes00001';
const strategy={title:'Strategia 2024-2028.pdf',pages:{'3':['Henkil\u00f6st\u00f6n jatkuva osaamisen kehitt\u00e4minen on tavoite.'],'7':['Strategia 2024-2028. Mittarit.']}};
const minutes={title:'P\u00f6yt\u00e4kirja 2024-2028',pages:{'4':['Henkil\u00f6st\u00f6st\u00e4 keskusteltiin. Henkil\u00f6st\u00f6asiat ja henkil\u00f6st\u00f6']}};
for(const [id,p] of [[strategyId,strategy],[minutesId,minutes]]){
 records[id]={v:'1',ts:stamp,pdf:true,status:'readable',hits:{},words:await seal(Object.fromEntries(Object.entries(p.pages).map(([k,v])=>[k,v.join(' ').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ')])),id+':1'),content:await seal(p,id+':1:content')};
}
const namedResult=await build(namedQuery);
assert.ok(namedResult.includes('PDF-sivu 3')&&namedResult.includes('jatkuva osaamisen'));
assert.ok(namedResult.indexOf('jatkuva osaamisen')<namedResult.indexOf('keskusteltiin')||!namedResult.includes('keskusteltiin'));
console.log('PASS named strategy and date focus outranks unrelated minutes');
const conceptQuery='Mit\u00e4 kuvitteellisessa strategiassa 2024-2028 sanotaan henkil\u00f6st\u00f6st\u00e4?';
const conceptDoc={title:'Strategia 2024-2028.pdf',pages:{'3':['Ty\u00f6nantajana kuvitteellinen yhdistys panostaa ty\u00f6hyvinvointiin sek\u00e4 jaksamiseen.'],'7':['Strategia 2024-2028. Mittarit.']}};
const conceptHits=selectPassages(conceptDoc,queryTerms(conceptQuery),{});
assert.equal(conceptHits[0].page,'3');
assert.ok(conceptHits[0].text.includes('jaksamiseen'));
const conceptId='conceptfixture12345';
records[conceptId]={v:'1',ts:stamp,pdf:true,status:'readable',hits:{},words:await seal({'3':'ty\u00f6nantajana yhdistys panostaa ty\u00f6hyvinvointiin jaksamiseen','7':'strategia 2024 2028 mittarit'},conceptId+':1'),content:await seal(conceptDoc,conceptId+':1:content')};
const conceptResult=await build(conceptQuery);
assert.ok(conceptResult.includes('jaksamiseen')&&conceptResult.includes('PDF-sivu 3'));
console.log('PASS personnel concept expansion across employer, workplace well-being and coping');