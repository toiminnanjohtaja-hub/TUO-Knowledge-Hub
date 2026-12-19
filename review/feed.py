"""Only publish individually reviewed text spans matching their full digest."""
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
    reviewed={"8347c2a7eb52864cb62d732d942952090577fa1d4c8a5a9917c864549cc867b9":5,"d6fef218d95e8e2e320588cb0e6358dbb4976d7cd6e06c6c84483e159585030c":3,"02e01f52121f0d63e61a2f21835c4a0ad54940286c51076345a41e476fdbcea2":6,"978f421ac6de0f41fa013ea627e598d80c04e92fe63cc6240bcd69578659d025":8,"be87fd7fbea7f63bdf83b9e092eedc53f779e4fd626fc51b823498b840f9782b":7,"be3c32996c926e8d00687b9e5443de9c2dd9a6fb63b1d75b902c2c89d19c2926":7,"e083490986f023abe920c1891dd02eeb69bb4ce2f8e0ba6b7f5f736526cb60b1":6,"18ae280ceb128776c210c8af0b69b91a11cca43e69b55dc120b35eb2b839e826":8,"c28375996da15c1c896e31bdab7f7b926a4b2dcb4c0ee665fb181e3f1c02191e":6,"db80d1448c43b8941a73cd385bb85dbd87069611bfb4157f56bc1ced2e9e93d8":6,"af084b2e0b815343af2b3d292fd07cf43eaf132f1197228d3f24f1453e6ea391":7,"c2307d20500287c296f2c90f21eb9e3c853f312c0c128c700c6bd6651adda910":8,"01c26049b650dc8c8873f6c8b93777f558e72b23cf6ad953395a9fe3ace13f14":9,"ab535e3d083337774d1d884333a53dd19bfdabd575e301f32e42429a30e94282":9,"d40cb920a112ca5d252ab2e5cef3d3b6368597c82254acecbb8f5a71b7989b69":8,"d39acaca3c5ed54aeb425a6b222840ed5b28fe0d7cce8427fcd6d34ba47be88d":7,"8994cce0232b09f8ac42ce351e1add0806fbc708546c882359a9f0551a36d732":8,"51f4fd2e03d437ee28c1e84f104a9b68ae0f2ec375c2a76d8da757a2e18ddb56":12,"1634934e6289248cc242bc901915818e81a4213f38e4197d4604133a1e8e3629":7}
    found={}
    for number,page in enumerate(pages,1):
        words=unicodedata.normalize("NFC",page).split()
        for size in set(reviewed.values()):
            for start in range(len(words)-size+1):
                line=' '.join(words[start:start+size])
                digest=hashlib.sha256(line.encode()).hexdigest()
                if digest in reviewed:found[digest]=dict(page=number,text=line)
    print('TEST RESULT matching approved passages',len(found),'of',len(reviewed))
    if not set(list(reviewed)[-2:]).issubset(found) or 'be3c32996c926e8d00687b9e5443de9c2dd9a6fb63b1d75b902c2c89d19c2926' not in found or locate()!=f or f['id']!='1AOeItQmJZUX3AzRrQWoXUa5IUCvV3uft':raise ValueError()
    return dict(title='TUOn poliittinen ohjelma 2024–2027',source='https://drive.google.com/file/d/'+f['id']+'/view',revision=str(f['version']),passages=[found[k] for k in reviewed if k in found])
try:
    doc=check()
except Exception:
    doc=None
    print('::warning::Source not verified. Excerpts withheld.')
with open(os.path.join(os.environ['RUNNER_TEMP'],'material.json'),'w',encoding='utf-8') as out:
    json.dump(dict(checked=int(time.time()),documents=[doc] if doc else []),out,ensure_ascii=False)
