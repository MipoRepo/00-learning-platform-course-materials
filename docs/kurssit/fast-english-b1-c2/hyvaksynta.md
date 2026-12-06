---
title: Fast English – hyväksyntä
---

# Hyväksynnän tila

Tämä sivu kirjaa kurssin hyväksynnän. Hyväksyntä on aina **ihmisen** tekemä. Tekoäly voi valmistella ja tarkistaa, mutta ei hyväksyä.

## Nykyinen tila

| Kenttä | Arvo |
| :--- | :--- |
| Kurssin tila | `luonnos` |
| Hyväksyjä | – |
| Hyväksytty | – |
| Hyväksytty commit | – |
| Seuraava portti | `tarkistettu` |

## Tilat

```text
luonnos → tarkistettu → hyväksytty → viety → julkaistu
```

| Tila | Merkitys | Omistaja |
| :--- | :--- | :--- |
| `luonnos` | Keskeneräinen sisältö | Tekijä |
| `tarkistettu` | Pedagogiikka, lähteet, lisenssi ja kieli tarkistettu | Tarkistaja |
| `hyväksytty` | Valmis konversioon ja vientiin | Hyväksyjä (ihminen) |
| `viety` | Vienti tehty app-repoon | `export_course.py` |
| `julkaistu` | App deployattu ja savutesti tehty | App-repon deploy |

## Historia

| Päiväys | Tila | Tekijä | Huomio | Commit |
| :--- | :--- | :--- | :--- | :--- |
| 5.12.2026 | `luonnos` | Mikko | Kurssin runko luotu | – |

## Säännöt

- Vain `hyväksytty`-tila sallii JSON-konversion ja viennin.
- Hyväksynnästä kirjataan nimi, päiväys ja commit.
- Hylkäys palauttaa tilan `luonnos`-tilaan ja syy kirjataan.
- Erillistä `hylatty`-tilaa ei ole.
- Kurssin tila on hitain yksittäinen tila: jos yksi oppitunti on `luonnos`, koko kurssi ei ole `hyväksytty`.
- `hyvaksynta.md` ja `tuotanto.json` ovat `CODEOWNERS`-suojattuja.
- `validate_course.py` vaatii `approved_commit`-kentän ennen vientiä.
