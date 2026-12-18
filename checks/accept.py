from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, csv, io, os
from PIL import Image,ImageDraw,ImageFont
from docx import Document
from pptx import Presentation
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
    p=Presentation()
    p.slides.add_slide(p.slide_layouts[0]).shapes.title.text=sample
    p.save('show.pptx')
    im=Image.new('RGB',(1400,350),'white')
    ImageDraw.Draw(im).text((90,85),sample,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',96),fill='black')
    im.save('scan.pdf',resolution=200)
    assert not run('pdftotext','scan.pdf','-').strip()
    for name in ['test.txt','test.csv','word.docx','word.pdf','table.xlsx','show.pptx','scan.pdf']:
        result=read(name)
        assert all(t in result for t in sample.split()),name
        print('TEST RESULT passed',name)
