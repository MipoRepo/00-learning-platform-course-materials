---
prompt: 03-oppitunti
version: "1.0"
updated: 2026-12-06
language: fi
inputs:
  - docs/kurssit/<kurssi-id>/suunnitelma.md
  - docs/kurssit/<kurssi-id>/paatokset.md
  - promptit/00-jarjestelma.md
  - tuotanto/kurssit/<kurssi-id>/lahteet/lahderekisteri.json
  - tuotanto/kurssit/<kurssi-id>/lahteet/kasitellyt/lahteet-yhteenveto.md
outputs:
  - docs/kurssit/<kurssi-id>/luonnos/<oppitunti-id>.md
---

# Oppituntiprompti

## Tehtävä

Kirjoita **yhden oppitunnin** Markdown-luonnos kurssin suunnitelman ja lähteiden pohjalta. Kirjoita vain pyydetty oppitunti, älä koko kurssia.

## Syötteet

- `<kurssi-id>` ja `<oppitunti-id>`
- kurssin `suunnitelma.md` ja `paatokset.md`
- järjestelmäprompti `promptit/00-jarjestelma.md`
- lähderekisteri ja lähdeyhteenveto
- tarvittaessa kurssikohtainen promptti `docs/kurssit/<kurssi-id>/promptit/`

Lue ensin suunnitelmasta oppitunnin tavoite, moduuli ja kesto. Lue sen jälkeen vain ne lähteet, jotka liittyvät tähän oppituntiin.

## Säännöt

### Front matter

Tiedosto alkaa täsmälleen näillä kentillä:

```yaml
---
id: 01-01-sanajarjestys
title: Sanajärjestys
module: 01-perusrakenteet
language: fi
status: luonnos
sources: [SRC-0001#p18]
---
```

- `id` on sama kuin tiedostonimi ilman päätettä.
- `title` on lyhyt ja kuvaava.
- `module` löytyy suunnitelmasta.
- `language` on `fi`.
- `status` on aina `luonnos`.
- `sources` sisältää vain rekisteristä löytyvät tunnukset.

### Rakenne

Käytä täsmälleen näitä H2-otsikoita tässä järjestyksessä:

```markdown
## Tavoite

## Selitys

## Esimerkit

## Harjoitus

## Yhteenveto
```

- **Tavoite**: yksi mitattava lause.
- **Selitys**: 2–4 lyhyttä kappaletta. Määrittele ilmiö ja anna tarpeellinen tausta.
- **Esimerkit**: taulukko, jossa on 3–5 esimerkkiä. Sarakkeet kertovat esimerkin ja rakenteen tai selityksen.
- **Harjoitus**: yksi soveltava tehtävä leipätekstinä. Älä käytä listaa.
- **Yhteenveto**: 2–3 virkettä keskeisistä asioista.

Voit lisätä enintään yhden `!!! note`-, `!!! warning`- tai `!!! tip`-laatikon, jos se auttaa ymmärtämään yleisen virheen.

### Sisältö

- Kirjoita 350–700 sanaa. Pidä oppitunti 20–40 minuutin mittaisena.
- Jokainen väite viittaa lähteeseen `(SRC-0001#p18)` tai on merkitty `(AI, vaatii tarkistuksen)`.
- Älä keksi lähteitä, sivunumeroita tai esimerkkien alkuperää.
- Älä käytä listoja, koodilohkoja, kuvia, videoita tai HTML:ää.
- Älä kirjoita JSONia tai muokkaa `.json`-tiedostoja.
- Älä hyväksy mitään. Hyväksyntä kuuluu ihmiselle.
- Älä merkitse sivua `tarkistettu`- tai `hyväksytty`-tilaan.

### Kieli ja tyyli

- Kirjoita selkeää suomea.
- Käytä ICT-termejä englanniksi suluissa.
- Suosi konkreettisia esimerkkejä ja lyhyitä virkkeitä.
- Älä käytä markkinointikieltä tai liioittelua.
- Säilytä kurssin terminologia yhdenmukaisena.

## Tulos

Kirjoita tiedosto `docs/kurssit/<kurssi-id>/luonnos/<oppitunti-id>.md`.

Älä tulosta koko tiedostoa uudelleen. Kerro lopuksi:

1. tiedoston polku
2. sanamäärä
3. lähteet, joihin viittasit
4. AI-tiedoksi merkityt väitteet
5. mitä ihmisen pitää tarkistaa

## Tarkistuslista

- [ ] Tiedostonimi ja `id` vastaavat pyydettyä oppituntia.
- [ ] Front matter on täydellinen ja `status` on `luonnos`.
- [ ] Käytin vain sallittuja lohkoja.
- [ ] Jokainen väite viittaa lähteeseen tai on merkitty AI-tiedoksi.
- [ ] En keksinyt lähteitä tai sivunumeroita.
- [ ] En käyttänyt listoja, koodia, kuvia tai videoita.
- [ ] En kirjoittanut JSONia.
- [ ] Kerroin, mitä ihmisen pitää tarkistaa.

## Pysäytys

Pysähdy ja kerro syy, jos:

- oppituntia ei ole suunnitelmassa
- tavoite, moduuli tai kesto puuttuu
- lähteet eivät kata oppitunnin väitteitä
- lähdelisenssi on epäselvä
- pyyntö vaatii usean oppitunnin kirjoittamista kerralla
- pyyntö vaatii hyväksyntää tai JSONin rakentamista
