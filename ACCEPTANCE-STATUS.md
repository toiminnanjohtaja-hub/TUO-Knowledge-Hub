# Hyväksyntätilanne – 18.12.2026

**Tuotantolupa: NO-GO.** Älä julkaise varsinaista Drive-materiaalia tai muuta olemassa olevia Copilot-agentteja.

| Tarkistus | Tulos | Todiste |
|---|---|---|
| Julkinen erillisrepo | PASS | Public-tila GitHubissa, main-haara |
| GitHub Pages | PASS | HTTPS, GitHub Actions -artifaktijulkaisu; molempien sivujen sisältö tarkistettu pilviajossa |
| Etusivun valmiiksi renderöity HTML | PASS | A1-testitietue luettavissa |
| Erillinen alisivu | PASS | /probe/ A1-testitietue luettavissa |
| Copilot Chat Basic/Education | PASS (agentin luonti) | Aktiivinen käyttöliittymä: Copilot Chat (perus) |
| Agentin verkkolähteen hyväksyntä | PASS | Pages-URL lisättiin testagentin tietoihin |
| Agentin julkaisu | PASS | TUO Knowledge Test luotu, yksityinen |
| A1-tietohaku ilman URL:ää kehotteessa | FAIL | Uusittu ennen ja jälkeen Webmaster-varmennuksen: kumpaakaan testitietuetta ei löydetty, ei lähdeviitettä. Copilotin lähdepaneeli todensi aiemman verkkohakukyselyn ja uusintahaun hakusanat. |
| Diagnostiikka suoralla URL:llä | FAIL | Ei varmennettua sisältöä, ei oikeaa lähdetodistetta |
| Bing-hakunäkyvyys | PENDING (18.12.2026) | Sekä site:- että url:-haku tulokseton; Webmaster URL Inspection: molemmat URL:t discovered but not crawled. |
| Bingbotin Live URL -testit | PASS | 18.12.2026 04.01 ja 04.03 EET: molemmilla URL can be indexed by Bing; No SEO/GEO issues found. Laatutarkastukset ja varsinainen indeksointi vielä avoinna. |
| Sitemap | PASS (käsittely) | Webmaster Tools 18.12. iltapäivällä – Success, 2 löydettyä URL-osoitetta. |
| Suorat URL-indeksointipyynnöt | PASS (lähetys) | Molemmat sivut vastaanotettu; Indexing requested. 100 URL:n päiväkohtaisesta kiintiöstä käytetty 2. |
| Tallennettu agenttiasetus | PASS | Avattu julkaistun TUO Knowledge Test -agentin Määritä-välilehti; oikea projektin Pages-URL tallessa ja verkkohaku käytössä. Muut agentit koskemattomia. |
| Bing Webmaster Tools | PASS | Microsoft-työtilin admin-suostumusreitti hylätty; TUOn Google-työtilin tavallinen kirjautuminen (perusprofiili ja sähköposti, ei Drive-oikeutta) onnistui. Projektipolku varmennettu HTML-meta-todisteella. |
| GitHub Actions -testijulkaisu | PASS | [Ajo 2](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50204254355) ja [automaattinen ajo 3](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50205578986): build, deploy ja notify kaikki success |
| HTTP-tarkistus ja IndexNow-varmennustiedosto | PASS | Pilviajo tarkisti molemmat HTML-sivut ja rajatun varmennustiedoston |
| IndexNow-ilmoitus | PASS (lähetys) | 18.12.2026 klo 03.50 EET HTTP 202, klo 03.59 EET HTTP 200 (onnistunut lähetys). Ei näyttöä indeksoinnista. |
| A2-päivitystesti | PENDING | Suoritetaan vasta A1-haun läpäistyä |
| Drive-synkronointi ja tuotantokäyttö | NOT STARTED | Hyväksyntäportti suljettu |

## Vahvistetut tekniset rajoitteet

- Microsoftin [agenttien lisenssitaulukossa](https://learn.microsoft.com/fi-fi/plugins/prerequisites#agent-capabilities-and-licensing-models) verkkohaku ja rajattu verkkohaku ovat käytettävissä Copilot Chatissa ilman käyttöperusteista laskutusta; SharePoint ja Copilot connectors eivät ole samalla tavoin käytettävissä.
- Microsoftin [verkkohaku- ja tietolähdedokumentaation](https://learn.microsoft.com/en-us/microsoft-365-copilot/extensibility/knowledge-sources) mukaan rajatun verkkolähteen sisällön haku käyttää Bingin indeksiä, ei suoraa käyttöä lähteen taustajärjestelmään. Agentin vastaus ei osoita, että sivu olisi Bingin indeksissä.
- [IndexNow](https://www.indexnow.org/documentation) voi ilmoittaa muuttuneista URL:eista. Ilmoituksen hyväksyminen ei ole todiste indeksoinnista. Projektipolkuun rajattu avaimen sijainti on mahdollinen; varmennusavainta tai sen sijaintia ei tallenneta julkiseen Git-lähdehistoriaan.
- Projektisivuston `robots.txt` ei ole domainin juuritason robots-tiedosto. Tuotantoratkaisuun on valittava tähän sopiva indeksointimalli ilman muiden repositorioiden muuttamista.

## Seuraava hyväksyntätesti

IndexNow on saanut kahden testisivun URL-ilmoituksen. Odota hakupalvelun indeksointia; tarkista Bingin hakunäkyvyys myöhemmin ja testaa A1 uudessa testagentin keskustelussa. Sivupäivitys tai testin työnkulkutiedoston muutos main-haarassa käynnistää automaattisen julkaisun ja ilmoituksen. Bing Webmaster -omistajuustodiste säilyy jokaisessa julkaisussa. Kirjaa havaitut URL:t, aito lähdeviite ja tarkat arvot. Jos A1 läpäisee, suorita A2-päivitystesti TEST-PROTOCOL.md:n mukaisesti. Älä muuta testagentin ohjeita tai kerro vastauksia kehotteissa. Jos haku ei edelleenkään toimi, selvitä maksuton indeksointimenettely, rajatun verkkolähteen toiminta ja mahdollinen tenantin verkkohakupolitiikka ennen tuotantovaihetta.

Ei maksullista tilausta, kokeilua, Drive-aineiston julkaisua tai muutoksia TUO-OS-, TJ-OS- tai muihin Copilot-agentteihin.

## Pilviajon havainnot

- [Ensimmäinen ajo](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50204101607) keskeytyi ennen julkaisua liian tiukan suomenkielisen testimerkinnän tarkistuksen vuoksi. Korjaus tehtiin ja toinen ajo läpäisi kaikki kolme työvaihetta.
- Tavalliset ubuntu-latest-palvelimet; viralliset GitHub Actions -riippuvuudet kiinnitetty varmennettuihin commit-tunnisteisiin. Ei Drive-integraatiota eikä maksullista palvelua.
- IndexNow-tunnisteen julkinen, projektipolun sisäinen varmennustiedosto on protokollan edellytys. Tunniste ei ole tilin API-avain eikä sisällä oikeuksia asiakirjoihin. Arvo ei ole lähdekoodissa; julkaisuartifaktin säilytys yksi päivä. Tuotannon API-avaimet käsitellään erillisinä salaisuuksina.

## Uusintatestin johtopäätös (18.12.2026)

- Bing Webmaster Toolsin virallinen URL Inspection vahvisti molempien sivuston URL:ien olevan löydettyjä, mutta ei vielä indeksoituja. Live URL -testi vahvisti molempien olevan indeksointikelpoisia; hakukoneen laatupäätös ei ole testin hallinnassa.
- Julkiseen GitHub-repoon lisätty Pages-osoite sen verkkosivuksi README-linkin lisäksi. Ei keinotekoisia backlinkkejä.
- Varmennustodiste `BING_SITE_VERIFICATION` on sivustokohtainen julkinen meta-tunniste, joka sijoitetaan vain rakennettuun HTML-sivuun. Ei tilin API-avaimen tai asiakirjojen käyttöoikeutta. Google-kirjautuminen ei myöntänyt Drive-oikeuksia.
- Ei Windows-, Microsoft 365- tai Google Workspace -järjestelmänvalvojan oikeuksia. Tämä on sitova tuotantohyväksynnän vaatimus yhdessä maksuttomuuden kanssa.
- Seuraava portti: Bingin todellinen indeksointi ja A1-haku lähdeviitteineen. Sen jälkeen A2-versiopäivityksen testaus. Vasta onnistuneiden testien jälkeen Drive-tuotantosynkronointi.

## Iltapäivän uusintatesti 18.12.2026

Molemmat A1-sivut avautuivat paikallisessa Chromessa ja niiden tunnukset, lukuarvot ja versiot olivat luettavissa. Bing käsitteli sivustokartan onnistuneesti ja löysi molemmat osoitteet. Kummankin yksittäinen indeksiraportti näytti edelleen tilaa **Discovered but not crawled**. Bingin julkinen sivustohaku ei tuottanut osumia.

TUO Knowledge Test ei löytänyt kummankaan sivun arvoja uudessa keskustelussa. Jatkokoe suorilla URL-osoitteilla ei myöskään tuottanut arvoja tai sisältöön perustuvia lähdeviitteitä. A1 ei läpäissyt testiä. A2 ja Drive odottavat.
