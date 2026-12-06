# Kurssituotannon hub

[![validate](https://github.com/MipoRepo/00-learning-platform-course-materials/actions/workflows/validate.yml/badge.svg)](https://github.com/MipoRepo/00-learning-platform-course-materials/actions/workflows/validate.yml)
[![pages](https://github.com/MipoRepo/00-learning-platform-course-materials/actions/workflows/pages.yml/badge.svg)](https://github.com/MipoRepo/00-learning-platform-course-materials/actions/workflows/pages.yml)

Tämä repo on oppimisalustan **kurssien suunnittelu- ja tuotantoympäristö**. Se ei ole ajonaikainen palvelu eikä CMS. Valmiit kurssit viedään app-repoon (`learning-platform-app`), joka näyttää ne käyttäjälle.

| Kohde | Linkki |
| :--- | :--- |
| Julkinen sivusto | <https://miporepo.github.io/00-learning-platform-course-materials/> |
| Pää-TODO | [`todo.md`](todo.md) |
| Suunnitelma | `kurssituotannon-mvp-suunnitelma.pdf` (paikallinen, ei gitissä) |
| App-repo | <https://github.com/MipoRepo/learning-platform-app> |

## Työnkulku

```text
lähteet → suunnitelma → Markdown-luonnokset → tarkistus
→ hyväksyntä → JSON → vienti app-repoon → julkaisu
```

## Rakenne

| Polku | Sisältö |
| :--- | :--- |
| `docs/` | Julkinen MkDocs-sivusto: etusivu, katalogi, ohjeet ja kurssien esikatselut |
| `docs/kurssit/<id>/` | Yhden kurssin julkiset sivut, TODO, suunnitelma ja luonnokset |
| `tuotanto/kurssit/<id>/` | Kurssin tuotantometadata, lähderekisteri, ajolokit, JSON ja vienti |
| `mallipohjat/` | Kurssin ja oppitunnin mallipohjat |
| `promptit/` | AI-työnkulun promptit |
| `skeemat/` | App-repon skeemasta generoidut JSON Schemat |
| `tyokalut/` | Kahdeksan tuotantotyökalun skriptit |
| `.claude/` | Claude Coden asetukset ja komennot |

## Pikakäynnistys

```powershell
# Luo virtuaaliympäristö ja asenna riippuvuudet
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Käynnistä esikatselu
mkdocs serve

# Rakenna sivusto tiukassa tilassa
mkdocs build --strict
```

Windowsissa käytetään `py -3`-komentoa ja UTF-8-koodausta (`PYTHONUTF8=1`). CI käyttää `python`-komentoa.

## Tärkeät säännöt

- Vain `hyväksytty`-tilassa oleva sisältö konvertoidaan JSONiksi ja viedään app-repoon.
- Tekoäly ei hyväksy sisältöä; hyväksyntä on aina ihmisen tekemä.
- Alkuperäiset lähteet, purettu teksti ja snapshotit eivät ole gitissä.
- Verkkolähteet luetaan `tuotanto/kurssit/<id>/lahteet/urlit.txt`-tiedostosta; noudossa kunnioitetaan `robots.txt`-tiedostoa.
- Älä muokkaa `skeemat/*.json`-tiedostoja käsin; aja `sync_schema.py`.
- Älä kirjoita app-repon `content-modules/`-kansioon käsin.

## Lisenssi

© 2026 Mikko Pohjola. All rights reserved.
