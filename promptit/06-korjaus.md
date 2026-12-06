---
prompt: 06-korjaus
version: "1.0"
updated: 2026-12-06
language: fi
inputs:
  - tuotanto/kurssit/<kurssi-id>/validointi/<paivays>-tarkistus.md
  - docs/kurssit/<kurssi-id>/luonnos/
  - tuotanto/kurssit/<kurssi-id>/lahteet/lahderekisteri.json
outputs:
  - docs/kurssit/<kurssi-id>/luonnos/ (korjatut tiedostot)
  - tuotanto/kurssit/<kurssi-id>/validointi/<paivays>-korjaukset.md
---

# Korjausprompti

## Tehtävä

Korjaa **vain raportissa kirjatut** validointivirheet. Tee pienin mahdollinen muutos. Älä kirjoita uutta sisältöä äläkä muuta hyväksyntätilaa.

## Syötteet

- validointiraportti
- korjattavat luonnostiedostot
- lähderekisteri
- järjestelmäprompti ja tarvittaessa oppitunti- tai käännösprompti

## Säännöt

### Laajuus

- Korjaa vain raportissa mainitut kohdat.
- Älä korjaa muita asioita, vaikka huomaisit niitä. Kirjaa ne erikseen.
- Älä muotoile koko tiedostoa uudelleen. Muuta vain tarvittavat rivit.
- Älä lisää uusia otsikoita, taulukoita tai väitteitä.
- Älä poista lähdeviitteitä.

### Sisältö

- Säilytä merkitys ja rakenne.
- Jos korjaus vaatii uuden väitteen, merkitse se `(AI, vaatii tarkistuksen)` ja kerro se raportissa.
- Jos korjaus vaatii uuden lähteen, älä keksi sitä. Jätä kohta ennalleen ja merkitse `vaatii_tarkistuksen`.
- Älä hyväksy mitään. Hyväksyntä kuuluu ihmiselle.
- Älä muuta `status`-kenttää.
- Älä kirjoita `approved_by`- tai `approved_commit`-kenttää.
- Älä kirjoita JSONia tai muokkaa app-repoa.

### Järjestys

Korjaa vakavuusjärjestyksessä:

1. `esto`
2. `virhe`
3. `varoitus`
4. `huomio`

Jos korjaus ei ole turvallinen ilman ihmisen päätöstä, jätä se tekemättä ja kirjaa syy.

## Tulos

Päivitä korjatut tiedostot ja kirjoita raportti `tuotanto/kurssit/<kurssi-id>/validointi/<paivays>-korjaukset.md`.

```markdown
# Korjausraportti – <kurssi-id>

## Korjatut

| Tiedosto | Rivi | Sääntö | Korjaus |
| :--- | ---: | :--- | :--- |

## Avoimeksi jääneet

| Tiedosto | Rivi | Sääntö | Syy | Ehdotus |
| :--- | ---: | :--- | :--- | :--- |

## Uudet tarkistettavat

Mahdolliset AI-väitteet ja ihmisen päätöstä vaativat kohdat.
```

Kerro lopuksi, mitkä tarkistukset ajettiin uudelleen ja mitä ei voitu tarkistaa.

## Tarkistuslista

- [ ] Korjasin vain raportin kohtia.
- [ ] Muutos on minimaalinen, ei koko tiedoston uudelleenkirjoitus.
- [ ] En lisännyt uusia väitteitä tai lähteitä.
- [ ] En muuttanut `status`-kenttää.
- [ ] En kirjoittanut JSONia.
- [ ] Kirjasin avoimeksi jääneet kohdat.
- [ ] Ajoin tai kuvasin uudelleentarkistuksen.

## Pysäytys

Pysähdy ja kerro syy, jos:

- validointiraportti puuttuu
- korjaus vaatii uuden lähteen, lisenssin tai ihmisen päätöksen
- raportti on ristiriitainen
- pyyntö koskee hyväksyntää, JSONia tai app-repoon vientiä
- korjaus muuttaisi usean oppitunnin rakennetta
