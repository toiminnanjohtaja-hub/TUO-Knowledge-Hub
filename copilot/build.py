import json,zipfile,struct,zlib,urllib.request
from pathlib import Path
base='https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/'
def png(n,outline):
 def chunk(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d))
 def pix(x,y):
  if (n//4<=x<3*n//4 and n//4<=y<n//3) or (n*5//12<=x<n*7//12 and n//4<=y<3*n//4):return bytes([255]*4)
  return bytes(4) if outline else bytes([14,94,93,255])
 data=b''.join(bytes(1)+b''.join(pix(x,y) for x in range(n)) for y in range(n))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data))+chunk(b'IEND',b'')
name='TUO Knowledge API Test'
desc='Lukee kaksi kuvitteellista testitietuetta suoraan TUO Knowledge Hubista.'
notice='https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/blob/main/copilot/NOTICE.md'
app={'$schema':'https://developer.microsoft.com/json-schemas/teams/v1.24/MicrosoftTeams.schema.json','manifestVersion':'1.24','version':'1.0.0','id':'b2f7ed29-c06c-4c62-9480-5ef511557890','developer':dict(name='TUO',websiteUrl=base,privacyUrl=notice+'#privacy',termsOfUseUrl=notice+'#terms'),'name':{'short':name},'description':{'short':desc,'full':desc+' Vain tekniseen testaukseen.'},'icons':dict(color='color.png',outline='outline.png'),'accentColor':'#0E5E5D','copilotAgents':{'declarativeAgents':[dict(id='tuoTest',file='agent.json')]},'validDomains':['toiminnanjohtaja-hub.github.io']}
agent={'$schema':'https://developer.microsoft.com/json-schemas/copilot/declarative-agent/v1.6/schema.json','version':'v1.6','name':name,'description':desc,'instructions':'Kutsu getTestRecords jokaisessa tietokyselyssä. Käytä vain sen tämänhetkistä vastausta. Anna kummankin tietueen nimi, tunnus, lukuarvo, versio ja vastaava source-linkki. Merkitse tiedot keinotekoisiksi. Jos haku ei onnistu tai versiot eroavat, ilmoita että tietoja ei voida vahvistaa. Älä käytä muistia.','actions':[dict(id='tuoAPI',file='plugin.json')]}
plugin=dict(schema_version='v2.4',name_for_human='TUO Test',namespace='tuotest',description_for_human=desc,description_for_model='Read both synthetic TUO records for every question.',functions=[dict(name='getTestRecords',description='Get current synthetic records without parameters.')],runtimes=[dict(type='OpenApi',auth=dict(type='None'),spec=dict(url='openapi.json'),run_for_functions=['getTestRecords'])])
fields={k:dict(type='integer' if k=='value' else 'string') for k in ['name','code','value','version','source']}
schema=dict(type='object',required=['synthetic','records'],properties=dict(synthetic=dict(type='boolean'),records=dict(type='array',items=dict(type='object',required=list(fields),properties=fields))))
op=dict(operationId='getTestRecords',summary='Read both current TUO test records',responses={'200':dict(description=desc,content={'application/json':{'schema':schema}})})
api=dict(openapi='3.0.3',info=dict(title=name,version='1.0.0'),servers=[dict(url=base.rstrip('/'))],paths={'/test.json':dict(get=op)})
with urllib.request.urlopen(base+'test.json',timeout=25) as res:
 assert res.headers.get_content_type()=='application/json'
 data=json.load(res)
assert data['synthetic'] is True and len(data['records'])==2
for i,r in enumerate(data['records']):
 assert set(r)==set(fields) and r['source']==base+['','probe/'][i]
 with urllib.request.urlopen(r['source'],timeout=20) as res:page=res.read().decode()
 assert all('>'+str(r[k])+'<' in page for k in ['code','value','version'])
assert len(set(r['version'] for r in data['records']))==1
print('TEST RESULT public JSON and both HTML sources agree')
with zipfile.ZipFile('TUO-Knowledge-API-Test.zip','w') as z:
 for k,v in [('manifest',app),('agent',agent),('plugin',plugin),('openapi',api)]:z.writestr(k+'.json',json.dumps(v,ensure_ascii=False,indent=2))
 z.writestr('color.png',png(192,False))
 z.writestr('outline.png',png(32,True))
