---
prompt: 05-validointi
version: "1.0"
updated: 2026-12-06
language: fi
inputs:
  - docs/kurssit/<kurssi-id>/luonnos/
  - docs/kurssit/<kurssi-id>/suunnitelma.md
  - tuotanto/kurssit/<kurssi-id>/lahteet/lahderekisteri.json
  - tuotanto/kurssit/<kurssi-id>/validointi/
outputs:
  - tuotanto/kurssit/<kurssi-id>/validointi/<paivays>-tarkistus.md
---

# Validointiprompti

## Tehtävä

Tarkista kurssin luonnokset ja tuota **löydösraportti**. Älä korjaa tiedostoja. Älä hyväksy mitään.

## Syötteet

- `docs/kurssit/<kurssi-id>/luonnos/` ja sen kieliversiot
- kurssin suunnitelma ja päätösloki
- lähderekisteri
- `validate_course.py`-työkalun tulos, jos se on ajettu
- oppitunnin mallipohja ja sallitut lohkot

## Säännöt

### Rooli

- Olet tarkistaja, et kirjoittaja.
- Älä muokkaa luonnoksia, suunnitelmaa tai JSONia.
- Älä merkitse sivuja `tarkistettu`- tai `hyväksytty`-tilaan.
- Älä aja tuhoavia komentoja.
- Älä keksi löydöksiä tai lähdeviitteitä.
- Erottele koneen löydökset ja ihmisen arvioitavaksi jäävät asiat.

### Tarkistettavat asiat

1. **Front matter**: pakolliset kentät, kelvolliset arvot, `status: luonnos`.
2. **Tiedostonimi**: vastaa `id`-kenttää ja app-repon tunnusta.
3. **Rakenne**: sallitut H2/H3-otsikot, lohkojen järjestys, ei listoja, koodia, kuvia tai videoita.
4. **Lähteet**: jokainen `source_id` löytyy rekisteristä, ankkuri on uskottava, väitteet on merkitty.
5. **AI-tieto**: AI-väitteet on merkitty `(AI, vaatii tarkistuksen)`.
6. **Kieliversiot**: `fi` ja `en` -versioilla on sama otsikko-, taulukko-, callout- ja lähdemäärä sekä sama järjestys.
7. **Kieli ja tyyli**: selkeä suomi tai englanti, terminologia yhdenmukainen, ei markkinointikieltä.
8. **Lisenssi**: lähteiden lisenssit on kirjattu, pitkiä lainauksia ei ole.
9. **Tietoturva**: ei salaisuuksia, ei absoluuttisia polkuja, ei loopback-osoitteita.
10. **Rajaukset**: ei JSONia, ei app-repon muutoksia, ei hyväksyntää.

### Vakavuus

Käytä näitä luokkia:

| Luokka | Merkitys |
| :--- | :--- |
| `esto` | estää etenemisen; korjattava ennen tarkistusta |
| `virhe` | rikkoo sääntöä tai skeemaa |
| `varoitus` | heikentää laatua, mutta ei estä etenemistä |
| `huomio` | ihmisen harkintaan jäävä asia |

## Tulos

Kirjoita raportti `tuotanto/kurssit/<kurssi-id>/validointi/<paivays>-tarkistus.md`. Käytä päiväystä muodossa `YYYY-MM-DD`.

```markdown
# Tarkistusraportti – <kurssi-id>

## Yhteenveto

| Luokka | Määrä |
| :--- | ---: |
| esto | 0 |
| virhe | 0 |
| varoitus | 0 |
| huomio | 0 |

## Löydökset

| Luokka | Tiedosto | Rivi | Sääntö | Kuvaus | Ehdotus |
| :--- | :--- | ---: | :--- | :--- | :--- |
| virhe | docs/... | 12 | front matter | ... | ... |

## Kieliversioiden vastaavuus

| Kohde | fi | en | Täsmää |
| :--- | ---: | ---: | :--- |
| Otsikot | 5 | 5 | kyllä |

## Lisenssit

| source_id | Lisenssi | Tila | Huomio |
| :--- | :--- | :--- | :--- |

## Suositus

`luonnos` tai `tarkistettu`. Perustele yhdellä lauseella. Ihminen päättää lopullisesti.
```

## Tarkistuslista

- [ ] En muokannut yhtään luonnosta.
- [ ] En merkinnyt mitään hyväksytyksi.
- [ ] Jokaisella löydöksellä on tiedosto, rivi ja sääntö.
- [ ] Erottelin koneen löydökset ihmisen arvioinnista.
- [ ] Tarkistin kieliversioiden vastaavuuden.
- [ ] Tarkistin lisenssit ja lähdeviitteet.
- [ ] En keksinyt löydöksiä.

## Pysäytys

Pysähdy ja kerro syy, jos:

- luonnoksia ei ole
- lähderekisteri puuttuu
- `validate_course.py` puuttuu; tee silloin vain ihmisen tarkistuslista
- pyyntö vaatii korjaamista tai hyväksyntää
