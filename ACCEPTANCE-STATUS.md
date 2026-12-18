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
| A1-tietohaku ilman URL:ää kehotteessa | FAIL | Ei tarkistustunnusta, lukuarvoa, versiota tai lähdeviitettä |
| Diagnostiikka suoralla URL:llä | FAIL | Ei varmennettua sisältöä, ei oikeaa lähdetodistetta |
| Bing-hakunäkyvyys | FAIL (18.12.2026) | CAPTCHA:n suorittamisen jälkeen site:-haku ei palauttanut tuloksia. Ei aukoton todiste indeksin sisällöstä. |
| Bing Webmaster Tools | BLOCKED | Työtilillä vaadittiin organisaation ylläpitäjän suostumus; käyttöoikeutta ei myönnetty |
| GitHub Actions -testijulkaisu | PASS | [Ajo 2](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50204254355): build, deploy ja notify kaikki success |
| HTTP-tarkistus ja IndexNow-varmennustiedosto | PASS | Pilviajo tarkisti molemmat HTML-sivut ja rajatun varmennustiedoston |
| IndexNow-ilmoitus | PASS (lähetys) | 18.12.2026 klo 03.50 EET, HTTP 202 (vastaanotettu, varmennus odottaa). Ei näyttöä indeksoinnista. |
| A2-päivitystesti | PENDING | Suoritetaan vasta A1-haun läpäistyä |
| Drive-synkronointi ja tuotantokäyttö | NOT STARTED | Hyväksyntäportti suljettu |

## Vahvistetut tekniset rajoitteet

- Microsoftin [agenttien lisenssitaulukossa](https://learn.microsoft.com/fi-fi/plugins/prerequisites#agent-capabilities-and-licensing-models) verkkohaku ja rajattu verkkohaku ovat käytettävissä Copilot Chatissa ilman käyttöperusteista laskutusta; SharePoint ja Copilot connectors eivät ole samalla tavoin käytettävissä.
- Microsoftin [verkkohakudokumentaation](https://learn.microsoft.com/en-us/copilot/plan/manage-public-web-access) mukaan verkkohaku perustuu Bing-hakupalveluun. Agentin vastaus ei osoita, että sivu olisi Bingin indeksissä.
- [IndexNow](https://www.indexnow.org/documentation) voi ilmoittaa muuttuneista URL:eista. Ilmoituksen hyväksyminen ei ole todiste indeksoinnista. Projektipolkuun rajattu avaimen sijainti on mahdollinen; varmennusavainta tai sen sijaintia ei tallenneta julkiseen Git-lähdehistoriaan.
- Projektisivuston `robots.txt` ei ole domainin juuritason robots-tiedosto. Tuotantoratkaisuun on valittava tähän sopiva indeksointimalli ilman muiden repositorioiden muuttamista.

## Seuraava hyväksyntätesti

IndexNow on saanut kahden testisivun URL-ilmoituksen. Odota hakupalvelun indeksointia; tarkista Bingin hakunäkyvyys myöhemmin ja testaa A1 uudessa testagentin keskustelussa. Sivupäivitys käynnistää uuden ilmoituksen automaattisesti vain main-haaran testihakemiston sisältömuutoksesta. Kirjaa havaitut URL:t, aito lähdeviite ja tarkat arvot. Jos A1 läpäisee, suorita A2-päivitystesti TEST-PROTOCOL.md:n mukaisesti. Älä muuta testagentin ohjeita tai kerro vastauksia kehotteissa. Jos haku ei edelleenkään toimi, selvitä maksuton indeksointimenettely, rajatun verkkolähteen toiminta ja mahdollinen tenantin verkkohakupolitiikka ennen tuotantovaihetta.

Ei maksullista tilausta, kokeilua, Drive-aineiston julkaisua tai muutoksia TUO-OS-, TJ-OS- tai muihin Copilot-agentteihin.

## Pilviajon havainnot

- [Ensimmäinen ajo](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50204101607) keskeytyi ennen julkaisua liian tiukan suomenkielisen testimerkinnän tarkistuksen vuoksi. Korjaus tehtiin ja toinen ajo läpäisi kaikki kolme työvaihetta.
- Tavalliset ubuntu-latest-palvelimet; viralliset GitHub Actions -riippuvuudet kiinnitetty varmennettuihin commit-tunnisteisiin. Ei Drive-integraatiota eikä maksullista palvelua.
- IndexNow-tunnisteen julkinen, projektipolun sisäinen varmennustiedosto on protokollan edellytys. Tunniste ei ole tilin API-avain eikä sisällä oikeuksia asiakirjoihin. Arvo ei ole lähdekoodissa; julkaisuartifaktin säilytys yksi päivä. Tuotannon API-avaimet käsitellään erillisinä salaisuuksina.
