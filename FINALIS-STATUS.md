# PROJECT FINALIS – hyväksyntäraportti

Päiväys 20.12.2026. **NO-GO tuotantoon.** Käytössä olevan paikallisen selaimen laajennus 0.7.0. Ei uudelleenkäynnistettyä projektia eikä muutoksia TUO OS / TJ OS -repoihin.

## Todennetut tulokset

- Copilot Chat (perus), neljä nykyistä TUO-agenttia. Tavallinen kysymys ilman etuliitettä, paikallinen dynaaminen haku ja automaattinen lähetys toimivat todellisessa Chrome-selaimessa. Nykyisiä agenttien muita ohjeita tai lähteitä ei muutettu.
- 20 erillistä keskustelua, 5 sisältökysymystä kussakin. Samat 25 kysymystä jokaiselle neljälle agentille. Koneellinen alustava tarkistus edellytti odotettua vastausilmausta ja oikean alkuperäisen linkin esiintymistä sekä välitetyssä lähdeotteessa että vastauksessa. Tämä ei ole lopullinen manuaalinen sisällön tai sivujen arviointi.
- Läpäisyt: Knowledge Test 21/25, HR & Employment Expert 21/25, IT & Digitalization Expert 22/25, Legal, Governance & Audit 21/25. Yhteensä 85/100. Kaikki 20 keskustelua vastaanottivat automaattisesti lähdeotteet, 5 otetta per viesti; suurin viesti 9 480 merkkiä. Osa tiukoista tarkistuksista jäi läpäisemättä sanamuotojen tai lähdelinkkien vuoksi. Ei 100 erillistä materiaalia koskevaa kysymystä.
- Uusi erillinen keinotekoinen testiasiakirja löytyi aidosta Google Docs -viennistä ja uudessa Copilot-keskustelussa: ALFA / 87321. Muutoksen ja pilvijulkaisun jälkeen BETA / 19462, vanhaa arvoa ei välitetyssä viestissä. Agentti ilmoitti alkuperäislinkin ja rajasi väitteensä lähdeotteeseen, vaikka ei pystynyt avaamaan linkkiä itse. Asiakirja ja tyhjä testikansio siirrettiin roskakoriin; inventaario palautui 1668 tiedostoon. Poiston jälkeen aito uusi Copilot-keskustelu sai automaattiset lähdeotteet ilman vanhaa tai uutta testiarvoa tai poistettua lähdelinkkiä. Agentti vastasi, ettei lukuarvoa, versiota tai alkuperäislinkkiä löydy. PASS.
- Synteettinen regressiotesti: 100 paikallista hakutapausta, salattu syöte, taivutus/synonyymit, 14 000 merkin budjetti, tunnisteiden salaus, muutos/poisto ja häiriöitä. Python-yksikkötestit sisältävät mm. skannatun PDF:n todellisen OCR:n sekä tiedostomuotojen poiminnan. Nämä eivät korvaa laajaa aitoa aineistotestausta.

## Aineistokattavuus

| Tilanne | Inventaario | Indeksoitu | Salattu kokoteksti | Vanhan aihehakemiston sivu-/osio-osumat |
|---|---:|---:|---:|---:|
| Ajo 50662783132 | 1668 | 693 | 169 | 4194 |
| Ajo 50663585137 (testitiedosto mukana) | 1669 | 694 | 170 | 4194 |
| Ajo 50664414503 (muutostesti) | 1669 | 691 | 167 | 4194 |
| Ajo 50665027500 (testitiedosto poistettu) | 1668 | 622 | 98 | 3723 |

Viimeisen tarkistetun julkaisun ajokohtaiset syyt: 1429 jätetty tämän kierroksen käsittelystä (sisältää myös välimuistista hyödynnettävää aineistoa), 117 luettavaa, 1 OCR-luettava, 1 tyhjä, 115 HTTP 403 html_automatedQueries, 2 rajoitettua tai liian suurta, 3 ei-tuettua sovellustyyppiä. 674 Drive-pyyntöä. 7 hyväksyttyä lähdettä, 49 varmennettua otetta. Nämä luokat kuvaavat juuri yhtä rotaatiota, eivät koko inventaarion lopullista läpikäyntiä. Koko pankki ei vielä ole kokotekstihaussa. Uudet tiedostokohtaiset syyt ovat salatussa diagnostiikassa; yksittäisten tiedostojen nimiä tai sisältöjä ei kopioida tähän julkiseen raporttiin. Vanhan hakemiston pages-arvo ei ole koko kokoteksti-indeksin sivumäärä.

403-eston syy on Googlen HTML-vastaus automatisoiduista kyselyistä, ei todettu laskutusraja tai kaikissa tapauksissa asiakirjakohtainen käyttöoikeus. Yhteinen 0,65 s vähimmäisväli, 30 s jäähtyminen tällaisessa estossa ja rajattu Retry-After-käsittely; ei turvarajoitusten kiertoa. Ajo 50665027500: build ja deploy PASS, notify FAIL. Suuri estomäärä on todellinen avoin virhe. Korjaukset 6626f23 ja 961832a säilyttävät tai palauttavat aiemman tarkan version salatun välimuistin vain sen jälkeen, kun nykyinen anonyymi kokonaisinventaario sallii sen. Välimuistin alkuperäistä ikää ei uusita. Ajot 50676040921 ja 50676063616 käynnissä/jonossa raportointiajankohtana; tulos ei vielä ole todennettu.

## Automaation ja tietosuojan rajat

- Synkronointi GitHub Actionsin tavallisella Ubuntu-ajopalvelimella kuuden tunnin välein, Drive API Standard Tier, enintään 1000 pyyntöä/ajo ja enintään 40 min. Dokumentit 4 erässä, kuvat 16 erässä (noin 4 päivää). Uusi/muuttunut aineisto priorisoidaan. Ajastuksen toteutuminen ja kattavuus eivät ole reaaliaikaiset takuut. 
- Nykyinen tiedostoluettelo tarkistetaan joka kierroksella, versio ja latauskelpoisuus myös ennen välimuistin käyttöä. Poistuneet ja muuttuneet tiedostot suodatetaan. Kokonaisinventaarion epäonnistuessa aikaisempi julkaisu jää ja selain hylkää vanhentuneen syötteen yli 12 h. Todellinen käyttöoikeuden peruminen ja täydellinen toipumiskoe vielä tehtävä.
- PDF, skannattu PDF, Word DOCX, Excel XLSX, PowerPoint PPTX, Google Docs/Sheets/Slides, CSV, teksti ja valikoidut kuvamuodot toteutettu. OCR fin, swe, eng; rajallinen skannaus ja tiedostokoko. Vanhoja binäärisiä Office-formaatteja, erikoisformaatteja, resurssiavaimia ja pikakuvakkeita ei ole kattavasti todennettu.
- Uutta tekstisisältöä ei julkaista selväkielisenä Gitiin tai Pagesiin. Salattu syöte AES-GCM/RSA-OAEP, luettava paikallisella suojatulla avaimella. Vanhat erikseen hyväksytyt otteet ja vanhoja julkisen linkkijaon dokumenttitunnisteita jäävät edelleen julkiseen syötteeseen. Automaattinen riskiseula ei takaa kaikkien henkilötietojen tai luottamuksellisen sisällön havaitsemista. Linkkijako ei itsessään tarkoita hakukonejulkaisuoikeutta. Täysi tietosuoja- ja käyttöoikeusauditointi on avoin. Älä käytä tätä luottamukselliselle aineistolle.
- Riippumaton maksuton Apps Script -valvonta luotu, lähdekoodi recovery/health-monitor.gs. Lukee vain health.json, 2 h ajastin, ilmoitus vasta kahden peräkkäisen vian jälkeen. Google OAuth -varoituksesta jatkaminen jäi käyttöliittymän aikakatkaisuun. Ajastinta ja ilmoituksia ei ole todennettu eikä valvontaa saa merkitä aktiiviseksi.
- GitHubin mahdollinen ajastuksen deaktivointi 60 päivän inaktiivisuudesta ei ole ratkaistu automaattisella palautuksella. Ei tyhjiä committeja käyttörajoituksen kiertämiseen. Ei maksullista valvontaa.
- Copilotille kysymyksittäin paikallinen laajennus, ei Bing-riippuvuutta. Käyttö edellyttää paikallista Chromea ja profiilin avainta; tietojen päivitys ei vaadi laajennuksen koodipäivitystä. Microsoftin peruslisenssillä ei ole todennettu palvelinpuolista maksutonta mukautettua tietolähdettä, joka tekisi tämän ilman selainta. Pakkaamattoman laajennuksen koodipäivitys vaatii edelleen uudelleenlatauksen. Ei etäkoodin suorittamista.
- Kustannus nyt 0 € lisäpalveluiden osalta, normaali käyttö ei vaadi ChatGPT Plus -tilausta. Ei laskutustiliä, kokeilua tai järjestelmänvalvojan oikeuksia otettu käyttöön. Palveluehtojen ja käytettävyyden jatkuvuutta ei voida taata.

## Muutokset ja palautus

- 3ffddf7: teksti/Office/OCR; 72e71fc: salaus; 4b4f60f: Drive-kokotekstirotaatio.
- 81dd074: CI ja health.json; 09ef4e9: paikallinen kysymyskohtainen haku; 136e003 ja 75082ce: synteettiset testit.
- e6dc4b9: muuttuneiden lähteiden priorisointi ja salattu diagnostiikka; 53fe4a6: palautusmanifesti; 4a7608a: valvontaskripti.
- 4c7cf7d: Drive-pyyntöjen porrastus; 6626f23, 961832a: tarkkaan versioon sidottu välimuistin säilytys/palautus.

[Toiminnan tila](https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/health.json) · [Ajot](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/workflows/test-pages.yml) · [Palautus](recovery/README.md).

## Lopullinen päätös

**NO-GO.** Neljän agentin aito automaattinen tiedonsiirto, muuttuneen tiedon löytyminen, 0 € arkkitehtuuri ja keinotekoisen aineiston poistuminen inventaariosta ja uudesta Copilot-keskustelusta todennettu. Keskeiset avoimet portit: koko teknisesti luvallisen aineiston kokotekstikattavuus ja dokumenttikohtainen syyraportti, 403-eston toipuminen, 100 erillistä oikean materiaalin hakukysymystä, sivu- ja normiversioiden systemaattinen tarkastus (mukaan lukien 1.1.2027), oikeuksien peruutus, riippumaton monitori sekä luotettava pysyvä ajastus. Ei lupauksia täysin selaimesta riippumattomasta toiminnasta tai jatkuvasta nollahuollosta.


## Jatkokorjaus – 20.12.2026

- 6626f23-ajon tulos: 1668 inventaariossa, 667 indeksoitua, 143 salattua kokotekstiä, 99 HTTP 403 automatisoitua liikennettä koskevaa HTML-vastausta. Rakennus ja julkaisu onnistuivat, valvonta merkitsi virheen.
- 1ce4398 / ac18f9b: kokeiltu Google Drive API:n dokumentoitua OR-yhdistettyä kansiolistausta; todellinen anonyymi rajapinta palautti HTTP 403 insufficientFilePermissions kahden metatietopyynnön jälkeen. Ei laajennettu valtuuksia eikä ohitettu estoja.
- 9e0e814: palattu sallittuun kansiokohtaiseen listaukseen. Sisältölataukset ovat yksi kerrallaan; HTML-liikenne-eston jälkeen koko ajon uudet verkkopyynnöt katkaistaan. Ajankohtainen tarkka Drive-versio ja latauskelpoisuus tarkistetaan ennen vanhan salatun välimuistin hyödyntämistä; poiminta-aika on erillinen metatietojen vahvistusajasta. Muuttumattomia tiedostoja ei ladata jatkuvasti. Suurin siirtobudjetti 512 MiB/ajo, 800 pyyntöä ja koodissa 27 minuutin käsittelyraja, lisäksi työnkulun 40 min aikaraja. Vanhat selväkieliset approved-otteet säilyvät vain hyväksyttyjen hashien ja nykyisen version täsmätessä. Tiedostokohtaisen käsittelytilan sekä metatieto- ja mediahakujen määrät raportoidaan. Kattavuus edelleen todennettava.
- 12 erillistä synkronoinnin offline-regressiotestiä PASS (50679307301). Uusi todellinen Drive-ajo 50679307387 käynnissä; tuotantohyväksyntä pysyy NO-GO.
- Riippumattoman Google Apps Script -valvonnan valtuutus valmistui. Käyttöoikeudet vain ulkoiset HTTPS-pyynnöt sekä ajastettu suoritus. Ainoa checkHealth-ajastin on aktiivinen 2 h välein, virheilmoitus välittömästi kahden peräkkäisen vian jälkeen. Aito ensimmäinen suoritus valmistui 22.58.20 paikallista aikaa. Automaattisen ajastuksen ensimmäistä toteutunutta suoritusta ja ilmoituksen toimitusta ei vielä ole todettu.

Viralliset lähteet: [Drive API error handling](https://developers.google.com/workspace/drive/api/guides/handle-errors), [Drive API quotas](https://developers.google.com/workspace/drive/api/guides/quotas), [Drive files version](https://developers.google.com/workspace/drive/api/reference/rest/v3/files).

## Uusin toteutunut ajo ja jatkokorjaus – 20.12.2026 klo 23.11

Ajo [50679307387](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50679307387): build PASS, deploy PASS, notify FAIL (Drive-esto). Paikallisessa Chromessa tarkastettu julkaistu health.json: 1668 inventaariossa, 693 indeksoitua (41,5 %), 229 salattua kokotekstiä (13,7 %), 428 salattua sivua ja 578 salattua tekstiosiota; vanhan aihehakemiston 2804 sivuosumaa ei ole suoraan vertailukelpoinen salatun hakemiston kanssa. 7 varmennettua lähdettä, 49 otetta. 530 pyyntöä (449 metatieto- ja 81 mediapyyntöä), noin 83 MB siirretty. Yksi todellinen 403 html_automatedQueries; 146 käsittelyä lykättiin piirin avauduttua. Aikaisempi 99 virhettä ja tämä yksi virhe eivät tarkoita, että 98 aiemmin estynyttä tiedostoa olisi varmasti nyt luettu: uusi ajo pysähtyi ensimmäiseen liikenne-estoon. Turvallisen kokotekstin määrä kuitenkin kasvoi 143 → 229.

Commit a1b924d: seuraaville ajoille erillinen 48 mediapyynnön raja, 2,5 s vähimmäisväli mediasiirtojen jälkeen, 36 asiakirja- ja 10 kuvaryhmän enimmäiserä hyväksyttyjen muuttuneiden lähteiden ohella. Muuttumattomat tarkasti varmennetut hyväksytyt otteet hyödynnetään ilman uutta sisältölatausta. Commit 3c0d3d3: median budjettirajan regressiotesti; [50680438679](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/50680438679), 13/13 PASS. Koodipäivityksen push-ajot jätettiin tarkoituksella käynnistymättä, jotta Googlelle ei tehty heti uutta lataussarjaa todetun liikenne-eston jälkeen. Seuraava ajastettu ajo on 21.12.2026 klo 04.51 Suomen aikaa (GitHubin toteutusaikaan voi tulla viivettä). Uutta rajoitusta ei ole vielä koestettu aidossa Drive-ajossa. Käyttäjän ei tarvitse käynnistää sitä. Ei uutta selainlaajennuksen versiota tai manuaalista päivitystä.

Monitori on edellä kuvatusti aktiivinen; ensimmäinen ajastettu suoritus ja ilmoituksen toimitus vielä todentamatta. Ohjattu toipuminen tapahtuu ilman uutta lupaa, mutta täydellistä kattavuutta ei ole saavutettu. **NO-GO** koko materiaalipankin tuotantohyväksynnälle.

## SharePoint-kokeilu – 21.12.2026

- Varmennettu käyttäjän nykyinen Power Automate for Office 365 -tilaus: vakioyhdistimet sallittuja, premium ei. Ei uutta tilausta, kokeilujaksoa, laskutusta tai ylläpitäjää. Microsoftin oma SharePoint-vakioyhdistin luotu käyttäjän nimenomaisella hyväksynnällä; yhteys näkyi yhdistettynä.
- Eristetty manuaalinen testityönkulku loi yhden keinotekoisen tekstitiedoston klo 00.28, todellinen suoritus onnistui 1 s. Tiedosto löytyi SharePointin kirjastosta. Muutettu testivirta vain lukevaksi; klo 00.31 todellinen lukuajo onnistui 453 ms ja palautti täsmälleen keinotekoisen testitekstin. Ei SharePointin sisäisen asiakirja-aineiston kopiointia GitHubiin eikä olemassa olevien työnkulkujen, agenttien tai käyttöoikeuksien muutoksia.
- Nykyisen kirjautuneen käyttäjän SharePoint REST -hakurajapinta palautti 210 rajatun hakutermin osumaa (3 tulosta pyydetty). Vastikään luotu testitiedosto ei vielä löytynyt hakurajapinnan indeksistä; suora sisältöluku on perusteltu indeksointiviiveen vaihtoehto. Microsoftin oma Copilot Basic -agentin tenant-datalähde on käyttöperusteisesti laskutettava eikä sitä oteta käyttöön. [Microsoft: SharePoint Search REST](https://learn.microsoft.com/en-us/sharepoint/dev/general-development/sharepoint-search-rest-api-overview), [SharePoint-liitin](https://learn.microsoft.com/en-us/connectors/sharepointonline/), [Copilot Chat agenttilaskutus](https://learn.microsoft.com/en-us/Copilot/manage-agents-copilot-chat).
- Lähdekoodiin lisätty opt-in, vain paikalliseen määritykseen sidottu keinotekoisen tiedoston SharePoint-lukupilotti (a089dd2, 1baa9e0, b7f3fc4). Paikallinen Node-testi PASS: rajaus, normaalit kysymykset, vastauksen sisältö, luvaton pyyntö, HTML, kokoraja ja keinotekoisuus; todellinen Copilot-pilotti edellyttää selaimen sivustokohtaista lupaa ja laajennuksen uudelleenlatausta. Ilman paikallista määritystä reititys vanhaan Drive-hakuun säilyy. Ei julkiseen GitHubiin tenantin sisäisiä lähdepolkuja, tunnuksia tai asiakirjoja.
- Tuotantoaineiston automaattinen SharePoint-haku ei vielä käytössä. Ennen käyttöönottoa tarvitaan rajatut sallittujen asiakirjojen sijainnit ja tietoturvakäytäntöjen verifiointi: kirjautumisella saatavissa oleva materiaali ei automaattisesti ole hyväksyttyä AI-käsittelyyn; SharePointissa voi olla erityisen arkaluontoista materiaalia. Ei kiertoteitä DLP-käytäntöihin eikä julkista kopiota sisäisestä aineistosta. NO-GO koko SharePointin tuotantointegraatiolle.
