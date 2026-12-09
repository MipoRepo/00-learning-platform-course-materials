---
title: Fast English – päätökset
---

# Päätösloki ja avoimet kysymykset

Tämä sivu kirjaa kurssikohtaiset päätökset. Projektin laajat linjaukset ovat suunnitelmassa (`kurssituotannon-mvp-suunnitelma.pdf`, paikallinen).

!!! info "MVP lukittu 6.12.2026"
    Kuusi avointa päätöstä on ratkaistu. Uudet ideat kirjataan v1.1-backlogiin, eivät kesken olevaan MVP:hen.

## Päätökset

| ID | Päätös | Perustelu | Päiväys |
| :--- | :--- | :--- | :--- |
| FEC-D01 | Pilottikurssi on `fast-english-b1-c2` | Kurssi on jo olemassa app-repossa, joten round-trip-testi on mahdollinen | 5.12.2026 |
| FEC-D02 | Kielet ovat fi ja en | App tukee molempia ja rakenne on jo olemassa | 5.12.2026 |
| FEC-D03 | Moduuleja on kuusi ja oppitunteja 14 | Riittävä laajuus konseptitestiin ilman liiallista työmäärää | 5.12.2026 |
| FEC-D04 | Ensimmäinen oppitunti on `01-01-sanajarjestys` | Se on jo app-repossa ja toimii round-trip-vertailun perustana | 5.12.2026 |
| FEC-D05 | Tekijä toimii hyväksyjänä nimikirjaimilla | MVP:ssä on yksi tekijä; erillinen hyväksyjärooli lisätään vasta, kun tiimi kasvaa | 6.12.2026 |
| FEC-D06 | Koko oppitunti näytetään julkisena | Malli A ja CV-näkyvyys; maksullinen tai osittainen esikatselu vasta lopullisessa versiossa | 6.12.2026 |
| FEC-D07 | Globaali aineistopankki vasta v1.1:ssä | Rakennetaan, kun vähintään kolme kurssia jakaa saman lähteen | 6.12.2026 |
| FEC-D08 | Interaktiiviset lohkot (`exercise`, `quiz`) vasta v1.1:ssä | MVP:n skeema pidetään pienenä: `heading`, `paragraph`, `table`, `callout` | 6.12.2026 |
| FEC-D09 | AI-työkaluna Claude Code / Anthropic no-training-takuulla | Tietoturva ja toistettavuus; malli ja datankäyttö lukitaan ennen HUB-031:tä | 6.12.2026 |
| FEC-D10 | Malli C (itsepalvelu) vasta MVP:n julkaisun ja kolmen kurssin jälkeen | Vaatii tilit, tallennuksen, moderoinnin ja ajonaikaisen palvelun | 6.12.2026 |
| FEC-D11 | Demokurssin sisältö säilyy nykyisessä muodossaan ja merkitään uudelleenjärjesteltäväksi | Demo tarvitaan nyt; sisällön rakenne, otsikointi ja järjestys tarkistetaan MVP v1:n jälkeen | 8.12.2026 |
| FEC-D12 | Toteutunut kurssirakenne on 5 moduulia ja 16 oppituntia, kieli fi | Tarkentaa FEC-D02:n ja FEC-D03:n lukuja; en-käännös on erillinen myöhempi vaihe | 8.12.2026 |
| FEC-D13 | Uusi moduulirakenne Moduulit 0–6, yhtenäinen oppituntirakenne, sanasto- ja ääntäminen-osiot, kurssiluonnos-valikko | Suunnitelma FEC-D015 noudatettu; moduulien ja oppituntien uudelleenjärjestely, front matter -täydennys, tasosiirtymät ja navigointi; kurssi on valmis app-repoon viemistä varten | 8.12.2026 |

## Kysymysten tila

| ID | Kysymys | Ratkaisu | Tila |
| :--- | :--- | :--- | :--- |
| FEC-Q01 | Toimiiko tekijä itse hyväksyjänä nimikirjaimilla? | FEC-D05 | ratkaistu |
| FEC-Q02 | Näytetäänkö koko oppitunti julkisesti vai vain osittainen esikatselu? | FEC-D06 | ratkaistu |
| FEC-Q03 | Mitkä lähteet valitaan ja millä lisenssillä? | Ratkaistaan lähteiden koonnissa (FEC-002–FEC-004) | avoin |
| FEC-Q04 | Milloin harjoitus- ja kysymyslohkot lisätään skeemaan? | FEC-D08 | ratkaistu |
| FEC-Q05 | Mikä AI-malli ja datankäyttöpolitiikka hyväksytään? | FEC-D09 | ratkaistu |
| FEC-Q06 | Milloin globaali aineistopankki rakennetaan? | FEC-D07 | ratkaistu |
| FEC-Q07 | Milloin loppukäyttäjän itsepalvelu aloitetaan? | FEC-D10 | ratkaistu |
| FEC-Q08 | Milloin demokurssin sisältö järjestetään uudelleen? | FEC-D11 | ratkaistu |

## Päätösten kirjaaminen

1. Kirjaa päätös taulukkoon ID:llä.
2. Perustele päätös yhdellä lauseella.
3. Päivitä `suunnitelma.md` ja tarvittaessa `todo.md`.
4. Jos päätös muuttaa laajuutta, siirrä uusi idea v1.1-backlogiin.
