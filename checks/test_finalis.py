import sys, io, zipfile, unittest
sys.path.insert(0,'review')
from extractor import *
class Extraction(unittest.TestCase):
    def archive(self,items):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:
            for n,v in items.items():z.writestr(n,v)
        return buf.getvalue()
    def test_text(self):
        self.assertEqual(extract_data('Kuvitteellinen määräys: neljä henkilöä'.encode(),'text/plain')[1],['Kuvitteellinen määräys: neljä henkilöä'])
    def test_csv(self):
        self.assertIn('Laji | Summa',extract_data(b'Laji,Summa\nKoe,123','text/csv')[1][0])
    def test_finnish_csv_and_utf16(self):
        _,pages=extract_data('Laji;Summa\nKoe;123'.encode('utf-16'),'text/csv')
        self.assertIn('Laji | Summa',pages[0])
        self.assertIn('Koe | 123',pages[0])
        self.assertEqual(extract_data('Kuvitteellinen teksti'.encode('utf-16'),'text/plain')[1],['Kuvitteellinen teksti'])
    def test_docx(self):
        d=self.archive({'word/document.xml':'<document><p><r><t>Rivien sisältö</t></r><r><t> jatkuu</t></r></p></document>'})
        self.assertEqual(extract_data(d,DOCX)[1],['Rivien sisältö jatkuu'])
    def test_pptx(self):
        d=self.archive({'ppt/slides/slide2.xml':'<slide><t>Toinen sivu</t></slide>','ppt/slides/slide1.xml':'<slide><t>Ensimmäinen sivu</t></slide>'})
        self.assertEqual(extract_data(d,PPTX)[1],['Ensimmäinen sivu','Toinen sivu'])
    def test_xlsx(self):
        d=self.archive({'xl/sharedStrings.xml':'<sst><si><t>Talousarvio</t></si></sst>','xl/worksheets/sheet1.xml':'<worksheet><row><c r="A1" t="s"><v>0</v></c><c r="B1"><v>42</v></c></row></worksheet>'})
        self.assertEqual(extract_data(d,XLSX)[1],['A1=Talousarvio | B1=42'])
    def test_bad_xml(self):
        d=self.archive({'word/document.xml':'<!DOCTYPE foo><document/>'})
        with self.assertRaises(ValueError):extract_data(d,DOCX)
    def test_bad_pdf(self):
        with self.assertRaises(ValueError):extract_data(b'fake',PDF)
    def test_security(self):
        for s in ['Henkilötunnus', 'Luottamuksellinen', 'test@example.invalid','010101-123A','FI12 1234 1234 1234 12','password']:
            self.assertEqual(safe_chunks('Testi',[s]),{})
        self.assertEqual(safe_chunks('Luottamuksellinen',['Tavallinen teksti']),{})
        self.assertEqual(safe_chunks('Testi',['Kuvitteellinen asiakirja'])[str(1)],['Kuvitteellinen asiakirja'])
    def test_chunk_overlap(self):
        words=['sana'+str(i) for i in range(250)]
        result=safe_chunks('Testi',[' '.join(words)])['1']
        self.assertGreaterEqual(len(result),2)
        self.assertTrue(set(result[0].split()) & set(result[1].split()))
    def test_long_finnish_compounds_are_not_dropped(self):
        words=['pitkäyhdyssanatekstintunnistus'+str(i) for i in range(250)]
        result=safe_chunks('Testi',[' '.join(words)])['1']
        self.assertTrue(all(len(x)<=1600 for x in result))
        self.assertEqual(set(words),set(' '.join(result).split()))
    def test_encrypted_payload(self):
        import wordindex, base64, json, zlib
        from cryptography.hazmat.primitives.asymmetric import rsa,padding
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from cryptography.exceptions import InvalidTag
        key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        prior=wordindex.pub
        try:
            wordindex.pub=key.public_key()
            seal=wordindex.batch()
            data={'title':'Keinotekoinen','pages':{'1':['salattu testidata']}}
            wrapped,nonce,cipher=map(base64.b64decode,seal.payload(data,'fixture:1:content'))
            aes=key.decrypt(wrapped,padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
            self.assertEqual(json.loads(zlib.decompress(AESGCM(aes).decrypt(nonce,cipher,b'fixture:1:content'))),data)
            with self.assertRaises(InvalidTag):AESGCM(aes).decrypt(nonce,cipher,b'fixture:2:content')
        finally:wordindex.pub=prior

    def test_scanned_image_ocr(self):
        # Create a completely synthetic PDF using built-in Helvetica,
        # render to a raster image, then test genuine multilingual OCR.
        content=b'BT /F1 30 Tf 50 700 Td (TUO OCR TESTI 2027) Tj ET'
        objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length '+str(len(content)).encode()+b' >>\nstream\n'+content+b'\nendstream']
        data=b'%PDF-1.4\n';offsets=[]
        for i,obj in enumerate(objects,1):
            offsets.append(len(data));data+=str(i).encode()+b' 0 obj\n'+obj+b'\nendobj\n'
        xref=len(data);data+=b'xref\n0 6\n0000000000 65535 f \n'
        data+=b''.join(('%010d 00000 n \n'%x).encode() for x in offsets)
        data+=b'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+str(xref).encode()+b'\n%%EOF\n'
        self.assertIn('TUO OCR TESTI 2027',extract_data(data,PDF)[1][0])
        raster=run(['pdftoppm','-singlefile','-scale-to','2300','-png','-'],data)
        status,pages=extract_data(raster,'image/png')
        self.assertEqual(status,'ocr-readable')
        self.assertIn('OCR',pages[0])
        self.assertIn('2027',pages[0])
        # Embed raster pixels in a PDF with no text layer (a real scan fixture).
        import zlib
        magic,dimensions,maxval,pixels=run(['pdftoppm','-singlefile','-scale-to','1600','-gray','-'],data).split(b'\n',3)
        self.assertEqual((magic,maxval),(b'P5',b'255'))
        width,height=map(int,dimensions.split())
        self.assertEqual(len(pixels),width*height)
        compressed=zlib.compress(pixels)
        image_header=f'<< /Type /XObject /Subtype /Image /Width {width} /Height {height} /ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /FlateDecode /Length {len(compressed)} >>'.encode()
        drawing=b'q 612 0 0 792 0 0 cm /Im0 Do Q'
        objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
            b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>',
            image_header+b'\nstream\n'+compressed+b'\nendstream',
            b'<< /Length '+str(len(drawing)).encode()+b' >>\nstream\n'+drawing+b'\nendstream']
        scan=b'%PDF-1.4\n';offsets=[]
        for i,obj in enumerate(objects,1):
            offsets.append(len(scan));scan+=str(i).encode()+b' 0 obj\n'+obj+b'\nendobj\n'
        xref=len(scan);scan+=b'xref\n0 6\n0000000000 65535 f \n'
        scan+=b''.join(('%010d 00000 n \n'%x).encode() for x in offsets)
        scan+=b'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+str(xref).encode()+b'\n%%EOF\n'
        self.assertFalse(norm(run(['pdftotext','-layout','-','-'],scan).decode()))
        scan_status,scan_pages=extract_data(scan,PDF)
        self.assertEqual(scan_status,'ocr-readable')
        self.assertIn('OCR',scan_pages[0])
        self.assertIn('2027',scan_pages[0])
