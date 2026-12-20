import base64,zlib,os,json,re
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
pub=serialization.load_pem_public_key(b"""-----BEGIN PUBLIC KEY-----
MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAiSnKot7/NfUrTfXGd8zk
MzA462bM824Tvo0v8KCSAyP2OKcEz5mSa5LdFOxtezfaqvXWa+4c2r12qMCWup9P
UMpaW49SaEH8gbp/fQR9MV72kEFFTRCIENfC9L86Rp0GwCxf+PdwaXNxA8Llu1Dw
LUWCu2Xr3/f1ZgR2edsUWXE0IwvG1WxGwWUKTnSmggvvEWo5jtXkpr5xWQlM/G1e
fG5YLMA1IXOLf1EhS669rLu6olh+etCNTWcSMxA5EfRJXNIcNNNJ6Kyz3A5FL4qh
bhaRBPsKG6QuKl/2XYd1jkE0e0J/bhB7CnWc+RtIGejnGK7jxWY3VjaZW4pO+QVn
UC51LpnWsRnS4P/fB3hEXpLdSdlM79WUCBlj0rQh1XydQ5B4umLvF3MKknqJ4yok
R3OBkFFksoXtdoxhqR/VHOZBLYY82HI1BlNTJYIXFWH8h1VPNA9aI5lpHSvDSfnh
SfCR+QR0HHtjvNKlmthPc2dhxccHOvqTbMu+RdsD3SXtAgMBAAE=
-----END PUBLIC KEY-----
""")
def encode(raw):return base64.b64encode(raw).decode()
def batch():
    key=os.urandom(32)
    wrap=pub.encrypt(key,padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
    def seal(pages,doc):
        rows={}
        for i,page in enumerate(pages[:2000],1):
            words=sorted(set(re.findall(r'(?<![\w@.])[a-zåäö]{4,40}(?![\w@.])',page.lower())))
            if words:rows[i]=' '.join(words)
        if not rows:return None
        nonce=os.urandom(12)
        plain=zlib.compress(json.dumps(rows,ensure_ascii=False).encode(),6)
        return [encode(wrap),encode(nonce),encode(AESGCM(key).encrypt(nonce,plain,doc.encode()))]
    def payload(value,aad):
        nonce=os.urandom(12)
        plain=zlib.compress(json.dumps(value,ensure_ascii=False,separators=(',',':')).encode(),6)
        return [encode(wrap),encode(nonce),encode(AESGCM(key).encrypt(nonce,plain,aad.encode()))]
    seal.payload=payload
    return seal
