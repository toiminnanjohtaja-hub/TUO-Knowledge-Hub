"""Read-only candidate screening. No source text, titles or IDs leave the runner."""
import os, json, urllib.request, urllib.parse, time, re, subprocess, hashlib, unicodedata, sys
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
key=os.environ.pop('DRIVE_PUBLIC_KEY')
limit=1450
lock=Lock()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args): return None
def get(f,query,media=False):
    global limit
    assert re.fullmatch('[a-zA-Z0-9_-]+',f['id'])
    url='https://www.googleapis.com/drive/v3/files'+('/'+f['id'] if media else '')+'?'+urllib.parse.urlencode(query)
    h={'X-Goog-Api-Key':key}
    if f.get('resourceKey'): h['X-Goog-Drive-Resource-Keys']=f['id']+'/'+f['resourceKey']
    for attempt in range(3):
        with lock:
            limit-=1
            if limit<0: raise ValueError()
        time.sleep(0.22+attempt**2)
        try:
            with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url,headers=h),timeout=18) as res:
                b=res.read(24000001)
                if len(b)>24000000: raise ValueError()
                return b if media else json.loads(b)
        except urllib.error.HTTPError as e:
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
                if reason not in ('rateLimitExceeded','userRateLimitExceeded') or attempt==2:raise
                time.sleep(5*(attempt+1))
            elif e.code<500 and e.code!=429: raise
        except OSError: pass
    raise ValueError()
def children(f):
    opts=dict(q="'"+f['id']+"' in parents and trashed=false",supportsAllDrives='true',includeItemsFromAllDrives='true',pageSize=1000,fields='nextPageToken,incompleteSearch,files(id,version,mimeType,resourceKey,size,md5Checksum,capabilities(canDownload))')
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
def parse(f):
    try:
        if not f.get('capabilities',{}).get('canDownload') or not 0<int(f['size'])<=24000000:return 'restricted-or-large',[]
        raw=get(f,dict(alt='media',supportsAllDrives='true'),True)
        if len(raw)!=int(f['size']) or hashlib.md5(raw).hexdigest()!=f['md5Checksum']:return 'mismatch',[]
        if f['mimeType']==pdf:
            if not raw.startswith(b'%PDF-'):return 'invalid',[]
            cmd=['prlimit','--as=536870912','--cpu=20','--','pdftotext','-layout','-','-']
            result=subprocess.run(cmd,input=raw,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=25,env={'PATH':'/usr/bin:/bin'},check=True)
            data=result.stdout.decode().split('\f')
            if data and not data[-1].strip():data.pop()
        else:
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if z.getinfo('word/document.xml').file_size>8000000:return 'large-xml',[]
                xml=z.read('word/document.xml')
                if b'<!' in xml:return 'review-xml',[]
                data=[' '.join(ET.fromstring(xml).itertext())]
        pages=[' '.join(unicodedata.normalize('NFC',p).split()) for p in data]
        if (not pages or not any(pages)) and f['mimeType']==pdf:
            if not pages or len(pages)>20:return 'ocr-review',[]
            env={'PATH':'/usr/bin:/bin','OMP_THREAD_LIMIT':'1'}
            def run(args,data):
                return subprocess.run(['prlimit','--as=805306368','--cpu=30','--']+args,input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=35,env=env,check=True).stdout
            for i in range(len(pages)):
                img=run(['pdftoppm','-singlefile','-scale-to','2300','-gray','-f',str(i+1),'-l',str(i+1),'-'],raw)
                pages[i]=' '.join(run(['tesseract','stdin','stdout','-l','fin+swe+eng'],img).decode().split())
            return ('ocr-review' if all(pages) else 'ocr-incomplete'),[]
        if not pages or not any(pages):return 'ocr-required',[]
        return ('partial' if any(not p for p in pages) else 'readable'),pages
    except urllib.error.HTTPError as e:return 'http-'+str(e.code)+'-'+getattr(e,'safe_reason',''),[]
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
        if f['mimeType'] not in (pdf,word):
            counts['image-held' if f['mimeType'].startswith('image/') else 'other-held']+=1
            continue
        groups.setdefault((f.get('md5Checksum',f['id']),f['mimeType']),[]).append(f)
    docs=[]
    topics={}
    try:
        req=urllib.request.Request('https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/topics.json?check='+str(int(time.time())))
        with urllib.request.build_opener(NoRedirect).open(req,timeout=15) as prev:
            old=json.loads(prev.read(48000000))
        if old['terms']==terms:
            for k,v in old['records'].items():
                f=files.get(k)
                if f and f.get('version')==v['v'] and f.get('capabilities',{}).get('canDownload') and not f.get('resourceKey') and 0<=time.time()-v['ts']<129600:
                    topics[k]=v
    except Exception:print('No usable prior topic index')
    def process(group):
        f=next((x for x in group if x['id'] in catalog),group[0])
        status,pages=parse(f)
        doc=None
        if pages and f['id'] in catalog:
            try:doc=extract(f,pages)
            except Exception:status='verification-failed'
        hits=classify(pages) if pages else {}
        for item in group:
            k=item['id']
            topics.pop(k,None)
            if pages and item.get('version','').isdigit() and item.get('capabilities',{}).get('canDownload') and not item.get('resourceKey') and re.fullmatch('[a-zA-Z0-9_-]+',k):
                topics[k]=dict(v=item['version'],ts=int(time.time()),pdf=item['mimeType']==pdf,hits=hits,words=seal(pages,k+':'+item['version']))
        return status,len(group),doc
    ordered=sorted(groups.values(),key=lambda g:not any(x['id'] in catalog for x in g))
    # Keep the approved set current and rotate other download checks over a day.
    approved=[g for g in ordered if any(x['id'] in catalog for x in g)]
    rest=ordered[len(approved):]
    shard=int(os.environ.get('TUO_SHARD',int(time.time()//21600)%4))
    ordered=approved+[g for g in rest if int(hashlib.sha256(g[0]['id'].encode()).hexdigest(),16)%4==shard]
    print('TEST RESULT shard',shard,'groups',len(ordered),'approved',len(approved))
    counts['deferred']=sum(map(len,groups.values()))-sum(map(len,ordered))
    with ThreadPoolExecutor(3) as pool:
        for status,n,doc in pool.map(process,ordered):
            counts[status]+=n
            if doc:docs.append(doc)
    if any(k.startswith('http-403') for k in counts):print('::warning::Drive denied some downloads. Check aggregate reason counts.')
    if len(docs)<len(catalog):print('::warning::Some reviewed documents unavailable. Check source permissions and versions.')
    print('TEST RESULT word indexes',sum(bool(v.get('words')) for v in topics.values()))
    print('TEST RESULT topic documents',len(topics),'pages',sum(len(v['hits']) for v in topics.values()))
    with open(os.path.join(outdir,'topics.json'),'w') as stream:
        json.dump(dict(terms=terms,records=topics,checked=int(time.time())),stream,separators=(',',':'))
    print('TEST RESULT inventory',len(files),'distinct document groups',len(groups),'status',dict(counts))
    print('TEST RESULT reviewed sources',len(docs),'passages',sum(len(d['passages']) for d in docs))
    if 'TUO_SHARD' in os.environ and any(k.startswith('http-403') for k in counts):raise SystemExit('Drive download audit failed')
    return sorted(docs,key=lambda d:d['title'])
try:docs=main()
except Exception:
    print('::warning::Incomplete inventory. Withholding excerpts.')
    docs=[]
with open(os.path.join(outdir,'bank.json'),'w',encoding='utf-8') as out:
    json.dump(dict(checked=int(time.time()),documents=docs),out,ensure_ascii=False)
