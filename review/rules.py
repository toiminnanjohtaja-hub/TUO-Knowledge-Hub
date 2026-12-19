"""Read-only candidate screening. No source text, titles or IDs leave the runner."""
import os, json, urllib.request, urllib.parse, time, re, subprocess, hashlib, unicodedata, sys
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
key=os.environ.pop('DRIVE_PUBLIC_KEY')
limit=950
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
        time.sleep(0.35+attempt**2)
        try:
            with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url,headers=h),timeout=18) as res:
                b=res.read(12000001)
                if len(b)>12000000: raise ValueError()
                return b if media else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code<500 and e.code!=429: raise
        except OSError: pass
    raise ValueError()
def children(f):
    opts=dict(q="'"+f['id']+"' in parents and trashed=false",supportsAllDrives='true',includeItemsFromAllDrives='true',pageSize=1000,fields='nextPageToken,incompleteSearch,files(id,name,mimeType,resourceKey,size,md5Checksum,capabilities(canDownload))')
    out=[]
    while True:
        r=get(f,opts)
        if r.get('incompleteSearch'): raise ValueError()
        out.extend(r['files'])
        if not r.get('nextPageToken'):return out
        opts['pageToken']=r['nextPageToken']
def fold(s):
    return ''.join(x for x in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(x))
def read(f):
    try:
        if f['mimeType']!='application/pdf' or not f.get('capabilities',{}).get('canDownload') or not 0<int(f['size'])<=12000000:return 'review'
        b=get(f,dict(alt='media',supportsAllDrives='true'),True)
        if not b.startswith(b'%PDF-') or len(b)!=int(f['size']) or hashlib.md5(b).hexdigest()!=f['md5Checksum']:return 'review'
        run=subprocess.run(['prlimit','--as=536870912','--cpu=20','--','pdftotext','-layout','-','-'],input=b,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=25,env={'PATH':'/usr/bin:/bin'},check=True)
        s=' '.join(fold(run.stdout.decode()).split())
        if len(s)<100:return 'review'
        if re.search(r'(?:voimaan.{0,90}0?1\.\s*0?1\.\s*2027|0?1\.\s*0?1\.\s*2027.{0,90}voimaan)',s):return 'candidate'
        return 'date_only' if '2027' in s else 'no_match'
    except Exception:return 'review'
def main():
    folders=[dict(id='1SEF2-BdoH69qyV8FtQBjdjrWZJWuvBKM')]
    seen=set()
    files={}
    with ThreadPoolExecutor(5) as pool:
        while folders:
            batch=folders[:5]
            folders=folders[5:]
            for rows in pool.map(children,batch):
                for f in rows:
                    if f['id'] in seen:continue
                    seen.add(f['id'])
                    if f['mimeType']=='application/vnd.google-apps.folder':folders.append(f)
                    elif 'saant' in fold(f['name']) or 'saann' in fold(f['name']):files[f['id']]=f
        if not files:raise ValueError()
        results=list(pool.map(read,files.values()))
    print('TEST RESULT rule candidates:',len(files),{k:results.count(k) for k in ('candidate','date_only','no_match','review')})
    print('No automatic validity decision or publication.')
try:main()
except Exception:
    print('Incomplete scan. No publication.')
    sys.exit(1)
