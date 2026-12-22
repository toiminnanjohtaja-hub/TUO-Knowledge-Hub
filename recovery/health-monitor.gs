// Independent health monitor. No access to Drive contents or keys.
const HEALTH='https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/health.json';
const RUNS='https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions';
function healthIssue(state,now,baseline){
  if(!Number.isSafeInteger(state.checked)||state.checked>now+300||now-state.checked>10*3600)return 'Julkaistu synkronointitila on liian vanha.';
  if(!Number.isSafeInteger(state.inventory)||state.inventory<1||!Number.isSafeInteger(state.indexed)||state.indexed<1||!Number.isSafeInteger(state.content)||state.content<1||state.content>state.inventory)return 'Tyhjä tai virheellinen inventaario.';
  if(state.blocked||Object.keys(state.counts||{}).some(k=>/^http-(403-(html|rateLimitExceeded|userRateLimitExceeded|dailyLimit|quotaExceeded)|429|5)/.test(k)||k==='drive-circuit-open'))return 'Drive-yhteys tai käyttökiintiö estää synkronoinnin.';
  if(baseline&&state.inventory>=baseline.inventory*0.95&&state.content<baseline.content*0.8&&baseline.content-state.content>=30)return 'Kokotekstihaun kattavuus on pudonnut merkittävästi.';
  if(baseline&&Number.isSafeInteger(baseline.progressAt)&&now-baseline.progressAt>72*3600&&Number(state.counts?.deferred||0)>0&&Number(state.pending_content||0)>0&&state.content<=baseline.content)return 'Sisältöjen käsittelyjono ei ole edennyt 72 tuntiin.';
  return '';
}
function checkHealth(){
  const props=PropertiesService.getScriptProperties();
  let issue='',state,baseline;
  try{
    const response=UrlFetchApp.fetch(HEALTH+'?check='+Date.now(),{muteHttpExceptions:true,followRedirects:false});
    if(response.getResponseCode()!==200)throw Error('HTTP '+response.getResponseCode());
    state=JSON.parse(response.getContentText());
    baseline=JSON.parse(props.getProperty('lastHealthy')||'null');
    issue=healthIssue(state,Date.now()/1000,baseline);
  }catch(e){issue='Synkronoinnin terveystilaa ei voitu lukea.'}
  if(!issue){
    const now=Date.now()/1000;
    const progressAt=!baseline||!Number.isSafeInteger(baseline.progressAt)||state.content>baseline.content||state.inventory!==baseline.inventory?now:baseline.progressAt;
    props.setProperty('lastHealthy',JSON.stringify({inventory:state.inventory,content:state.content,progressAt:Math.floor(progressAt)}));
    props.deleteProperty('faultCount');props.deleteProperty('alerted');return 'OK';
  }
  const count=Number(props.getProperty('faultCount')||0)+1;
  props.setProperty('faultCount',String(count));
  if(count>=2&&!props.getProperty('alerted')){
    props.setProperty('alerted','1');throw Error('TUO Knowledge Hub: '+issue+' '+RUNS);
  }
  return 'Degraded; '+count+' consecutive checks.';
}
function installMonitor(){
  const triggers=ScriptApp.getProjectTriggers().filter(t=>t.getHandlerFunction()==='checkHealth');
  if(!triggers.length)ScriptApp.newTrigger('checkHealth').timeBased().everyHours(2).create();
}
