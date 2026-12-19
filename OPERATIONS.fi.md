# TUO Knowledge Hub – ylläpito ja palautus

## Käytössä oleva rajaus

Pages sisältää vain testisivut. Drive inventory preflight lukee metatiedot kuuden tunnin välein UTC-ajassa. Haku voi viivästyä. Onnistunut ajo tarkoittaa, että API:lta saatiin epätyhjä luettelo ja näkyvät kansiot käytiin läpi. Se ei todista kaikkien kansioiden näkyvyyttä, sisällön laatua tai julkaisulupaa. Tietoja ei siirretä Pagesiin. GitHub Actions säilyttää seitsemän päivää vertailutunnisteita artefaktissa tuo-inventory-v1. Julkisen projektin artefakti voi olla ulkopuolisten luettavissa. Tiedostonimet, Drive-tunnukset, asiakirjasisältö ja avaimet eivät sisälly siihen. Vertailutunnisteet ovat pseudonyymejä ja mahdollistavat muutosten seuraamisen. Lokissa näkyvät vain koontimäärät.

Ensimmäinen ajo muodostaa vertailupohjan. Seuraava ajo näyttää lisäykset (added), muutokset (changed) ja näkyvistä poistuneet kohteet (no-longer-visible). Viimeksi mainittu voi johtua myös oikeuden perumisesta tai siirrosta. Tarkistus ei tunnista kaikkia jakamisasetusten muutoksia. Vajaa API-vastaus keskeyttää ajon. Seitsemän päivän katkon jälkeen vertailu alkaa uudesta lähtötilanteesta. Kun vaihdat Drive-avaimen, poista aiemmat tuo-inventory-v1-artefaktit tai odota niiden vanhenemista ennen vertailun jatkamista, sillä vanhojen tunnisteiden aitoutta ei voi uudella avaimella varmistaa.

## Häiriötilanne

1. Avaa Actions ja Drive inventory preflight. Tarkista viimeisen onnistuneen ajon aika ja käynnistystapa. Jos ajoja puuttuu, tarkista työnkulun tila ja valitse tarvittaessa Enable workflow. Julkisessa repositoriossa ajastus voi poistua käytöstä 60 päivän toimettomuuden jälkeen.
2. Tarkista Google Cloudissa, että Drive API on käytössä, projektiin ei ole liitetty laskutusta ja avaimen ainoa sallittu palvelu on Google Drive API. Avainta ei saa tallentaa projektiin, lokiin tai tukipyyntöön. Vaihda vaarantunut avain heti. Tallenna uusi arvo vain GitHubin Actions-salaisuuteen DRIVE_PUBLIC_KEY ja mitätöi vanha.
3. Tarkista lähdekansion julkinen saatavuus. Älä laajenna oikeuksia automaattisesti. Käynnistä Run workflow päähaarasta. Yhteysvirheitä yritetään uudelleen rajatusti. Seuraava ajastus aloittaa luetteloinnin alusta.
4. Suorita Public media header check erikseen latauksen tarkistamiseksi. Synthetic document acceptance toimii ilman Drive-avainta. Älä käytä testimuuntimia todellisille asiakirjoille ilman eristystä ja julkaisulupaa.
5. Jos testijulkaisu rikkoutuu, palauta viimeinen hyväksytty docs-versio uudella palautuscommitilla ja tarkista Pages-ajo sekä julkaistut sivut. Hakukoneiden välimuistit voivat jäädä eloon.

## Ylläpitäjän vaihto

Siirrä GitHub-repositorion ja Google Cloud -projektin hallinta erikseen hyväksytylle ylläpitäjälle. Uusi rajattu avain luodaan kohdetilillä. Tarkista työnkulkujen voimassaolo, Pages-ympäristö ja Bingin omistajuus. Älä siirrä avaimia viesteinä.

## Tuotannon ehdot

Pidä aineisto suljettuna, kunnes sekä riippumaton Copilot-haku että muuttuneen version löytyminen on todennettu. Edellytä erillistä oikeutta hakukonejulkaisuun, henkilötietotarkistusta ja sisällöstä vahvistettuja hyväksymis- ja voimaantulopäiviä. Epäselvä versio, luonnos tai puuttuva oikeus estää julkaisun. Linkkijako ei osoita edelleenjulkaisuoikeutta. Agentin tulee kertoa, jos oikeaa versiota tai ajantasaisuutta ei voi varmistaa.

Ulkoinen valvonta on vielä kytkemättä. Valvonnan tulee hälyttää viimeisen aidosti onnistuneen ajon vanhentuessa myös silloin, kun GitHubin ajastus pysähtyy. Tyhjiä ylläpitocommitteja ei tehdä.
