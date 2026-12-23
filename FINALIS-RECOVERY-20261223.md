# FINALIS 23.12.2026 – palautuskorjaus

**NO-GO kokonaisuuden tuotantohyväksynnälle.** Nykyinen Chrome 0.7.6 pysyy käytössä; tässä muutoksessa ei tarvita paikallista päivitystä.

## Todennettu lähtötilanne
Paikallisessa Chromessa 23.12.2026 luettu tuotannon health.json: 1668 inventaarion tiedostoa, 1665 käsittelykelpoista, 712 indeksoitua, 557 salattua sisältöasiakirjaa (33,39 % inventaariosta), 3134 salattua sivua ja 4589 sisältöjaksoa; 1108 käsittelykelpoista ilman sisältöä, 3 tukematonta. 7 hyväksyttyä lähdettä, 49 hyväksyttyä selväkielistä otetta. Ajo 53 lisäsi 34 sisältöasiakirjaa, 49 mediapyyntöä, 443 metadatapyyntöä; Google vastasi yhdellä HTML 403 automatedQueries -virheellä ja myöhemmät lataukset pysähtyivät. Julkaisu onnistui, ilmoitusvaihe raportoi häiriön.

## Toteutettu
- Todellinen kuormitusvirhe pienentää eräkokoa ja kasvattaa mediapyyntöväliä 2,5–10 sekunnin rajoissa. Pysyvä tiedostokohtainen 403 ei enää hidasta muuta aineistoa.
- Vanha palautusartefakti ei palauta aiemmin uusimmassa indeksissä pysyvästi estettyä tai turvallisuusseulottua tietuetta; nykyisen täydellisen inventaarion versio- ja käyttöoikeusportit säilyvät. Uusin live-tulos on etusijalla palautuksen vanhoihin uudelleenyritysaikoihin.
- Havaitun automatisointieston jälkeen ei jatketa pommittamista; odotetaan seuraavaa ajoa. Ei kiertomenetelmiä, ylimääräisiä maksupalveluja tai tunnuksia.
- Julkaisuhaaraan yhdistetty: 51ee2128d2f1f16bcb829bb4aba7b0243d5f1703. Korjauscommit: a00e726c2526caf171026bacf6e99dcfa47d8725. [PR 3](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/pull/3).

## Testitulokset
[Offline Drive sync regression 20](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/51283204089) PASS:
- 20/20 synkronointitestiä; mm. 403/429, porrastus, välimuistin oikeudet ja versiot, sivutus, kiintiö.
- 13/13 käsittelytestiä; OCR, PDF, Office, CSV, salaus, tietoturva.
- 100 synteettistä kysymyskohtaista tekstipoimintaa, suomen taivutus/synonyymit, poisto, muutos, lähdelinkit, merkkibudjetti.
- Valvonnan testit PASS: häiriö, toipuminen, staleness ja pysähtynyt käsittelyjono.
- [Tuotantoajo 54](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/runs/51283319579) käynnistynyt automaattisesti korjauksen yhdistämisestä; tulosta ei ole vielä varmennettu tätä kirjoitettaessa.

## Jäljellä
Täysi Drive-kattavuus, jokaisen jäljellä olevan tiedoston todellinen käsittely ja 25 aitoa Copilot-kysymystä/agentti eivät ole osoitettuja. Älä tulkitse synteettisiä testejä 100 oikean Copilot-kysymyksen hyväksynnäksi. SharePointin keinotekoinen paikallinen pilotti ei vastaa koko sisäisen SharePointin käyttöönottoa; natiivi jaettu tenant-aineisto on Copilot Chat Basicissa käyttöperusteisesti laskutettava. Ei laajenneta pääsyä henkilötietoihin tai siirretä niitä julkiseen GitHubiin. Käyttäjän vaatimilla ehdoilla koko SharePointin automaattinen natiivi agentti-integraatio ei ole todennettu.

## Käyttö ja palautus
Pidä alkuperäinen Drive ainoana ylläpidettävänä materiaalipankkina. Nykyinen kuuden tunnin ajo säilyy, tavalliset GitHub Actions -palvelimet ja Standard Tier ilman laskutustiliä. Seuraa [terveystilaa](https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/health.json) ja [ajoja](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions); valvonta ilmoittaa todellisista häiriöistä. Jos päivitys aiheuttaa regressiota, palauta korjaus PR:n revertillä ja varmista seuraava ajo (älä poista salaisuuksia). Katso myös [palautusohje](recovery/README.md).

Viralliset lähteet: [Google Drive API -kiintiöt](https://developers.google.com/workspace/drive/api/guides/quotas), [Copilot Chat -agenttien lisensointi](https://learn.microsoft.com/copilot/agents/), [GitHub Actions -laskutus](https://docs.github.com/en/actions/concepts/billing-and-usage).
