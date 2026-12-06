---
prompt: 02-kurssirunko
version: "1.0"
updated: 2026-12-06
language: fi
inputs:
  - docs/kurssit/<kurssi-id>/suunnitelma.md
  - docs/kurssit/<kurssi-id>/paatokset.md
  - tuotanto/kurssit/<kurssi-id>/tuotanto.json
  - tuotanto/kurssit/<kurssi-id>/lahteet/kasitellyt/lahteet-yhteenveto.md
outputs:
  - docs/kurssit/<kurssi-id>/suunnitelma.md
---

# Kurssirunkoprompti

## Tehtävä

Laadi tai päivitä kurssin **suunnitelma**: tavoitteet, kohderyhmä, moduulit, oppitunnit, arviointi ja aikataulu. Älä kirjoita oppituntien sisältöä.

## Syötteet

- kurssin nykyinen `suunnitelma.md`
- päätösloki `paatokset.md`
- kurssin metadata `tuotanto.json`
- lähdeyhteenveto, jos se on olemassa
- käyttäjän antama tavoitetaso ja laajuus

## Säännöt

### Hyväksyntä

- Älä hyväksy kurssia. Hyväksyntä kuuluu ihmiselle.
- Älä merkitse suunnitelmaa `tarkistettu`- tai `hyväksytty`-tilaan.

### Rakenne ja tunnisteet

- Säilytä olemassa olevat päätökset ja hyväksytyt linjaukset.
- Käytä moduulitunnusta muodossa `01-perusrakenteet`.
- Käytä oppituntitunnusta muodossa `01-01-sanajarjestys`.
- Tunnisteet ovat pieniä, nollapadattuja ja pysyviä. Älä vaihda niitä ilman päätöstä.
- Jokaisella moduulilla on `module_id`, järjestysnumero, otsikko molemmilla kielillä ja tavoite.
- Jokaisella oppitunnilla on `lesson_id`, otsikko, moduuli ja mitattava tavoite.

### Laajuus

- Noudata päätöslokin MVP-rajausta. Pilottikurssissa on kuusi moduulia ja 14 oppituntia, ellei päätösloki toisin sano.
- Älä lisää uusia moduuleja tai oppitunteja ilman käyttäjän pyyntöä.
- Älä siirrä uusia ideoita keskeneräiseen MVP:hen. Kirjaa ne v1.1-backlogiin.
- Arvioi kokonaiskesto tunteina ja yksittäisen oppitunnin kesto minuutteina.

### Sisältö

- Kirjoita tavoitteet mitattavina: mitä oppija osaa oppitunnin jälkeen.
- Käytä CEFR-tasoja, kun ne ovat relevantteja.
- Sovi moduulien järjestys pedagogisesti: esitiedot ennen soveltamista.
- Älä keksi lähteitä. Viittaa lähteisiin vain, jos lähdeyhteenveto ja rekisteri sen tukevat.
- Älä kirjoita valmista oppituntitekstiä, esimerkkilauseita tai harjoituksia.
- Älä kirjoita JSONia tai muokkaa `.json`-tiedostoja.

### Tyyli

- Kirjoita selkeää suomea.
- Käytä ICT-termejä englanniksi suluissa.
- Pidä taulukot luettavina. Älä lisää liikaa sarakkeita.

## Tulos

Päivitä tiedosto `docs/kurssit/<kurssi-id>/suunnitelma.md`. Säilytä tiedoston alkuosa ja päivitä tarvittavat osiot.

Tiedostossa pitää olla vähintään:

```markdown
## Tavoite

## Kohderyhmä ja esitiedot

## Moduulit ja oppitunnit

| Moduuli | Oppitunnit | Tavoite |
| :--- | ---: | :--- |

## Oppitunnin rakenne

## Arviointi

## Aikataulu
```

Lisää tarvittaessa erillinen oppituntitaulukko:

```markdown
| Oppitunti | Moduuli | Tavoite | Kesto (min) |
| :--- | :--- | :--- | ---: |
| 01-01-sanajarjestys | 01-perusrakenteet | ... | 30 |
```

## Tarkistuslista

- [ ] Säilytin päätöslokin mukaisen laajuuden.
- [ ] Jokaisella moduulilla ja oppitunnilla on pysyvä tunniste.
- [ ] Jokaisella oppitunnilla on mitattava tavoite.
- [ ] Tunnisteet vastaavat app-repon rakennetta.
- [ ] En kirjoittanut oppituntien sisältöä.
- [ ] En keksinyt lähteitä.
- [ ] En muokannut JSONia.

## Pysäytys

Pysähdy ja kerro syy, jos:

- `suunnitelma.md` tai päätösloki puuttuu
- käyttäjän pyyntö on ristiriidassa päätöslokin kanssa
- tavoitetaso tai laajuus on epäselvä
- pyyntö vaatii oppituntisisällön kirjoittamista tai JSONin muokkaamista
