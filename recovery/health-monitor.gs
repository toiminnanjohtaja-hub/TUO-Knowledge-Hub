// Independent health monitor. No access to Drive contents or keys.
// Apps Script time-driven trigger checks public aggregate health only.
const HEALTH='https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/health.json';
const RUNS='https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions';
function checkHealth() {
  const props=PropertiesService.getScriptProperties();
  let issue='';
  try {
    const response=UrlFetchApp.fetch(HEALTH+'?check='+Date.now(),{muteHttpExceptions:true,followRedirects:false});
    if(response.getResponseCode()!==200)throw Error('HTTP '+response.getResponseCode());
    const state=JSON.parse(response.getContentText());
    if(!Number.isSafeInteger(state.checked)||state.checked>Date.now()/1000+300||Date.now()/1000-state.checked>18*3600)issue='Julkaistu synkronointitila on liian vanha.';
    else if(!Number.isSafeInteger(state.inventory)||state.inventory<1||state.indexed<1)issue='Tyhjä tai virheellinen inventaario.';
    else if(Object.keys(state.counts||{}).some(k=>/^http-(403|429|5)/.test(k)))issue='Drive-latauksissa on toistuvia epäonnistumisia.';
  }catch(e){issue='Synkronoinnin terveystilaa ei voitu lukea.'}
  if(!issue){props.deleteProperty('faultCount');props.deleteProperty('alerted');return 'OK'}
  const count=Number(props.getProperty('faultCount')||0)+1;
  props.setProperty('faultCount',String(count));
  if(count>=2&&!props.getProperty('alerted')){
    // Apps Script sends the trigger owner its standard failure notification.
    // Avoid requesting access to user mail or personal Google Drive.
    props.setProperty('alerted','1');
    throw Error('TUO Knowledge Hub: '+issue+' '+RUNS);
  }
  return 'Degraded; '+count+' consecutive checks.';
}
function installMonitor(){
  const triggers=ScriptApp.getProjectTriggers().filter(t=>t.getHandlerFunction()==='checkHealth');
  if(!triggers.length)ScriptApp.newTrigger('checkHealth').timeBased().everyHours(2).create();
}
