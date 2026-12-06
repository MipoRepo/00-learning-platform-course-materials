# Promptit

Tämä kansio sisältää AI-työnkulun promptit. Promptit ovat versioitavia tiedostoja, eivät käsin muokattavia viestejä.

## Promptit

| Tiedosto | Tarkoitus | Versio | Tila |
| :--- | :--- | :--- | :--- |
| `00-jarjestelma.md` | Rooli, rajoitteet, skeema ja tyyli | 1.0 | valmis |
| `01-lahteet.md` | Lähteiden tiivistys ja jäsennys | 1.0 | valmis |
| `02-kurssirunko.md` | Moduuli- ja oppituntirakenne | 1.0 | valmis |
| `03-oppitunti.md` | Yhden oppitunnin sisältö | 1.0 | valmis |
| `04-kaannos.md` | fi → en | 1.0 | valmis |
| `05-validointi.md` | Virheiden etsintä | 1.0 | valmis |
| `06-korjaus.md` | Validointivirheiden korjaus | 1.0 | valmis |

## Säännöt

- Prompti saa syötteenä paikallisen lähdekansion polun, ei liitettyä aineistoa.
- Prompti ei sisällä salaisuuksia eikä API-avaimia.
- Prompti ei saa ohittaa hyväksyntää.
- Prompti ei saa keksiä lähdeviitteitä.
- Promptin versio kirjataan `ajot/`-lokkiin.

## Versiointi

Jokaisen promptin alussa on front matter:

```yaml
---
prompt: 03-oppitunti
version: "1.0"
updated: 2026-12-06
language: fi
inputs: [...]
outputs: [...]
---
```

- `version` on semanttinen versio muodossa `major.minor`.
- `major` kasvaa, kun promptin tulosformaatti tai sallitut lohkot muuttuvat.
- `minor` kasvaa, kun ohjeistusta tarkennetaan ilman rakenteen muutosta.
- `updated` on päiväys muodossa `YYYY-MM-DD`.
- Versio ja päiväys kirjataan jokaiseen `ajot/`-lokimerkintään.

## Testaus

Promptien rakennesopimus testataan automaattisesti:

```powershell
$env:PYTHONUTF8 = "1"
py -3 -m unittest tyokalut.tests.test_promptit -v
```

Testi tarkistaa, että:

- kaikki seitsemän promptia ovat olemassa
- front matter sisältää version, päiväyksen, syötteet ja tulokset
- pakolliset osiot ja turvarajat löytyvät
- promptit eivät sisällä salaisuuksia tai absoluuttisia polkuja
- promptikohtaiset vaatimukset täyttyvät
- README ja promptit pysyvät synkronissa

Toiminnallinen testi tehdään yhdellä oikealla lähteellä, kun pilottilähteet on viety rekisteriin (`FEC-002`–`FEC-004`). Testin tulos kirjataan `tuotanto/kurssit/<kurssi-id>/ajot/`-kansioon.

Testimerkintä sisältää:

- päiväys
- malli
- promptin versio
- lähteet ja snapshot-tiivisteet
- tulos
- tarkistus: `hyvaksytty`, `hylatty` tai `kesken`

## Kurssikohtaiset promptit

Kurssikohtaiset lisäykset ovat `docs/kurssit/<id>/promptit/`-kansiossa. Ne täydentävät yleisiä prompteja, eivät korvaa niitä.
