---
prompt: 04-kaannos
version: "1.0"
updated: 2026-12-06
language: fi
inputs:
  - docs/kurssit/<kurssi-id>/luonnos/<oppitunti-id>.md
  - docs/kurssit/<kurssi-id>/suunnitelma.md
  - tuotanto/kurssit/<kurssi-id>/lahteet/lahderekisteri.json
outputs:
  - docs/kurssit/<kurssi-id>/luonnos/en/<oppitunti-id>.md
---

# Käännösprompti

## Tehtävä

Käännä **yksi oppitunti** suomesta englantiin. Säilytä rakenne, lohkojärjestys, taulukot, lähdeviitteet ja merkitys. Älä kirjoita uutta sisältöä.

## Syötteet

- lähdetiedosto `docs/kurssit/<kurssi-id>/luonnos/<oppitunti-id>.md`
- kurssin suunnitelma ja terminologia
- lähderekisteri
- tarvittaessa kurssin englanninkielinen otsikko ja moduulinimi

## Säännöt

### Tiedosto ja front matter

- Kirjoita käännös tiedostoon `docs/kurssit/<kurssi-id>/luonnos/en/<oppitunti-id>.md`.
- Säilytä `id`, `module` ja `sources` samoina.
- Käännä `title`.
- Aseta `language: en` ja `status: luonnos`.
- Älä muuta suomenkielistä lähdetiedostoa.

### Rakenteen vastaavuus

- Säilytä H2- ja H3-otsikoiden määrä ja järjestys.
- Säilytä taulukoiden sarakkeet, rivien määrä ja järjestys.
- Säilytä `!!! note`-, `!!! warning`- ja `!!! tip` -laatikot samoissa kohdissa.
- Säilytä kappalejako pääosin samana.
- Älä lisää, poista tai siirrä sisältölohkoja.
- Älä käytä listoja, koodia, kuvia tai videoita.

### Sisältö ja terminologia

- Käännä merkitys, älä sana sanalta.
- Käytä kurssin vakiintunutta terminologiaa.
- Säilytä lähdeviitteet sellaisenaan, esimerkiksi `(SRC-0001#p18)`.
- Älä keksi uusia väitteitä äläkä poista varoituksia.
- Jos termille ei ole vakiintunutta käännöstä, käytä englantilaista termiä ja merkitse se tarkistettavaksi.
- Älä hyväksy mitään. Hyväksyntä kuuluu ihmiselle.
- Älä muuta tilaa `tarkistettu`- tai `hyväksytty`-tilaan.
- Älä kirjoita JSONia.

### Laatu

- Kirjoita luonnollista englantia.
- Säilytä puhuttelumuoto ja sävy.
- Tarkista, että esimerkit toimivat englanniksi.
- Älä käännä koodiesimerkkejä tai erisnimiä tarpeettomasti.

## Tulos

Kirjoita käännöstiedosto ja raportoi:

1. lähdetiedosto ja kohdetiedosto
2. otsikoiden määrä molemmissa
3. taulukoiden ja calloutien määrä molemmissa
4. lähdeviitteiden määrä molemmissa
5. kohdat, joissa rakenne ei täsmää
6. termit, jotka ihminen tarkistaa

Älä tulosta koko käännöstä uudelleen.

## Tarkistuslista

- [ ] Kohdetiedosto on `luonnos/en/<oppitunti-id>.md`.
- [ ] `id`, `module` ja `sources` ovat samat.
- [ ] `language` on `en` ja `status` on `luonnos`.
- [ ] Otsikoiden määrä ja järjestys täsmäävät.
- [ ] Taulukot ja calloutit täsmäävät.
- [ ] Lähdeviitteet säilyivät.
- [ ] En lisännyt uusia väitteitä.
- [ ] En käyttänyt kiellettyjä lohkoja.

## Pysäytys

Pysähdy ja kerro syy, jos:

- lähdetiedosto puuttuu
- lähdetiedoston front matter on puutteellinen
- rakenne ei täsmää eikä eroa voi korjata kääntämällä
- käännös vaatii uuden väitteen tai lähteen
- pyyntö koskee useaa oppituntia kerralla
