# TUO Knowledge Test 0.4.1

Palautus uuteen paikalliseen Chrome-profiiliin

1. Kopioi samaan kansioon extension/source.js, recovery/draft.js sekä recovery/manifest.template.json nimellä manifest.json.
2. Korvaa REPLACE_WITH_TEST_AGENT_ID ainoastaan TUO Knowledge Test -agentin URL-osoitteen agent/ jälkeen tulevalla tunnisteella. Säilytä lopun tähti. Älä tallenna oman ympäristön osoitetta julkiseen GitHubiin.
3. Lataa kansio pakkaamattomana Chrome-laajennuksena, jos organisaation käytäntö sallii sen. Päivityksen jälkeen lataa laajennus uudelleen. Avaa testin oma osoite uudessa välilehdessä.
4. Kirjoita kysymys ja lähetä. Laajennus valitsee paikallisesti enintään kymmenen otetta ja yrittää lähettää kysymyksen niiden kanssa. Tarkista lähteet. Jos lähetys ei onnistu, tarkista luonnos. Vain testikäyttöön.

GitHub Actions julkaisee bank.json-syötteen kuuden tunnin välein. Tarkista Publish verified excerpts and synthetic test -ajon TEST RESULT -rivit. Jos ajo pysähtyi, tarkista Drive API -rajoitukset, DRIVE_PUBLIC_KEY ja Pages-asetukset. Käynnistä työnkulku uudelleen Actions-valikosta. Testaa sen jälkeen Check live extension feed. Yli 12 tunnin ikäinen syöte hylätään. Poistetut otteet voivat näkyä aiemmissa keskusteluissa ja välimuisteissa.

Vain review/allow.json-tiedostoon hyväksytyt tekstijaksot siirtyvät. Tekstimuutos voi poistaa otteen. Uuden sisällön tarkistus on vielä käsityötä. Tämä ei ole koko materiaalipankin tuotantohaku.
