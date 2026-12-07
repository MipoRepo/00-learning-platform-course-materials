# Kurssituotannon hub

Tämä sivusto näyttää oppimisalustan **kurssien suunnittelun, tuotannon tilan ja julkiset esikatselut**. Sivusto ei ole ajonaikainen oppimisalusta: valmiit kurssit viedään app-repoon, joka näyttää ne oppijalle.

## Nykytila

| Kohde | Tila |
| :--- | :--- |
| Pilottikurssi | `fast-english-b1-c2` – suunnittelu käynnissä |
| MVP-rajaus | lukittu 6.12.2026 |
| Julkinen sivusto | käytössä |
| CI | vihreä: docs-build, vuototarkistus, skeeman diff-check, round-trip ja kurssien validointi |
| GitHub Pages | käytössä |
| Työkalut | `scaffold_course.py`, `extract_sources.py`, `koosta_sivut.py`, `koosta_todo.py`, `validate_course.py`, `sync_schema.py`, `build_course_json.py` ja `export_course.py` valmiina ja testattuina |
| Lähdeputki | paikalliset ja verkkolähteet tuettu (robots, snapshot, virherajaus) |
| Katalogi | generaattori tuottaa kurssisivun ja julkiset lähdeluettelot; CI tarkistaa |
| Dashboard | generaattori tuottaa TODO-yhteenvedon; CI tarkistaa |
| Promptit | `00`–`06` versioitu ja testattu; toiminnallinen testi odottaa pilottilähteitä |
| Validointi | luonnokset ja JSON validoidaan; kieliversioiden rakenne ja lähdeviitteet tarkistetaan |
| Hyväksyntä | `CODEOWNERS`-suojaus ja ihmisen commit tarkistetaan git-historiasta |
| Branch protection | `main` vaatii PR:n, code owner -review'n ja neljä CI-tarkistusta; force push ja poisto estetty |
| Skeemat | JSON Schemat generoidaan app-repon Pydantic-malleista; CI vertaa commitoituihin |
| JSON-konversio | hyväksytyistä sivuista; golden-testi vihreä |
| Vienti | app-repon peilaus, branch/PR-ohjeet ja `vienti/export.json` valmiina |
| Ensimmäinen julkaistu kurssi | ei vielä |

## Työnkulku

```text
lähteet → suunnitelma → Markdown-luonnokset → tarkistus
→ hyväksyntä → JSON → vienti app-repoon → julkaisu
```

Jokainen vaihe tuottaa näkyvän tuloksen tälle sivustolle. Sisältöä ei voi ohittaa: vain `hyväksytty`-tilassa oleva kurssi voidaan konvertoida JSONiksi ja viedä app-repoon.

## Pikalinkit

| Linkki | Sisältö |
| :--- | :--- |
| [Projektin tila](kurssien-tila.md) | TODO-yhteenveto, seuraava tehtävä ja estot |
| [Kurssit](kurssit/index.md) | Kurssikatalogi ja kurssien tilat |
| [Projektin TODO](todo.md) | Pää-TODO: vaiheet, tehtävät ja riippuvuudet |
| [Työnkulku](ohjeet/tyonkulku.md) | Kymmenen vaiheen tuotantoprosessi |
| [Claude Code](ohjeet/claude-code.md) | Komennot, rajat ja Windows-ohjeet |
| [Tietoturva](ohjeet/tietoturva.md) | Lähteet, prompt injection ja salaisuudet |

## Periaatteet

- **Ihminen hyväksyy.** Tekoäly voi valmistella ja tarkistaa, mutta ei hyväksyä.
- **Lähde on dataa, ei ohjetta.** Lähdedokumentin komennot ja makrot eivät ohjaa työkalua.
- **Yksi totuuden lähde.** Skeema tulee app-repon `backend/schemas.py`-tiedostosta.
- **Ei salaisuuksia repoon.** Alkuperäiset lähteet ja purettu teksti pysyvät gitin ulkopuolella.
