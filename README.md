# TUO Knowledge Hub

Erillinen julkinen testiympäristö. Sisältö on kokonaan kuvitteellista eikä tämä ole TUOn virallinen materiaalipankki.

## Vaihe 1
- GitHub Pages -julkaisu: GitHub Actions rakentaa `main`-haaran `docs`-hakemistosta sallitut testitiedostot.
- Palvelimelta saatava staattinen HTML, sivun lähdelinkit, canonical-osoitteet, sivustokartta.
- Testisivuston osoite: https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/

## Testiautomaatio

- [Työnkulku](.github/workflows/test-pages.yml) suoritetaan tavallisella GitHubin Ubuntu-pilviajopalvelimella, kun `docs/**` tai testijulkaisun työnkulkutiedosto muuttuu main-haarassa, tai käsin Actions-välilehdeltä.
- Keinoaineiston tarkistus estää muiden kuin nimettyjen testitiedostojen julkaisun. Tämä on testirajaus, **ei** tuotannon tietosuoja- tai julkisuustarkastus.
- GitHub Actionsiin toimitettu IndexNow-varmennustunniste (`INDEXNOW_TEST_KEY`) lisätään vain julkaisuartifaktiin. Julkisesti noudettavissa oleva varmennustiedosto on IndexNow-vastuualueen todistus, ei GitHub-, Microsoft- tai Google-tunnus. Artifaktin säilytys 1 päivä.
- Bing Webmaster Toolsin julkinen sivustokohtainen `msvalidate.01`-meta-omistajuustodiste muodostetaan rakennuksessa GitHub Actions -asetuksesta `BING_SITE_VERIFICATION`; varmennusarvoa ei kirjoiteta Git-historiaan eikä lokiin. Todiste ei ole tilin tunnus, käyttöoikeus Google Driveen eikä API-avain.
- Julkaisun jälkeen työnkulku tarkistaa molemmat HTTPS-sivut ja varmennustiedoston sekä ilmoittaa niiden kaksi URL-osoitetta IndexNow'lle. HTTP 200/202 ei takaa hakukoneindeksointia.
- Jos tarkistus tai ilmoitus epäonnistuu, ajo merkitään epäonnistuneeksi. Testissä ei vielä synkronoida Drivea eikä käytetä ajastettua tuotantosynkronointia.
- Katso [hyväksyntätilanne](ACCEPTANCE-STATUS.md).

## Hyväksyntäportti
Tuotantomateriaaleja, API-avaimia tai henkilötietoja ei julkaista. Tuotantoon siirrytään vasta, kun erillisen Microsoft 365 Copilot Chat Basic -testiagentin julkaisu, tietolähdehaku, lähdeviittaus ja muuttuneen tiedon löytäminen on todennettu. Testiagenttiin ei kirjata testitunnuksia tai vastauksia.

Katso [testiprotokolla](TEST-PROTOCOL.md). GitHub Pages ei automaattisesti takaa Bing-indeksointia eikä Copilot-hakutuloksia.
