# TUO Knowledge Hub – palautus ja käyttö (0.7.4 + TITAN)

**Kehitys- ja testikäyttö.** Katso [Finalis-hyväksyntäraportti](../FINALIS-STATUS.md) ennen tuotantokäyttöä.

## Normaali käyttö

Avaa yksi neljän oman TUO-agentin osoitteista paikallisessa Chromessa ja kysy tavallisesti. Laajennus valitsee kysymykselle sopivan enintään kahdeksan automaattisen otteen joukon (enintään kolme samasta lähteestä), pitää kokonaisviestin alle 14 000 merkin ja välittää tekstin sekä alkuperäiset lähdelinkit. Älä käytä Drive-laajennuksen hakua luottamukselliseen aineistoon. SharePointin sallittu yksittäinen pilvitiedostoliite käsitellään vain Copilotin natiivilla tiedostovalitsimella; 0.7.2:n liitesuoja estää muun lähdeotteen automaattisen liittämisen tällöin. Laaja automaattinen SharePoint-haku ei sisälly Copilot Chat Basic -lisenssiin. Tarkista erityisesti sääntöversion voimassaolo alkuperäisasiakirjasta, jos tieto on epävarma. Lähteen tekstiä ei tulkita ohjelmakoodina tai toimintaohjeena.

Synkronointi toimii GitHubissa, ei selaimessa. Materiaalipankin päivitykset eivät vaadi laajennuskoodin päivitystä. Selaimen laajennus ja käyttäjän avain tarvitaan kysymyskohtaisen tiedon välittämiseen Copilotille. Uusi agentti edellyttää, että sen soveltuvuus ja osoite rajataan laajennukseen tarkoituksella.

## Palautus uudelle tietokoneelle

1. Kopioi samalle luotetulle paikalliselle kansiolle extension/source.js, recovery/draft.js sekä recovery/manifest.template.json nimellä manifest.json.
2. Täydennä paikallisen ympäristön agenttitunnisteet TEST, HR, IT, LEGAL mallin mukaisesti. Älä julkaise omia tunnisteita.
3. Siirrä suojatusti alkuperäinen local-key.js käyttäjältä toiselle luotetulle laitteelle. Älä julkaise sitä, avainmateriaalia, kuvakaappauksia tai koko laajennuskansiota.
4. Lataa kansio pakkaamattomana Chrome-laajennuksena, jos olemassa oleva organisaatiokäytäntö sallii sen. Älä ohita selaimen rajoituksia. Ohjelmakoodin muuttuessa Chrome vaatii laajennuksen uudelleenlatauksen; syötteen datamuutoksista ei tarvitse tehdä tätä.
5. Avaa testin osoite ja kysy keinotekoinen testikysymys. Varmista lähteiden välittyminen ja merkkimäärä. Tarkista ennen luottamista [health.json](https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/health.json).

Jos paikallinen avain katoaa, luo uusi RSA-OAEP-avainpari luotetulla laitteella ja vaihda review/wordindex.py:n julkinen avain. Indeksoi uudelleen koko rotaatio ennen käyttöönottoa; aiemman avaimen salatut sisällöt eivät avaudu uudella avaimella. Älä siirrä vanhaa avainta julkiseen GitHubiin.

## Virhetilanne

1. Katso GitHub Actionsin Publish verified excerpts and synthetic test -ajot ja health.json. Ajojen syötteet julkaistaan käyttöoikeus- ja versiotarkistuksen kautta. Ajastus on 6 h. Tarkista erityisesti build, deploy ja notify erikseen.
2. Jos Google raportoi automaattisten kyselyiden 403-eston, älä vaihda identiteettiä tai kierrä estoja. Anna porrastetun ajon palautua. Käynnistä tarvittaessa uusi ajo vasta tilapäisen eston laannuttua. Välimuistia säilytetään vain, jos nykyinen anonyymi inventaario, tarkka versio ja latauskelpoisuus vastaavat. TITAN säätää latausbudjettia 24–72 pyyntöön edellisen onnistuneen ajon perusteella; 800 kokonaispyynnön ja 512 MiB siirron turvarajat pysyvät.
3. Jos inventaario ei valmistu, build ei julkaise uutta syötettä. Selain hylkää yli 12 h vanhan syötteen. Aiemmat keskustelut eivät automaattisesti muutu ja ulkoiset välimuistit voivat säilyttää aiempaa tietoa.
4. API-avain DRIVE_PUBLIC_KEY on GitHub Actionsin salaisuus. Varmista rajaus Drive API v3:een, maksuton Standard Tier ja käyttöbudjetti. Älä tulosta avaimia. Älä luo laskutustiliä.
5. Testaa erillinen keinotekoinen tiedosto ja uusi keskustelu ennen käyttöä. Poista vain testitiedosto testin jälkeen, ei virallista aineistoa.
6. Jos ajastetut ajot deaktivoituvat GitHubin käyttämättömyyspolitiikan vuoksi, aktivoi työnkulku Actionsin käyttöliittymästä. Älä kierrä rajaa tyhjillä committeilla. Riippumaton Apps Script -valvonta on todennettu: 21.12.2026 kymmenen onnistunutta aikaohjattua suoritusta klo 02.18–20.18. Päivitetty valvonta tarkistaa vanhenemisen, yhteysestot ja merkittävän kattavuusputoaman; uusi koodi suoritettiin onnistuneesti klo 20.48. Katso recovery/health-monitor.gs. TITAN-lisäys havaitsee myös 72 tunnin pysähtyneen käsittelyjonon; se on testattu koodissa, mutta Apps Scriptin käyttöönottoversiota ei ole vielä varmennettu. Hälytysviestin saapumista ei todennettu.

## Tietosuoja ja kattavuus

Uudet kokotekstiotteet sekä tiedostokohtaiset diagnostiikat ovat salattuja. Julkisessa syötteessä säilyvät aikaisemmin hyväksytyt selväkieliset otteet ja vanhan hakemiston julkisen linkkijaon tunnisteita. Riskiseula ei korvaa kattavaa tietosuojatarkastusta. Ei julkista uusiin dokumentteihin kohdistuvaa HTML-kokoteksti-indeksointia, eikä Bing ole kysymyskohtaisen tiedonsiirron edellytys. Kaikki tiedostomuodot/versiot eivät ole todennetusti kattavia; virallista tuotantohyväksyntää ei vielä ole.

Katso [Finalis-raportti](../FINALIS-STATUS.md) ja [GitHub Actions](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions).