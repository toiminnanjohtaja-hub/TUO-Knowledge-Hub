"""Read the public source into memory only. Do not retain text or print filenames."""
import os,json,urllib.parse,urllib.request,hashlib,time,subprocess,re,sys,unicodedata
secret=os.environ.pop("DRIVE_PUBLIC_KEY")
root="1SEF2-BdoH69qyV8FtQBjdjrWZJWuvBKM"
class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
def api(path,params,binary=False):
    for delay in (0,1,3):
        time.sleep(delay)
        try:
            request=urllib.request.Request('https://www.googleapis.com/drive/v3/files'+path+'?'+urllib.parse.urlencode(params),headers={'X-Goog-Api-Key':secret})
            with urllib.request.build_opener(Direct).open(request,timeout=18) as res:
                data=res.read(4000001)
                if len(data)>4000000:raise ValueError()
                return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code<500 and e.code!=429:raise
        except OSError:pass
    raise ValueError()
def find(parent,name):
    if not re.fullmatch('[A-Za-z0-9_-]+',parent):raise ValueError()
    matches=[]
    query=dict(q="'"+parent+"' in parents and trashed=false",fields="nextPageToken,incompleteSearch,files(id,name,mimeType,version,size,md5Checksum,capabilities(canDownload))",supportsAllDrives='true',includeItemsFromAllDrives='true',pageSize=1000)
    for _ in range(4):
        page=api('',query)
        if page.get('incompleteSearch'):raise ValueError()
        matches.extend(f for f in page['files'] if unicodedata.normalize('NFC',f['name'])==name)
        if not page.get('nextPageToken'):break
        query['pageToken']=page['nextPageToken']
    else: raise ValueError()
    if len(matches)!=1:raise ValueError()
    return matches[0]
def locate():
    folder=find(root,'TUOn ohjaavat dokumentit')
    return find(folder['id'],'Poliittinen ohjelma 2024-2027.pdf')
def check():
    f=locate()
    if not (re.fullmatch('[A-Za-z0-9_-]+',f['id']) and f['mimeType']=='application/pdf' and f['capabilities']['canDownload'] and int(f['size'])<=4000000):raise ValueError()
    raw=api('/'+f['id'],dict(alt='media',supportsAllDrives='true'),True)
    if not raw.startswith(b'%PDF-') or len(raw)!=int(f['size']) or hashlib.md5(raw).hexdigest()!=f['md5Checksum']:raise ValueError()
    print('TEST RESULT source membership and whole PDF verified')
    data=subprocess.run(['prlimit','--as=536870912','--cpu=30','--','pdftotext','-layout','-','-'],input=raw,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=35,env={'PATH':'/usr/bin:/bin'},check=True).stdout.decode()
    pages=[' '.join(p.split()) for p in data.split('\f') if p.strip()]
    if not pages:raise ValueError()
    # Queries are acceptance criteria only. Source text stays in runner memory.
    queries=['22.04.2024','vuoden 2027 loppuun','lainapainotteisuutta','anonyymisti opiskelijanumeroilla','ammattiopintoja']
    hits={q:[i+1 for i,p in enumerate(pages) if q.casefold() in p.casefold()] for q in queries}
    print('TEST RESULT source text search',sum(bool(v) for v in hits.values()),'of',len(hits))
    if not all(hits.values()) or locate()!=f:raise ValueError()
    print('TEST RESULT source revision rechecked; no publication')
try:check()
except Exception:
    print('Source missing, changed, unreadable or incomplete. No publication.')
    sys.exit(1)
