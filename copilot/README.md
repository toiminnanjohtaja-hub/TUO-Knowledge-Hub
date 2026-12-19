# TUO Knowledge API Test

Erillinen testipaketti käyttää vain GET-operaatiota julkiselle [testiaineistolle](https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/test.json). Agentin ohjeissa ei ole vastauksia. Paketti ei sisällä Drive-avainta, tiedostosisältöä, kirjautumista eikä oikeuksia muihin agentteihin.

## Testi paikallisessa Chromessa

1. Avaa Actions ja Build synthetic Copilot action. Valitse onnistunut ajo. Pura artefaktin ulompi ZIP, säilytä sisempi TUO-Knowledge-API-Test.zip sellaisenaan.
2. Käytä vain jo sallittua oman sovelluksen latausvalintaa Teamsissa tai Microsoft 365:ssä. Älä käynnistä kokeilua tai laskutusta. Jos valintaa ei ole, pakettia ei ole hyväksytty käyttöympäristössä testattavaksi.
3. Tarkista erillisen agentin nimi. Kysy uudessa keskustelussa ”Mitkä ovat testitietueiden tunnukset, lukuarvot, versiot ja lähteet?” Varmenna toiminnon suoritus sekä vastaukset julkisia HTML-sivuja vasten.
4. Muuta molemmat HTML-tietueet samalla commitilla seuraavaan testiversioon. Käytä uusia tunnuksia ja lukuja. Tarkista Pages-julkaisu sekä JSON. Toista kysymys uudessa keskustelussa ilman otetta tai vastausvihjettä ja vertaile lähteet.
5. Jos haku ei toteudu, lupa puuttuu tai sisältö on vanhentunut, älä siirry tuotantoon. Onnistunut paketin rakennus ei ole agentin hyväksyntä.

Nykyistä selainlaajennusta ei kohdisteta tämän paketin agenttiin.