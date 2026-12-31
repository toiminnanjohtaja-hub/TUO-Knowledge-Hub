"""Public Drive read-only sync. Only reviewed spans are plaintext; other safe chunks are encrypted for the local extension."""
import os, json, urllib.request, urllib.parse, time, re, subprocess, hashlib, hmac, unicodedata, sys, random
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
key=os.environ.pop('DRIVE_PUBLIC_KEY')
# Inventory always remains anonymous. Only bounded media retrieval uses the
# fixed, read-only service identity, with public version gates before/after.
drive_media_token=''
if os.environ.pop('DRIVE_SERVICE_MODE','')=='1':
    from drive_auth import obtain_drive_token
    drive_media_token=obtain_drive_token()
    print('TEST RESULT keyless Drive service token obtained; public inventory unchanged')
MAX_REQUESTS=800
MAX_MEDIA_REQUESTS=48
traffic_events=0
media_interval=2.5
metadata_interval=0.55
limit=MAX_REQUESTS
MAX_BYTES=512*1024*1024
remaining_bytes=MAX_BYTES
lock=Lock()
next_request=0.0
cooldown_until=0.0
blocked=False
run_started=time.monotonic()
metadata_calls=0
media_calls=0
class DriveBlocked(Exception): pass
class TransferBudgetExhausted(Exception): pass
class RequestBudgetExhausted(Exception): pass
class RetryExhausted(Exception):
    def __init__(self,status):self.status=status
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args): return None
def get(f,query,media=False,export=False,media_budget=None):
    global limit,next_request,cooldown_until,blocked,remaining_bytes,metadata_calls,media_calls,traffic_events
    if media_budget is None:media_budget=MAX_MEDIA_REQUESTS
    assert re.fullmatch('[a-zA-Z0-9_-]+',f['id'])
    downloading=media and (export or query.get('alt')=='media')
    url='https://www.googleapis.com/drive/v3/files'+('/'+f['id']+('/export' if export else '') if media else '')+'?'+urllib.parse.urlencode(query)
    h={'Authorization':'Bearer '+drive_media_token} if downloading and drive_media_token else {'X-Goog-Api-Key':key}
    resources=f.get('_resourceKeys') or ([f['id']+'/'+f['resourceKey']] if f.get('resourceKey') else [])
    if resources:h['X-Goog-Drive-Resource-Keys']=','.join(resources)
    last_status='network'
    for attempt in range(3):
        with lock:
            if blocked:raise DriveBlocked()
            if limit<=0 or (downloading and media_calls>=media_budget):raise RequestBudgetExhausted()
            if downloading and remaining_bytes<24000000:raise TransferBudgetExhausted()
            limit-=1
            if downloading:media_calls+=1
            else:metadata_calls+=1
            start=max(time.monotonic(),next_request,cooldown_until)
            next_request=start+(media_interval if downloading else metadata_interval)
        time.sleep(max(0,start-time.monotonic()))
        with lock:
            if blocked:raise DriveBlocked()
        try:
            with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url,headers=h),timeout=18) as res:
                b=res.read(24000001)
                if downloading:
                    with lock:remaining_bytes-=len(b)
                if len(b)>24000000:raise ValueError()
                return b if media else json.loads(b)
        except urllib.error.HTTPError as e:
            last_status='http-'+str(e.code)
            retryable=e.code==429 or e.code>=500
            if e.code==429:
                with lock:traffic_events+=1
            if e.code==403:
                raw_error=e.read(16384)
                try:
                    error=json.loads(raw_error)['error']
                    reason=next((x.get('reason') for x in error.get('errors',[])+error.get('details',[]) if x.get('reason')),error.get('status','jsonUnknown'))
                except Exception:
                    # An HTML rejection is not the documented quota JSON.
                    reason='html' if b'<html' in raw_error.lower() else 'unstructured'
                if reason in ('PERMISSION_DENIED','html','unstructured','jsonUnknown'):
                    for token,label in [(b'automated queries','automatedQueries'),(b'unusual traffic','unusualTraffic'),(b'quota','quota'),(b'rate limit','rateLimit'),(b'too many','tooMany'),(b'permission','permission')]:
                        if token in raw_error.lower():reason+='_'+label;break
                if not isinstance(reason,str) or not re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{1,48}',reason) or reason==key:reason='other'
                e.safe_reason=reason
                if reason.startswith('html') or 'automatedQueries' in reason or 'unusualTraffic' in reason:
                    # Stop all further network calls in this run. Recheck next scheduled run.
                    with lock:
                        blocked=True;traffic_events+=1
                    raise
                if reason in ('dailyLimitExceeded','dailyLimitExceededUnreg','quotaExceeded','storageQuotaExceeded'):
                    # Do not keep probing a hard quota. No quota increase or billing.
                    with lock:
                        blocked=True;traffic_events+=1
                    raise
                retryable=reason in ('rateLimitExceeded','userRateLimitExceeded','RATE_LIMIT_EXCEEDED')
                if retryable:
                    with lock:traffic_events+=1
            if not retryable or attempt==2:raise
            value=e.headers.get('Retry-After','')
            pause=max(2**(attempt+1)+random.random(),min(120,int(value)) if value.isdigit() else 0)
            with lock:cooldown_until=max(cooldown_until,time.monotonic()+pause)
        except OSError:
            last_status='network'
            with lock:cooldown_until=max(cooldown_until,time.monotonic()+2**(attempt+1)+random.random())
    raise RetryExhausted(last_status)

def children(batch):
    ids={f['id'] for f in batch}
    if not ids or not all(re.fullmatch('[a-zA-Z0-9_-]+',k) for k in ids):raise ValueError('invalid parent')
    clauses=["'"+k+"' in parents" for k in sorted(ids)]
    q=(clauses[0] if len(clauses)==1 else '('+' or '.join(clauses)+')')+' and trashed=false'
    refs=[f['id']+'/'+f['resourceKey'] for f in batch if f.get('resourceKey')]
    opts=dict(q=q,supportsAllDrives='true',includeItemsFromAllDrives='true',pageSize=1000,fields='nextPageToken,incompleteSearch,files(id,name,version,mimeType,resourceKey,size,md5Checksum,modifiedTime,parents,shortcutDetails(targetId,targetMimeType,targetResourceKey),capabilities(canDownload))')
    out=[];tokens=set()
    while True:
        r=get(dict(id=batch[0]['id'],_resourceKeys=refs),opts)
        if r.get('incompleteSearch') or not isinstance(r.get('files'),list):raise ValueError('incomplete list')
        # Google may omit parent IDs from anonymously shared metadata. The
        # query itself is the authorization scope; if a parent is present, reject
        # unrelated results.
        if any(f.get('parents') and not ids.intersection(f['parents']) for f in r['files']):raise ValueError('unexpected parent')
        out.extend(r['files'])
        token=r.get('nextPageToken')
        if not token:return out
        if token in tokens:raise ValueError('repeated page token')
        tokens.add(token);opts['pageToken']=token

def eligible_cached(f,v,now):
    # Drive version represents every server-side file change. The new complete
    # anonymous inventory also verifies current membership and download capability.
    return bool(f and isinstance(f.get('version'),str) and f['version'].isdigit() and f.get('version')==v.get('v') and f.get('capabilities',{}).get('canDownload') and not f.get('resourceKey') and isinstance(v.get('ts'),int) and 0<=now-v['ts']<=14*86400)

def refresh_verified(v,now):
    # Timestamp of metadata revalidation is distinct from extraction timestamp.
    return dict(v,extracted=v.get('extracted',v['ts']),ts=now)

def outcome_due(f,previous,now):
    if not previous or previous.get('v')!=f.get('version'):return True
    # Migrate false restricted outcomes from the old missing-parent gate.
    if previous.get('status')=='restricted' and f.get('capabilities',{}).get('canDownload') is True:return True
    return now>=previous.get('next',0)

def next_outcome(f,status,now):
    if status in ('empty','screened-no-full-text','restricted-or-large','parser-failed','review','mismatch','verification-failed','partial','public-gate-rejected'):wait=7*86400
    elif status.startswith(('http-403-dailyLimit','http-403-quotaExceeded','http-403-storageQuotaExceeded')):wait=24*3600
    elif status.startswith(('http-403-rateLimitExceeded','http-403-userRateLimitExceeded','http-403-RATE_LIMIT_EXCEEDED','http-403-html','http-429','http-5')) or status in ('network','timeout','request-budget','transfer-budget','drive-circuit-open','time-budget'):wait=5*3600
    elif status.startswith(('http-403','http-404','http-401')):wait=7*86400
    else:wait=30*86400
    return dict(v=f.get('version',''),status=status,next=now+wait)

def adaptive_budget(previous,now):
    # Only a recent successful live publication can authorize a small increase.
    if not isinstance(previous,dict) or not isinstance(previous.get('checked'),int) or not 0<=now-previous['checked']<=24*3600:return 48
    old=previous.get('media_budget',48)
    if type(old) is not int or not 24<=old<=72:return 48
    if previous.get('blocked') or previous.get('traffic_events',0):return max(24,old-8)
    if previous.get('media_requests',0)>=old and previous.get('new_content',0)>0:return min(72,old+8)
    return old

def adaptive_pacing(previous,now):
    # Gradual recovery after genuine rate pressure; ordinary file denials do not
    # throttle unrelated files. Never attempt to evade an anti-automation block.
    if not isinstance(previous,dict) or not isinstance(previous.get('checked'),int) or not 0<=now-previous['checked']<=24*3600:return 2.5
    old=previous.get('media_interval',2.5)
    if type(old) not in (int,float) or not 2.5<=old<=10:old=2.5
    if previous.get('blocked') or previous.get('traffic_events',0):return min(10,max(4,old*1.5))
    if previous.get('new_content',0)>0:return max(2.5,old-0.5)
    return old

def metadata_pacing(media):
    # Full permission inventory is still required; spread calls rather than skip them.
    return max(0.55,min(1.5,media/5))

def deny_historical_cache(outcome):
    status=outcome.get('status','')
    # A previous definitive denial/screening must not be undone by stale artifacts.
    if status.startswith(('http-401','http-404')) or status in ('screened-no-full-text','restricted-or-large','restricted','public-gate-rejected','resource-key-held'):return True
    if status.startswith('http-403'):
        return not any(x in status for x in ('html','automatedQueries','unusualTraffic','rateLimitExceeded','userRateLimitExceeded','RATE_LIMIT_EXCEEDED','dailyLimit','quotaExceeded','storageQuotaExceeded'))
    return False

def needs_processing(record,previous,f,now):
    # Exact current versions have already passed the anonymous inventory gate.
    # Do not download unchanged complete content just because extraction is old.
    return outcome_due(f,previous,now) and (not record or not record.get('content') or record.get('status')=='partial')

def coverage_priority(record,previous,f):
    # First visit new versions and migrate old false restriction outcomes.
    # An unchanged partial record is useful already; retry it after gaps.
    if not previous or previous.get('v')!=f.get('version') or previous.get('status')=='restricted':
        return (0,0)
    if not record or not record.get('content'):
        return (1,previous.get('next',0))
    return (2,previous.get('next',0))

def media_plan(approved,docs_due,images_due,budget):
    # Maintain progress on images without spending nearly half a small
    # recovery budget on OCR while unprocessed document gaps remain.
    remaining_slots=max(0,budget-len(approved))
    image_reserve=min(10,len(images_due),remaining_slots,max(1,budget//4))
    doc_slots=min(len(docs_due),remaining_slots-image_reserve)
    image_slots=min(len(images_due),remaining_slots-doc_slots)
    return approved+docs_due[:doc_slots]+images_due[:image_slots]

def fold(s):
    return ''.join(x for x in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(x))

import zipfile,io,xml.etree.ElementTree as ET
from collections import Counter
catalog=json.load(open('review/allow.json'))
outdir=os.environ['RUNNER_TEMP']
root='1SEF2-BdoH69qyV8FtQBjdjrWZJWuvBKM'
def walk():
    queue=[dict(id=root)]
    seen={root}
    files={}
    # The live anonymous API rejects OR-combined parents with
    # insufficientFilePermissions. Do not retry that operation or seek broader
    # scopes. Use the already-authorized per-folder listing only.
    while queue:
        parent=queue.pop(0)
        rows=children([parent])
        for f in rows:
            if f['id'] in seen:continue
            seen.add(f['id'])
            if f['mimeType']=='application/vnd.google-apps.folder':queue.append(f)
            else:files[f['id']]=dict(f,_inventoryParent={k:parent[k] for k in ('id','resourceKey') if k in parent})
    if not files:raise ValueError('empty inventory')
    print('TEST RESULT folders',len(seen)-len(files),'inventory requests',metadata_calls)
    return files
pdf='application/pdf'
word='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
from extractor import extract_data,safe_chunks,SUPPORTED,IMAGES,EXPORT,PDF
def public_version_matches(f):
    # The anonymous API omits parents from some individual file responses.
    # Require the exact public version, and re-list the original inventory
    # parent if the response did not establish membership. Never use the
    # authenticated service identity for either metadata check.
    raw=get(f,dict(fields='id,version,md5Checksum,trashed,capabilities(canDownload),parents',supportsAllDrives='true'),True)
    fresh=json.loads(raw)
    def same_version(row):
        return bool(row.get('id')==f['id'] and isinstance(f.get('version'),str) and f['version'].isdigit() and row.get('version')==f['version'] and row.get('md5Checksum')==f.get('md5Checksum') and row.get('capabilities',{}).get('canDownload') is True)
    if fresh.get('trashed') is not False or not same_version(fresh):return False
    parent=f.get('_inventoryParent')
    original=set(f.get('parents') or [])
    if fresh.get('parents') is not None:
        actual=set(fresh['parents'])
        if original and actual!=original:return False
        if parent and parent['id'] not in actual:return False
        if original or parent:return bool(actual)
    if not parent:return False
    # children() independently verifies the query scope and completeness.
    return any(same_version(row) and (not row.get('parents') or parent['id'] in row['parents']) for row in children([parent]))

def parse(f):
    try:
        if not f.get('capabilities',{}).get('canDownload'):return 'restricted',[]
        mime=f['mimeType']
        if drive_media_token and not public_version_matches(f):return 'public-gate-rejected',[]
        if mime in EXPORT:
            raw=get(f,dict(mimeType=EXPORT[mime]),True,True)
            mime=EXPORT[mime]
        else:
            if not 0<int(f.get('size',0))<=24000000:return 'restricted-or-large',[]
            raw=get(f,dict(alt='media',supportsAllDrives='true'),True)
            if len(raw)!=int(f['size']) or hashlib.md5(raw).hexdigest()!=f.get('md5Checksum'):return 'mismatch',[]
        if drive_media_token and not public_version_matches(f):return 'public-gate-rejected',[]
        return extract_data(raw,mime)
    except urllib.error.HTTPError as e:return 'http-'+str(e.code)+'-'+getattr(e,'safe_reason',''),[]
    except DriveBlocked:return 'drive-circuit-open',[]
    except TransferBudgetExhausted:return 'transfer-budget',[]
    except RequestBudgetExhausted:return 'request-budget',[]
    except RetryExhausted as e:return e.status,[]
    except subprocess.TimeoutExpired:return 'timeout',[]
    except subprocess.CalledProcessError:return 'parser-failed',[]
    except Exception:return 'review',[]
def extract(f,pages):
    cfg=catalog[f['id']]
    allowed=cfg['hashes']
    found={}
    for number,page in enumerate(pages,1):
        words=page.split()
        for size in set(allowed.values()):
            for start in range(len(words)-size+1):
                line=' '.join(words[start:start+size])
                tag=hashlib.sha256(line.encode()).hexdigest()
                if tag in allowed:found[tag]=dict(page=number,text=line)
    if not found:return None
    if f['id']=='1AOeItQmJZUX3AzRrQWoXUa5IUCvV3uft' and not set(list(allowed)[-2:]).issubset(found):return None
    live=get(f,dict(fields='id,version,md5Checksum,trashed,capabilities(canDownload),parents',supportsAllDrives='true'),True)
    check=json.loads(live)
    if check.get('trashed') or check.get('version')!=f.get('version') or check.get('md5Checksum')!=f['md5Checksum'] or not check['capabilities']['canDownload']:return None
    return dict(title=cfg['title'],source='https://drive.google.com/file/d/'+f['id']+'/view',revision=str(f['version']),passages=[found[k] for k in allowed if k in found])
from topics import classify,terms
from wordindex import batch
seal=batch()
def main():
    global MAX_MEDIA_REQUESTS,media_interval,metadata_interval
    files=walk()
    groups={}
    counts=Counter()
    for f in files.values():
        if f['mimeType'] not in SUPPORTED:
            counts['shortcut-held' if f['mimeType']=='application/vnd.google-apps.shortcut' else 'unsupported-'+f['mimeType'].split('/')[0]]+=1
            continue
        groups.setdefault((f.get('md5Checksum') or f['id'],f['mimeType']),[]).append(f)
    docs=[]
    topics={}
    sealed={}
    outcomes={}
    now=int(time.time())
    cached_docs={}
    previous_run={}
    def opaque(id):return hmac.new(key.encode(),('tuo-index-v1:'+id).encode(),hashlib.sha256).hexdigest()
    known={opaque(k):f for k,f in files.items()}
    blocked_recovery=set()
    live_outcomes=set()
    def merge_cache(old,historical=False):
        if old.get('terms')!=terms:return
        def eligible(f,v):
            return eligible_cached(f,v,now)
        for k,v in old.get('records',{}).items():
            f=files.get(k)
            if (not historical or opaque(k) not in blocked_recovery) and eligible(f,v) and f['mimeType'] in (PDF,word) and v['ts']>topics.get(k,{}).get('ts',0):
                topics[k]={a:b for a,b in v.items() if a!='content'}
        for k,v in old.get('sealedRecords',{}).items():
            f=known.get(k)
            if (not historical or k not in blocked_recovery) and eligible(f,v) and v.get('extracted',v['ts'])>sealed.get(k,{}).get('extracted',sealed.get(k,{}).get('ts',0)):
                sealed[k]=v
        for k,v in old.get('outcomes',{}).items():
            f=known.get(k)
            if (not historical or k not in live_outcomes) and f and f.get('capabilities',{}).get('canDownload') and not f.get('resourceKey') and f.get('version')==v.get('v') and isinstance(v.get('next'),int) and 0<=v['next']<=now+31*86400 and v['next']>outcomes.get(k,{}).get('next',0):outcomes[k]=v
    try:
        req=urllib.request.Request('https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/topics.json?check='+str(int(time.time())))
        with urllib.request.build_opener(NoRedirect).open(req,timeout=15) as prev:
            live_cache=json.loads(prev.read(96000000))
            merge_cache(live_cache)
            if live_cache.get('terms')==terms:previous_run=live_cache.get('run',{})
    except Exception:print('No usable prior topic index')
    MAX_MEDIA_REQUESTS=adaptive_budget(previous_run,now)
    media_interval=adaptive_pacing(previous_run,now)
    metadata_interval=metadata_pacing(media_interval)
    live_outcomes=set(outcomes)
    blocked_recovery={k for k,v in outcomes.items() if deny_historical_cache(v)}
    # Recent successful artifacts recover a transiently degraded index. Every cached
    # record is filtered by the current complete anonymous inventory and exact version.
    from pathlib import Path
    for cache in sorted(Path(outdir).glob('recover-topics-*.json')):
        try:
            if cache.stat().st_size<=96000000:merge_cache(json.loads(cache.read_text()),historical=True)
        except Exception:print('Ignoring invalid historical cache')
    # Previously reviewed plaintext may remain available during temporary download failures
    # only when every individual excerpt still matches the explicit approved hash and the
    # complete current inventory gives the same version and download capability.
    def merge_bank(old):
        for d in old.get('documents',[]):
            m=re.fullmatch(r'https://drive.google.com/file/d/([a-zA-Z0-9_-]+)/view',d.get('source',''))
            if not m:continue
            k=m[1];f=files.get(k);cfg=catalog.get(k)
            if not f or not cfg or f.get('version')!=d.get('revision') or not f.get('capabilities',{}).get('canDownload') or f.get('resourceKey') or cfg['title']!=d.get('title'):continue
            found={hashlib.sha256(p['text'].encode()).hexdigest():p for p in d.get('passages',[]) if isinstance(p.get('page'),int) and p['page']>0 and isinstance(p.get('text'),str)}
            if not found or any(tag not in cfg['hashes'] for tag in found):continue
            if k=='1AOeItQmJZUX3AzRrQWoXUa5IUCvV3uft' and not set(list(cfg['hashes'])[-2:]).issubset(found):continue
            cached_docs[k]=dict(title=cfg['title'],source=d['source'],revision=d['revision'],passages=[found[tag] for tag in cfg['hashes'] if tag in found])
    try:
        req=urllib.request.Request('https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/bank.json?check='+str(now))
        with urllib.request.build_opener(NoRedirect).open(req,timeout=15) as prev:merge_bank(json.loads(prev.read(24000000)))
    except Exception:print('No usable prior reviewed bank')
    print('TEST RESULT validated prior encrypted records',len(sealed),'outcomes',len(outcomes))
    # Only current authorized matching versions get a new validation timestamp.
    topics={k:refresh_verified(v,now) for k,v in topics.items() if opaque(k) not in sealed}
    sealed={k:refresh_verified(v,now) for k,v in sealed.items()}
    previous_content=sum(bool(v.get('content')) for v in sealed.values())
    diagnostics={k:dict(status=sealed[opaque(k)].get('status','indexed') if opaque(k) in sealed else outcomes.get(opaque(k),{}).get('status','deferred'),title=f.get('name',''),kind=f['mimeType'],version=f.get('version',''),id=k) for k,f in files.items()}
    for k,f in files.items():
        if f['mimeType'] not in SUPPORTED:diagnostics[k]['status']='unsupported-or-shortcut'
        elif f.get('resourceKey'):diagnostics[k]['status']='resource-key-held'
        elif not f.get('capabilities',{}).get('canDownload'):diagnostics[k]['status']='restricted'
    def process(group):
        f=next((x for x in group if x['id'] in catalog),group[0])
        status,pages=parse(f)
        doc=None
        if pages and f['id'] in catalog:
            try:doc=extract(f,pages)
            except Exception:status='verification-failed'
        if doc is None and (status.startswith(('http-429','http-5','http-403-html')) or status in ('network','request-budget','transfer-budget','timeout','drive-circuit-open') or 'automatedQueries' in status or 'unusualTraffic' in status or 'rateLimitExceeded' in status or (status=='verification-failed' and blocked)):
            doc=cached_docs.get(f['id'])
        # Unreviewed material remains encrypted in transit. Never output private-looking text.
        hits=classify(pages) if pages else {}
        for item in group:
            k=item['id']
            tag=opaque(k)
            diagnostics[k]['status']=status
            outcomes[tag]=next_outcome(item,status,now)
            transient= status in ('network','request-budget','transfer-budget','timeout','drive-circuit-open') or status.startswith(('http-429','http-5','http-403-html')) or any(x in status for x in ('automatedQueries','unusualTraffic','rateLimitExceeded','userRateLimitExceeded','RATE_LIMIT_EXCEEDED'))
            if transient and not pages:
                # Retain exact-version cache after current anonymous revalidation.
                if tag in sealed or k in topics:diagnostics[k]['status']='cached-after-'+status
                continue
            topics.pop(k,None)
            sealed.pop(tag,None)
            if any(pages) and item.get('version','').isdigit() and item.get('capabilities',{}).get('canDownload') and not item.get('resourceKey') and re.fullmatch('[a-zA-Z0-9_-]+',k):
                aad=tag+':'+item['version']
                safe=safe_chunks(item.get('name',''),pages)
                rows={str(i):' '.join(sorted(set(re.findall(r'(?<![\w@.])[a-zåäö0-9]{4,40}(?![\w@.])',p.lower())))) for i,p in enumerate(pages[:2000],1) if p}
                record=dict(v=item['version'],ts=int(time.time()),extracted=int(time.time()),kind=item['mimeType'],status=status,opaque=True,page_count=sum(bool(p) for p in pages),chunk_count=sum(map(len,safe.values())),words=seal.payload(dict(id=k,rows=rows,hits=hits,pdf=item['mimeType'] in (PDF,'application/vnd.google-apps.document','application/vnd.google-apps.presentation')),aad))
                if safe:
                    record['content']=seal.payload(dict(title=item['name'],modified=item.get('modifiedTime',''),pages=safe),aad+':content')
                sealed[tag]=record
                diagnostics[k]['status']=status if safe else 'screened-no-full-text'
                outcomes[tag]=next_outcome(item,diagnostics[k]['status'],now)
                # A migrated record no longer needs duplicate public legacy identifier.
                # Older not-yet-migrated hints remain available for compatibility.
        return status,len(group),doc
    # Filter out inaccessible documents before choosing representative or downloading.
    eligible_groups=[]
    for raw in groups.values():
        g=[x for x in raw if x.get('capabilities',{}).get('canDownload') and not x.get('resourceKey')]
        if g:eligible_groups.append(g)
    groups=eligible_groups
    approved=[g for g in groups if any(x['id'] in catalog for x in g)]
    rest=[g for g in groups if not any(x['id'] in catalog for x in g)]
    def due(g):
        return any(needs_processing(sealed.get(opaque(f['id'])),outcomes.get(opaque(f['id'])),f,now) for f in g)
    def priority(g):
        # New or changed eligible files first. Retry previously skipped material
        # fairly, with documents prioritized over pictures.
        return min(coverage_priority(sealed.get(opaque(f['id'])),outcomes.get(opaque(f['id'])),f) for f in g if needs_processing(sealed.get(opaque(f['id'])),outcomes.get(opaque(f['id'])),f,now))
    # Exact-version reviewed records have already been checked against the current inventory.
    # Spend scarce media capacity only on changed, missing or due records.
    pending_approved=[]
    for g in approved:
        relevant=[x for x in g if x['id'] in catalog]
        if due(g) or any(x['id'] not in cached_docs for x in relevant):pending_approved.append(g)
        else:docs.extend(cached_docs[x['id']] for x in relevant)
    approved=pending_approved
    candidates=sorted((g for g in rest if due(g)),key=priority)
    docs_due=[g for g in candidates if g[0]['mimeType'] not in IMAGES]
    images_due=[g for g in candidates if g[0]['mimeType'] in IMAGES]
    ordered=media_plan(approved,docs_due,images_due,MAX_MEDIA_REQUESTS)
    print('TEST RESULT groups',len(ordered),'approved',len(approved),'pending eligible',len(candidates))
    counts['deferred']=sum(map(len,approved+candidates))-sum(map(len,ordered))
    counts['cached-or-not-due']=sum(map(len,groups))-sum(map(len,approved+candidates))
    counts['restricted-or-resource-key']=sum(1 for f in files.values() if f['mimeType'] in SUPPORTED and (f.get('resourceKey') or not f.get('capabilities',{}).get('canDownload')))
    # A single media worker prevents request bursts and ensures a traffic-block
    # response immediately stops all remaining downloads.
    for i,group in enumerate(ordered):
        if blocked or time.monotonic()-run_started>27*60 or limit<=0 or media_calls>=MAX_MEDIA_REQUESTS or remaining_bytes<24000000:
            reason='drive-circuit-open' if blocked else 'transfer-budget' if remaining_bytes<24000000 else 'request-budget' if limit<=0 or media_calls>=MAX_MEDIA_REQUESTS else 'time-budget'
            for g in ordered[i:]:
                for f in g:
                    if f['id'] in cached_docs:docs.append(cached_docs[f['id']])
                    tag=opaque(f['id'])
                    diagnostics[f['id']]['status']='cached-after-'+reason if tag in sealed else reason
                    outcomes[tag]=next_outcome(f,reason,now)
                counts[reason]+=len(g)
            break
        status,n,doc=process(group)
        counts[status]+=n
        if doc:docs.append(doc)
    if any(k.startswith('http-403') for k in counts):print('::warning::Drive denied some downloads. Check aggregate reason counts.')
    if len(docs)<len(catalog):print('::warning::Some reviewed documents unavailable. Check source permissions and versions.')
    if not docs:
        raise ValueError('no approved verified source remains')
    print('TEST RESULT word indexes',sum(bool(v.get('words')) for v in topics.values()))
    print('TEST RESULT encrypted content documents',sum(bool(v.get('content')) for v in sealed.values()))
    # One publication identity for the bank, topics and health, even if serialization is slow.
    global publication_checked
    publication_checked=int(time.time())
    run=dict(checked=publication_checked,media_budget=MAX_MEDIA_REQUESTS,media_interval=media_interval,metadata_interval=metadata_interval,media_requests=media_calls,blocked=blocked,traffic_events=traffic_events,new_content=sum(bool(v.get('content')) for v in sealed.values())-previous_content)
    health=dict(planned_media_groups=len(ordered),auth_mode='service-account-public-gated' if drive_media_token else 'anonymous',checked=publication_checked,inventory=len(files),indexed=len(set(topics)|{known[k]['id'] for k in sealed if k in known}),content=sum(bool(v.get('content')) for v in sealed.values()),pages=sum(len(v['hits']) for v in topics.values()),counts=dict(counts),requests=MAX_REQUESTS-limit,metadata_requests=metadata_calls,media_requests=media_calls,media_budget=MAX_MEDIA_REQUESTS,media_interval=media_interval,metadata_interval=metadata_interval,traffic_events=traffic_events,new_content=run['new_content'],download_bytes=MAX_BYTES-remaining_bytes,blocked=blocked,encrypted_pages_known=sum(v.get('page_count',0) for v in sealed.values()),encrypted_chunks_known=sum(v.get('chunk_count',0) for v in sealed.values()),diagnostic_counts=dict(Counter(v['status'] for v in diagnostics.values())),reviewed_sources=len({d['source'] for d in docs}),reviewed_passages=sum(len(d['passages']) for d in {d['source']:d for d in docs}.values()),
        pending_content=sum(1 for g in groups for f in g if not sealed.get(opaque(f['id']),{}).get('content')),
        eligible_inventory=sum(map(len,groups)),content_coverage_pct=round(100*sum(bool(v.get('content')) for v in sealed.values())/len(files),2))
    with open(os.path.join(outdir,'health.json'),'w') as stream:json.dump(health,stream,separators=(',',':'))
    print('TEST RESULT topic documents',len(topics),'pages',sum(len(v['hits']) for v in topics.values()))
    with open(os.path.join(outdir,'topics.json'),'w') as stream:
        json.dump(dict(terms=terms,records=topics,sealedRecords=sealed,outcomes=outcomes,run=run,diagnostics=seal.payload(list(diagnostics.values()),'tuo-diagnostics-v1'),checked=publication_checked),stream,separators=(',',':'))
    print('TEST RESULT inventory',len(files),'distinct document groups',len(groups),'status',dict(counts))
    print('TEST RESULT reviewed sources',len(docs),'passages',sum(len(d['passages']) for d in docs))
    if 'TUO_SHARD' in os.environ and any(k.startswith('http-403') for k in counts):raise SystemExit('Drive download audit failed')
    return sorted({d['source']:d for d in docs}.values(),key=lambda d:d['title'])
def acceptance():
    # Pure checks run before contacting Drive.
    t=2000000
    f=dict(id='syntheticId',version='7',capabilities={'canDownload':True})
    v=dict(v='7',ts=t-3600,content=['cipher'])
    assert eligible_cached(f,v,t)
    assert not eligible_cached(dict(f,version='8'),v,t)
    assert not eligible_cached(dict(f,version=None),dict(v,v=None),t)
    assert not eligible_cached(dict(f,capabilities={'canDownload':False}),v,t)
    assert not eligible_cached(None,v,t)
    assert not eligible_cached(dict(f,resourceKey='test'),v,t)
    refreshed=refresh_verified(v,t)
    assert refreshed['ts']==t and refreshed['extracted']==v['ts'] and refreshed['content']==v['content']
    assert not outcome_due(f,next_outcome(f,'empty',t),t+60)
    assert outcome_due(dict(f,version='8'),next_outcome(f,'empty',t),t+60)
    print('TEST RESULT version cache, permission gates and retry eligibility PASS')
acceptance()
try:docs=main()
except Exception as error:
    # Only a bounded, non-sensitive error class/reason is printed, never URL, key, file ID or text.
    severity=type(error).__name__
    if isinstance(error,urllib.error.HTTPError):severity+=' HTTP '+str(error.code)+' '+getattr(error,'safe_reason','')
    elif isinstance(error,ValueError) and str(error) in ('empty inventory','unexpected parent','incomplete list','repeated page token','invalid parent','no approved verified source remains'):severity+=' '+str(error)
    print('::error::Sync stopped safely: '+severity+'. Requests: '+str(metadata_calls)+' metadata, '+str(media_calls)+' media. Keeping last successful deployment; client freshness checks remain active.')
    raise SystemExit(1)
with open(os.path.join(outdir,'bank.json'),'w',encoding='utf-8') as out:
    json.dump(dict(checked=publication_checked,documents=docs),out,ensure_ascii=False)
