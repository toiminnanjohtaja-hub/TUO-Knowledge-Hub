"""Bounded document extraction. Never log document text or file names."""
import io, re, csv, zipfile, subprocess, unicodedata, time, xml.etree.ElementTree as ET
PDF='application/pdf'
DOCX='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
XLSX='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
PPTX='application/vnd.openxmlformats-officedocument.presentationml.presentation'
EXPORT={'application/vnd.google-apps.document':PDF,'application/vnd.google-apps.spreadsheet':XLSX,'application/vnd.google-apps.presentation':PDF}
TEXT={'text/plain','text/csv','text/tab-separated-values'}
IMAGES={'image/png','image/jpeg','image/tiff','image/webp','image/bmp','image/gif'}
SUPPORTED={PDF,DOCX,XLSX,PPTX,*TEXT,*IMAGES,*EXPORT}
def run(args,data,timeout=40):
    return subprocess.run(['prlimit','--as=805306368','--cpu=35','--']+args,input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=timeout,env={'PATH':'/usr/bin:/bin','OMP_THREAD_LIMIT':'1'},check=True).stdout
def norm(s):
    return ' '.join(unicodedata.normalize('NFC',s).split())
def xml(z,name):
    if z.getinfo(name).file_size>8000000:raise ValueError('large xml')
    data=z.read(name)
    if b'<!' in data.upper():raise ValueError('unsafe xml')
    return ET.fromstring(data)
def tag(node):return node.tag.rsplit('}',1)[-1]
def nodes(root,name):return (x for x in root.iter() if tag(x)==name)
def parse_office(data,mime):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if len(z.infolist())>3000 or sum(x.file_size for x in z.infolist())>80000000:raise ValueError('archive limit')
        if mime==DOCX:
            root=xml(z,'word/document.xml')
            return ['\n'.join(''.join(x.text or '' for x in nodes(p,'t')) for p in nodes(root,'p'))]
        if mime==PPTX:
            names=sorted((x for x in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',x)),key=lambda x:int(re.search(r'\d+',x).group()))
            return ['\n'.join(t.text or '' for t in nodes(xml(z,n),'t')) for n in names]
        shared=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            shared=[''.join(t.text or '' for t in nodes(si,'t')) for si in nodes(xml(z,'xl/sharedStrings.xml'),'si')]
        pages=[]
        names=sorted((x for x in z.namelist() if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',x)),key=lambda x:int(re.search(r'\d+',x).group()))
        for n in names:
            lines=[]
            for row in nodes(xml(z,n),'row'):
                cells=[]
                for c in nodes(row,'c'):
                    v=next((x.text or '' for x in nodes(c,'v')),'')
                    if c.get('t')=='s':v=shared[int(v)]
                    elif c.get('t')=='inlineStr':v=''.join(x.text or '' for x in nodes(c,'t'))
                    if v:cells.append(c.get('r','')+'='+v)
                if cells:lines.append(' | '.join(cells))
            pages.append('\n'.join(lines))
        return pages
def extract_data(data,mime):
    ocr=False
    if mime==PDF:
        if not data.startswith(b'%PDF-'):raise ValueError('invalid pdf')
        pages=run(['pdftotext','-layout','-','-'],data).decode('utf-8','replace').split('\f')
        if pages and not pages[-1].strip():pages.pop()
        if len(pages)>2000:raise ValueError('page limit')
        missing=[i for i,p in enumerate(pages) if len(norm(p))<12]
        # Bound costly OCR; retain usable pages and report partial coverage.
        deadline=time.monotonic()+90
        for i in missing[:24]:
            if deadline-time.monotonic()<3:break
            try:
                img=run(['pdftoppm','-singlefile','-scale-to','2300','-gray','-f',str(i+1),'-l',str(i+1),'-'],data,timeout=min(20,deadline-time.monotonic()))
                if deadline-time.monotonic()<1:break
                result=run(['tesseract','stdin','stdout','-l','fin+swe+eng'],img,timeout=min(35,deadline-time.monotonic())).decode('utf-8','replace')
                if norm(result):pages[i]=result;ocr=True
            except (subprocess.SubprocessError,ValueError):pass
    elif mime in IMAGES:
        pages=[run(['tesseract','stdin','stdout','-l','fin+swe+eng'],data).decode('utf-8','replace')];ocr=True
    elif mime in (DOCX,XLSX,PPTX):pages=parse_office(data,mime)
    elif mime in TEXT:
        if data.startswith((b'\xff\xfe',b'\xfe\xff')):s=data.decode('utf-16')
        else:
            try:s=data.decode('utf-8-sig')
            except UnicodeDecodeError:s=data.decode('cp1252')
        if '\x00' in s:raise ValueError('binary text')
        if mime!='text/plain':
            delimiter='\t' if mime=='text/tab-separated-values' else ','
            if mime=='text/csv':
                try:delimiter=csv.Sniffer().sniff(s[:8192],delimiters=',;\t').delimiter
                except csv.Error:pass
            rows=csv.reader(io.StringIO(s),delimiter=delimiter)
            s='\n'.join(' | '.join(row) for row in rows)
        pages=[s]
    else:raise ValueError('unsupported')
    pages=[norm(p) for p in pages]
    if sum(map(len,pages))>2000000:raise ValueError('text limit')
    status=('empty' if not any(pages) else 'partial' if any(len(p)<12 for p in pages) else 'ocr-readable' if ocr else 'readable')
    return status,pages
# This is a conservative screening layer, not a proof of absence of personal data.
# Full text is NEVER emitted in plaintext by the publisher.
DENY=re.compile(r'(?i)(?:\b(?:luottamuksellinen|salassa\s*pidettävä|henkilötunnus|sairausloma|terveydentila|potilastieto|palkkalaskelma|tilinumero|salasana|api[_ -]?key|private key|confidential|personal identity number|personnummer|sekretess|password)\b|[\w.+-]+@[\w.-]+\.[a-z]{2,}|\b\d{6}[-+A-FYXWVU]\d{3}[0-9A-Z]\b|\bFI\s*\d{2}(?:\s*\d){14}\b|(?:\+358|00358)[\s-]?\d[\d\s-]{6,}|\b(?:04[0-9]|050)\s*[- ]?\d{6,8}\b|-----BEGIN [A-Z ]+ KEY-----)')
def safe_chunks(title,pages):
    if not title or len(title)>220 or DENY.search(title):return {}
    if any(DENY.search(p) for p in pages):return {}
    out={}
    for i,p in enumerate(pages,1):
        # Prefer word boundaries; keep overlap so clauses spanning chunk boundaries remain usable.
        words=p.split()
        chunks=[]
        start=0
        while start<len(words):
            # Bound by actual characters, not just word count: Finnish compounds
            # otherwise made whole 125-word passages silently disappear.
            end=start; length=0
            while end<len(words) and end-start<140:
                size=len(words[end])+(1 if end>start else 0)
                if length+size>1600:break
                length+=size;end+=1
            if end==start:
                start+=1
                continue
            s=' '.join(words[start:end])
            if s and not DENY.search(s):chunks.append(s)
            if end==len(words):break
            start=max(start+1,end-15)
        if chunks:out[str(i)]=chunks
    return out
