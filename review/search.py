"""Public Drive read-only sync. Only reviewed spans are plaintext; other safe chunks are encrypted for the local extension."""
import os, json, urllib.request, urllib.parse, time, re, subprocess, hashlib, hmac, unicodedata, sys
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
key=os.environ.pop('DRIVE_PUBLIC_KEY')
limit=1000
lock=Lock()
next_request=0.0
cooldown_until=0.0
class RequestBudgetExhausted(Exception): pass
class RetryExhausted(Exception):
    def __init__(self,status):self.status=status
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args): return None
def get(f,query,media=False,export=False):
    global limit,next_request,cooldown_until
    assert re.fullmatch('[a-zA-Z0-9_-]+',f['id'])
    url='https://www.googleapis.com/drive/v3/files'+('/'+f['id']+('/export' if export else '') if media else '')+'?'+urllib.parse.urlencode(query)
    h={'X-Goog-Api-Key':key}
    if f.get('resourceKey'): h['X-Goog-Drive-Resource-Keys']=f['id']+'/'+f['resourceKey']
    last_status='network'
    for attempt in range(3):
        # Respect shared server limits across workers, including temporary blocks.
        with lock:
            if limit<=0:raise RequestBudgetExhausted()
            limit-=1
            now=time.monotonic()
            start=max(now,next_request,cooldown_until)
            next_request=start+0.65
        time.sleep(max(0,start-time.monotonic())+attempt**2)
        try:
            with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url,headers=h),timeout=18) as res:
                b=res.read(24000001)
                if len(b)>24000000: raise ValueError()
                return b if media else json.loads(b)
        except urllib.error.HTTPError as e:
            last_status='http-'+str(e.code)
            if e.code==403:
                raw_error=e.read(16384)
                try:
                    error=json.loads(raw_error)['error']
                    reason=next((x.get('reason') for x in error.get('errors',[])+error.get('details',[]) if x.get('reason')),error.get('status','jsonUnknown'))
                except Exception:reason='html' if b'<html' in raw_error.lower() else 'unstructured'
                if reason in ('PERMISSION_DENIED','html','unstructured','jsonUnknown'):
                    for token,label in [(b'quota','quota'),(b'rate limit','rateLimit'),(b'unusual traffic','unusualTraffic'),(b'too many','tooMany'),(b'permission','permission'),(b'automated queries','automatedQueries')]:
                        if token in raw_error.lower():
                            reason+='_'+label
                            break
                if not isinstance(reason,str) or not re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{1,48}',reason) or reason==key: reason='other'
                e.safe_reason=reason
                if 'automatedQueries' in reason or 'unusualTraffic' in reason:
                    # No alternate endpoint, identity, network or bypass. Cool down and defer.
                    with lock:cooldown_until=max(cooldown_until,time.monotonic()+30)
                    raise
                if reason not in ('rateLimitExceeded','userRateLimitExceeded') or attempt==2:raise
                time.sleep(5*(attempt+1))
            elif e.code<500 and e.code!=429: raise
            else:
                value=e.headers.get('Retry-After','')
                pause=min(60,int(value)) if value.isdigit() else 5*(attempt+1)
                with lock:cooldown_until=max(cooldown_until,time.monotonic()+pause)
                if attempt==2:raise
        except OSError:last_status='network'
    raise RetryExhausted(last_status)
def children(f):
    opts=dict(q="'"+f['id']+"' in parents and trashed=false",supportsAllDrives='true',includeItemsFromAllDrives='true',pageSize=1000,fields='nextPageToken,incompleteSearch,files(id,name,version,mimeType,resourceKey,size,md5Checksum,modifiedTime,parents,shortcutDetails(targetId,targetMimeType,targetResourceKey),capabilities(canDownload))')
    out=[]
    while True:
        r=get(f,opts)
        if r.get('incompleteSearch'): raise ValueError()
        out.extend(r['files'])
        if not r.get('nextPageToken'):return out
        opts['pageToken']=r['nextPageToken']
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
    with ThreadPoolExecutor(5) as pool:
        while queue:
            batch,queue=queue[:5],queue[5:]
            for rows in pool.map(children,batch):
                for f in rows:
                    if f['id'] in seen:continue
                    seen.add(f['id'])
                    if f['mimeType']=='application/vnd.google-apps.folder':queue.append(f)
                    else:files[f['id']]=f
    if not files:raise ValueError()
    return files
pdf='application/pdf'
word='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
from extractor import extract_data,safe_chunks,SUPPORTED,IMAGES,EXPORT,PDF
def parse(f):
    try:
        if not f.get('capabilities',{}).get('canDownload'):return 'restricted',[]
        mime=f['mimeType']
        if mime in EXPORT:
            raw=get(f,dict(mimeType=EXPORT[mime]),True,True)
            mime=EXPORT[mime]
        else:
            if not 0<int(f.get('size',0))<=24000000:return 'restricted-or-large',[]
            raw=get(f,dict(alt='media',supportsAllDrives='true'),True)
            if len(raw)!=int(f['size']) or hashlib.md5(raw).hexdigest()!=f.get('md5Checksum'):return 'mismatch',[]
        return extract_data(raw,mime)
    except urllib.error.HTTPError as e:return 'http-'+str(e.code)+'-'+getattr(e,'safe_reason',''),[]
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
    files=walk()
    groups={}
    counts=Counter()
    for f in files.values():
        if f['mimeType'] not in SUPPORTED:
            counts['shortcut-held' if f['mimeType']=='application/vnd.google-apps.shortcut' else 'unsupported-'+f['mimeType'].split('/')[0]]+=1
            continue
        groups.setdefault((f.get('md5Checksum',f['id']),f['mimeType']),[]).append(f)
    docs=[]
    topics={}
    sealed={}
    def opaque(id):return hmac.new(key.encode(),('tuo-index-v1:'+id).encode(),hashlib.sha256).hexdigest()
    known={opaque(k):f for k,f in files.items()}
    legacy=set(catalog)
    def merge_cache(old):
        if old.get('terms')!=terms:return
        def eligible(f,v):
            return f and f.get('version')==v['v'] and f.get('capabilities',{}).get('canDownload') and not f.get('resourceKey') and 0<=time.time()-v['ts']<(432000 if f['mimeType'] in IMAGES else 129600)
        for k,v in old.get('records',{}).items():
            f=files.get(k)
            if eligible(f,v) and f['mimeType'] in (PDF,word) and v['ts']>topics.get(k,{}).get('ts',0):
                legacy.add(k)
                topics[k]={a:b for a,b in v.items() if a!='content'}
        for k,v in old.get('sealedRecords',{}).items():
            f=known.get(k)
            if eligible(f,v) and v['ts']>sealed.get(k,{}).get('ts',0):
                sealed[k]=v
    try:
        req=urllib.request.Request('https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/topics.json?check='+str(int(time.time())))
        with urllib.request.build_opener(NoRedirect).open(req,timeout=15) as prev:
            merge_cache(json.loads(prev.read(96000000)))
    except Exception:print('No usable prior topic index')
    # Recent successful artifacts recover a transiently degraded index. Every cached
    # record is filtered by the current complete anonymous inventory and exact version.
    from pathlib import Path
    for cache in sorted(Path(outdir).glob('recover-topics-*.json')):
        try:
            if cache.stat().st_size<=96000000:merge_cache(json.loads(cache.read_text()))
        except Exception:print('Ignoring invalid historical cache')
    print('TEST RESULT validated prior encrypted records',len(sealed))
    diagnostics={k:dict(status='deferred' if opaque(k) not in sealed else sealed[opaque(k)].get('status','indexed'),title=f.get('name',''),kind=f['mimeType'],version=f.get('version',''),id=k) for k,f in files.items()}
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
        # Unreviewed material remains encrypted in transit. Never output private-looking text.
        hits=classify(pages) if pages else {}
        for item in group:
            k=item['id']
            tag=opaque(k)
            diagnostics[k]['status']=status
            transient= status in ('network','request-budget','timeout') or status.startswith(('http-429','http-5')) or any(x in status for x in ('automatedQueries','unusualTraffic','rateLimitExceeded','userRateLimitExceeded'))
            if transient and not pages:
                # Reuse only an already filtered exact-version cache. Never renew its timestamp.
                if tag in sealed or k in topics:diagnostics[k]['status']='cached-after-'+status
                continue
            topics.pop(k,None)
            sealed.pop(tag,None)
            if any(pages) and item.get('version','').isdigit() and item.get('capabilities',{}).get('canDownload') and not item.get('resourceKey') and re.fullmatch('[a-zA-Z0-9_-]+',k):
                aad=tag+':'+item['version']
                safe=safe_chunks(item.get('name',''),pages)
                rows={str(i):' '.join(sorted(set(re.findall(r'(?<![\w@.])[a-zåäö0-9]{4,40}(?![\w@.])',p.lower())))) for i,p in enumerate(pages[:2000],1) if p}
                record=dict(v=item['version'],ts=int(time.time()),kind=item['mimeType'],status=status,opaque=True,words=seal.payload(dict(id=k,rows=rows,hits=hits,pdf=item['mimeType'] in (PDF,'application/vnd.google-apps.document','application/vnd.google-apps.presentation')),aad))
                if safe:
                    record['content']=seal.payload(dict(title=item['name'],modified=item.get('modifiedTime',''),pages=safe),aad+':content')
                sealed[tag]=record
                diagnostics[k]['status']=status if safe else 'screened-no-full-text'
                # Retain earlier public hint IDs only for backward compatibility.
                if k in legacy and item['mimeType'] in (PDF,word):
                    topics[k]=dict(v=item['version'],ts=record['ts'],pdf=item['mimeType']==PDF,hits=hits,words=seal(pages,k+':'+item['version']))
        return status,len(group),doc
    ordered=sorted(groups.values(),key=lambda g:not any(x['id'] in catalog for x in g))
    # Keep the approved set current and rotate other download checks over a day.
    approved=[g for g in ordered if any(x['id'] in catalog for x in g)]
    rest=ordered[len(approved):]
    shard=int(os.environ.get('TUO_SHARD',int(time.time()//21600)%4))
    image_shard=int(time.time()//21600)%16
    def bucket(g,mod):return int(hashlib.sha256(min(x['id'] for x in g).encode()).hexdigest(),16)%mod
    # Newly modified documents take priority across the rotation. The isolated test fixture is always checked.
    from datetime import datetime
    def recent(g):
        for f in g:
            if f.get('name','').startswith('KEINOTEKOINEN FINALIS'):return True
            try:
                age=time.time()-datetime.fromisoformat(f['modifiedTime'].replace('Z','+00:00')).timestamp()
                if 0<=age<86400 and opaque(f['id']) not in sealed:return True
            except (KeyError,ValueError):pass
        return False
    urgent=[g for g in rest if recent(g)][:40]
    urgent_ids={id(g) for g in urgent}
    docs_due=[g for g in rest if id(g) not in urgent_ids and g[0]['mimeType'] not in IMAGES and bucket(g,4)==shard]
    images_due=[g for g in rest if id(g) not in urgent_ids and g[0]['mimeType'] in IMAGES and bucket(g,16)==image_shard]
    # Process changed/missing documents ahead of routine rechecks within a fixed request budget.
    docs_due.sort(key=lambda g:all(opaque(x['id']) in sealed and sealed[opaque(x['id'])].get('content') for x in g))
    images_due.sort(key=lambda g:all(opaque(x['id']) in sealed for x in g))
    ordered=approved+urgent+docs_due[:200]+images_due[:95]
    print('TEST RESULT shard',shard,'groups',len(ordered),'approved',len(approved))
    counts['deferred']=sum(map(len,groups.values()))-sum(map(len,ordered))
    with ThreadPoolExecutor(3) as pool:
        for status,n,doc in pool.map(process,ordered):
            counts[status]+=n
            if doc:docs.append(doc)
    if any(k.startswith('http-403') for k in counts):print('::warning::Drive denied some downloads. Check aggregate reason counts.')
    if len(docs)<len(catalog):print('::warning::Some reviewed documents unavailable. Check source permissions and versions.')
    print('TEST RESULT word indexes',sum(bool(v.get('words')) for v in topics.values()))
    print('TEST RESULT encrypted content documents',sum(bool(v.get('content')) for v in sealed.values()))
    health=dict(checked=int(time.time()),inventory=len(files),indexed=len(set(topics)|{known[k]['id'] for k in sealed if k in known}),content=sum(bool(v.get('content')) for v in sealed.values()),pages=sum(len(v['hits']) for v in topics.values()),counts=dict(counts),requests=1000-limit,reviewed_sources=len(docs),reviewed_passages=sum(len(d['passages']) for d in docs))
    with open(os.path.join(outdir,'health.json'),'w') as stream:json.dump(health,stream,separators=(',',':'))
    print('TEST RESULT topic documents',len(topics),'pages',sum(len(v['hits']) for v in topics.values()))
    with open(os.path.join(outdir,'topics.json'),'w') as stream:
        json.dump(dict(terms=terms,records=topics,sealedRecords=sealed,diagnostics=seal.payload(list(diagnostics.values()),'tuo-diagnostics-v1'),checked=int(time.time())),stream,separators=(',',':'))
    print('TEST RESULT inventory',len(files),'distinct document groups',len(groups),'status',dict(counts))
    print('TEST RESULT reviewed sources',len(docs),'passages',sum(len(d['passages']) for d in docs))
    if 'TUO_SHARD' in os.environ and any(k.startswith('http-403') for k in counts):raise SystemExit('Drive download audit failed')
    return sorted(docs,key=lambda d:d['title'])
try:docs=main()
except Exception:
    print('::error::Incomplete inventory. Keeping last successful deployment; client freshness checks remain active.')
    raise SystemExit(1)
with open(os.path.join(outdir,'bank.json'),'w',encoding='utf-8') as out:
    json.dump(dict(checked=int(time.time()),documents=docs),out,ensure_ascii=False)
