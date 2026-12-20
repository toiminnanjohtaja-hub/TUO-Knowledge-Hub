# TUO Knowledge Test 0.5.0

Palautus uuteen paikalliseen Chrome-profiiliin

1. Kopioi samaan kansioon extension/source.js, recovery/draft.js sekä recovery/manifest.template.json nimellä manifest.json.
2. Täytä tunnisteet järjestyksessä TEST, HR, IT, LEGAL oman ympäristön agenttiosoitteista. Säilytä tähtimerkki. Älä julkaise omia tunnisteita.
3. Lataa kansio pakkaamattomana Chrome-laajennuksena, jos organisaation käytäntö sallii sen. Päivityksen jälkeen lataa laajennus uudelleen. Avaa testin oma osoite uudessa välilehdessä.
4. Kirjoita kysymys ja lähetä. Laajennus valitsee paikallisesti enintään kymmenen otetta ja yrittää lähettää kysymyksen niiden kanssa. Tarkista lähteet. Jos lähetys ei onnistu, tarkista luonnos. Vain testikäyttöön.

GitHub Actions julkaisee bank.json-syötteen kuuden tunnin välein. Tarkista Publish verified excerpts and synthetic test -ajon TEST RESULT -rivit. Jos ajo pysähtyi, tarkista Drive API -rajoitukset, DRIVE_PUBLIC_KEY ja Pages-asetukset. Käynnistä työnkulku uudelleen Actions-valikosta. Testaa sen jälkeen Check live extension feed. Yli 12 tunnin ikäinen syöte hylätään. Poistetut otteet voivat näkyä aiemmissa keskusteluissa ja välimuisteissa.

HR-, IT- ja Legal-testissä aloita kysymys merkkijonolla `TUO? ` ja avaa agentti suoraan omassa välilehdessään. Testiagentti toimii ilman etuliitettä. Käytä vain julkisia testikysymyksiä. Aiheosumat ovat sanastoon perustuvia linkkejä, joista ei saa päätellä asiakirjan sisältöä. review/indexer.py päivittää yhden neljästä erästä kerrallaan. Tarkista lokista TEST RESULT topic documents ja inventaario. Aiheosumat vanhenevat 36 tunnissa. Tarkista puuttuvien erien osalta Drive-virheet ja ajastus.

Vain review/allow.json-tiedostoon hyväksytyt tekstijaksot siirtyvät. Tekstimuutos voi poistaa otteen. Uuden sisällön tarkistus on vielä käsityötä. Tämä ei ole koko materiaalipankin tuotantohaku.
