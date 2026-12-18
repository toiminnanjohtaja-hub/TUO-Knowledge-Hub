from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, csv, io, os
from PIL import Image,ImageDraw,ImageFont
from docx import Document
import zipfile
from openpyxl import Workbook

def run(*args):
    return subprocess.run(args,timeout=60,check=True,capture_output=True).stdout.decode()

def read(p):
    p=Path(p)
    if p.suffix=='.txt': return p.read_text(encoding='utf-8-sig')
    if p.suffix=='.csv':
        return '\n'.join('\t'.join(row) for row in csv.reader(io.StringIO(p.read_text(encoding='utf-8-sig'))))
    if p.suffix in ('.doc','.docx','.xls','.xlsx','.ppt','.pptx'):
        run('libreoffice','-env:UserInstallation='+Path('profile').resolve().as_uri(),'--headless','--convert-to','pdf',str(p))
        p=Path(p.stem+'.pdf')
    if p.suffix!='.pdf':raise ValueError('unsupported')
    pages=int(next(x.split(':')[1] for x in run('pdfinfo',str(p)).splitlines() if x.startswith('Pages:')))
    if not 0<pages<=100:raise ValueError('review')
    out=[]
    for i in range(1,pages+1):
        args=['-f',str(i),'-l',str(i)]
        text=run('pdftotext','-layout',*args,str(p),'-').strip()
        if not text:
            run('pdftoppm',*args,'-scale-to','2600','-png','-singlefile',str(p),'ocr')
            text=run('tesseract','ocr.png','stdout','-l','fin+swe+eng','--psm','6').strip()
        if not text:raise ValueError('unreadable')
        out.append(text)
    return '\n'.join(out)

with TemporaryDirectory() as tmp:
    os.chdir(tmp)
    os.environ['LC_ALL']='C'
    sample='TURKU 4826'
    Path('test.txt').write_text(sample)
    Path('test.csv').write_text('Testi,Arvo\nTURKU,4826')
    d=Document()
    d.add_heading('Testi',1)
    d.add_paragraph(sample)
    d.save('word.docx')
    w=Workbook()
    w.active.append(['TURKU',4826])
    w.save('table.xlsx')
    with zipfile.ZipFile('show.odp','w') as z:
        z.writestr('mimetype','application/vnd.oasis.opendocument.presentation')
        z.writestr('META-INF/manifest.xml','<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.presentation"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>')
        z.writestr('content.xml','<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"><office:body><office:presentation><draw:page draw:name="Test"><draw:frame svg:x="2cm" svg:y="2cm" svg:width="10cm" svg:height="3cm"><draw:text-box><text:p>TURKU 4826</text:p></draw:text-box></draw:frame></draw:page></office:presentation></office:body></office:document-content>')
    run('libreoffice','--headless','--convert-to','pptx','show.odp')
    im=Image.new('RGB',(1400,350),'white')
    ImageDraw.Draw(im).text((90,85),sample,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',96),fill='black')
    im.save('scan.pdf',resolution=200)
    assert not run('pdftotext','scan.pdf','-').strip()
    for name in ['test.txt','test.csv','word.docx','word.pdf','table.xlsx','show.pptx','scan.pdf']:
        result=read(name)
        assert all(t in result for t in sample.split()),name
        print('TEST RESULT passed',name)
