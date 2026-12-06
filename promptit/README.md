# Promptit

Tämä kansio sisältää AI-työnkulun promptit. Promptit ovat versioitavia tiedostoja, eivät käsin muokattavia viestejä.

## Promptit

| Tiedosto | Tarkoitus | Tila |
| :--- | :--- | :--- |
| `00-jarjestelma.md` | Rooli, rajoitteet, skeema ja tyyli | tulossa |
| `01-lahteet.md` | Lähteiden tiivistys ja jäsennys | tulossa |
| `02-kurssirunko.md` | Moduuli- ja oppituntirakenne | tulossa |
| `03-oppitunti.md` | Yhden oppitunnin sisältö | tulossa |
| `04-kaannos.md` | fi ↔ en | tulossa |
| `05-validointi.md` | Virheiden etsintä | tulossa |
| `06-korjaus.md` | Validointivirheiden korjaus | tulossa |

## Säännöt

- Prompti saa syötteenä paikallisen lähdekansion polun, ei liitettyä aineistoa.
- Prompti ei sisällä salaisuuksia eikä API-avaimia.
- Prompti ei saa ohittaa hyväksyntää.
- Prompti ei saa keksiä lähdeviitteitä.
- Promptin versio kirjataan `ajot/`-lokkiin.

## Kurssikohtaiset promptit

Kurssikohtaiset lisäykset ovat `docs/kurssit/<id>/promptit/`-kansiossa. Ne täydentävät yleisiä prompteja, eivät korvaa niitä.

## Testaus

Jokainen prompti testataan vähintään yhdellä lähteellä ennen käyttöä. Testin tulos kirjataan `ajot/`-kansioon.
