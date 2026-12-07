---
title: Fast English – luonnokset
status: luonnos
---

# Luonnokset

!!! warning "Luonnos"
    Tämä on Markdown-esikatselu ennen JSON-konversiota. Sisältöä ei ole tarkistettu eikä hyväksytty.

Luonnokset kirjoitetaan tähän kansioon yksi tiedosto per oppitunti. Tiedostonimi on sama kuin app-repon oppituntitunnus, esimerkiksi `01-01-sanajarjestys.md`. Suomenkielinen perusversio on tässä kansiossa ja englanninkielinen käännös alikansiossa `en/` samalla tiedostonimellä.

## Oppitunnit

| Oppitunti | Tiedosto | Tila |
| :--- | :--- | :--- |
| 1.1 Sanajärjestys (SVOMPT) | `01-01-sanajarjestys.md` | ei aloitettu |
| 1.2 Kysymyslauseet | `01-02-kysymyslauseet.md` | ei aloitettu |
| 2.1 Preesens ja progressiivi | `02-01-preesens.md` | ei aloitettu |
| 2.2 Menneet aikamuodot | `02-02-menneet.md` | ei aloitettu |
| 2.3 Epäsuora esitys | `02-03-epasuora.md` | ei aloitettu |
| 3.1 Kollokaatiot | `03-01-kollokaatiot.md` | ei aloitettu |
| 3.2 Idiomit | `03-02-idiomit.md` | ei aloitettu |
| 3.3 Sananmuodostus | `03-03-sananmuodostus.md` | ei aloitettu |
| 4.1 Muodollinen rekisteri | `04-01-muodollinen.md` | ei aloitettu |
| 4.2 Epämuodollinen rekisteri | `04-02-epamuodollinen.md` | ei aloitettu |
| 5.1 Ääntäminen ja rytmi | `05-01-aantaminen.md` | ei aloitettu |
| 5.2 Sujuva puhe | `05-02-sujuvuus.md` | ei aloitettu |
| 6.1 C1–C2-taitotaso | `06-01-taitotaso.md` | ei aloitettu |
| 6.2 Koeharjoittelu | `06-02-koe.md` | ei aloitettu |

## Luonnoksen rakenne

Jokainen luonnos alkaa front matterilla:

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

Front matter on authoring-metadataa. `build_course_json.py` poimii siitä tarvittavat kentät.

## Tuetut lohkot

| Markdown | JSON-lohko |
| :--- | :--- |
| H2, H3 | `heading` |
| Leipäteksti | `paragraph` |
| Taulukko | `table` |
| `!!! note`, `!!! warning`, `!!! tip` | `callout` |
| Lista, koodi, kuva, video | Hylätään MVP:ssä |

## Kirjoitusohje

1. Kirjoita yksi oppitunti kerrallaan.
2. Käytä lyhyitä kappaleita ja konkreettisia esimerkkejä.
3. Merkitse jokainen väite lähteeseen tai AI-tiedoksi.
4. Älä käytä listoja tai kuvia, koska ne hylätään konversiossa.
5. Tarkista, että tiedostonimi vastaa app-repon tunnusta.
