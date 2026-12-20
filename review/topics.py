"""Closed vocabulary. Never serialize input strings, file names or Drive credentials."""
import re
terms="""talousarvio tilinpäätös talousohjesääntö toimintasuunnitelma toimintakertomus strategia hallintosääntö johtosääntö vaaliohjesääntö ohjesääntö säännöt sääntömuutos edustajistovaalit jäsenmaksu jäsenyys jäsenpalvelut opiskelijakortti opiskelijakunta edunvalvonta koulutuspolitiikka sosiaalipolitiikka kansainvälisyys kansainvälistyminen esteettömyys saavutettavuus yhdenvertaisuus tasa-arvo kestävyys ympäristövastuu vastuullisuus viestintä tapahtumat tapahtumasektori tutorointi tuutorointi vertaistutorointi perehdytys tietosuoja tietoturva tietojärjestelmä käyttöoikeudet verkkosivut arkistointi asiakirjahallinto henkilöstö henkilöstöpolitiikka työsuhde työaika työhyvinvointi työsuojelu työehtosopimus vuosiloma palkkaus rekrytointi koulutus opiskelijaliikunta opiskelijaterveydenhuolto opiskeluhyvinvointi opintotuki opintoraha asuminen asumistuki joukkoliikenne opiskelijaruokailu kampus opiskelijaedustaja hallitus edustajisto puheenjohtaja toiminnanjohtaja kokouskutsu päätösvaltaisuus äänestys vaalikelpoisuus keskusvaalilautakunta pöytäkirja esityslista järjestäytymiskokous kevätkokous syyskokous taloushallinto tilintarkastus vastuuvapaus hankinnat matkakorvaus palkkio avustukset yhteistyösopimus kumppanuus alumnitoiminta varainhankinta jäsenhankinta opiskelijakulttuuri""".split()
suffix={'säännöt':'sääntö','tapahtumat':'tapahtum','käyttöoikeudet':'käyttöoikeu','hankinnat':'hankin','avustukset':'avustu','jäsenyys':'jäsenyy','hallitus':'hallitu','äänestys':'äänesty','koulutus':'koulutu','tilinpäätös':'tilinpäätö','saavutettavuus':'saavutettavuu','yhdenvertaisuus':'yhdenvertaisuu'}
prefixes={}
for i,t in enumerate(terms):
    for stem in {t,suffix.get(t,t)}:prefixes.setdefault(stem[:4],[]).append((stem,i))
pattern=re.compile(r'[a-zåäö-]+')
def classify(pages):
    hits={}
    for i,page in enumerate(pages[:2000],1):
        words=set(pattern.findall(page.lower()))
        found={idx for w in words for stem,idx in prefixes.get(w[:4],[]) if w.startswith(stem)}
        if found:hits[str(i)]=sorted(found)
    return hits
