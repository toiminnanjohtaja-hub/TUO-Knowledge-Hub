# TUO Knowledge Hub

Erillinen julkinen GitHub Pages -testiympäristö sekä salattua aineistoa paikallisessa Chrome-laajennuksessa käyttävä Copilot-haku. **Chrome-laajennus 0.7.6, FINALIS-palautuskorjaukset, tuotantohyväksyntä NO-GO.**

- [23.12.2026 – todennettu korjaus ja avoimet portit](FINALIS-RECOVERY-20261223.md)
- [OMEGA – Drive-korjaukset ja regressiotestit](OMEGA-DRIVE-20261221.md)
- [0.7.2:n selaintestit](FINALIS-0.7.2-ACCEPTANCE.md)
- [PROJECT FINALIS – tulokset ja avoimet portit](FINALIS-STATUS.md)
- [Palautus ja käyttö](recovery/README.md)
- [Ajot](https://github.com/toiminnanjohtaja-hub/TUO-Knowledge-Hub/actions/workflows/test-pages.yml)
- [Terveystila](https://toiminnanjohtaja-hub.github.io/TUO-Knowledge-Hub/health.json)

## Arkkitehtuuri

Google Drive -materiaalipankki → Drive API Standard Tier → GitHub Actions (tavallinen Ubuntu-ajopalvelin, 6 h) → salattu kysymyskohtainen hakemisto Pagesissa → paikallinen Chrome-laajennus → neljä TUOn Copilot Chat Basic -agenttia.

Testi-HTML on keinotekoinen ja erillinen. Vain aikaisemmin nimenomaisesti hyväksyttyjen tekstijaksojen selväkielinen syöte, vanhaa aihehakemiston metatietoa ja uusi salattu kokoteksti ovat käytössä. Älä julkaise avaimia, henkilötietoja tai luottamuksellista aineistoa. Bing/IndexNow-testisivun omistajuus- ja ilmoitusmekanismi ei ole laajennuksen käytön edellytys.

## Ajo ja hyväksyntä

[Työnkulku](.github/workflows/test-pages.yml) suoritetaan 6 tunnin välein ja määritellyistä koodimuutoksista. Synteettiset testit ennen julkaisua; Drive-aineiston täydellinen inventaario, versiotarkistus, rajattu poiminta ja salattu välimuisti. Puutteellinen inventaario estää uuden julkaisun; tilapäinen latausvirhe ei tee vanhentunutta syötettä ajantasaiseksi. Katso hyväksyntäraportista todellinen kattavuus ja avoimet virheet.

Vanhat [hyväksyntätila](ACCEPTANCE-STATUS.md) ja [testiprotokolla](TEST-PROTOCOL.md) kuvaavat alkuvaiheita. Uusin korjaus ja avoimet portit ovat 23.12.2026 palautusraportissa; terveystila kuvaa toteutuneen viimeisen julkaisun tilannetta.
