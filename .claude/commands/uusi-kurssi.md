---
description: Luo uuden kurssin rungon docs/ ja tuotanto/ -kansioihin
argument-hint: <kurssi-id>
allowed-tools: Read, Glob, Grep, Write, Bash(py -3 tyokalut/scaffold_course.py:*), Bash(py -3 tyokalut/koosta_sivut.py:*)
---

# /uusi-kurssi <kurssi-id>

Luo uuden kurssin runko hubiin.

## Vaiheet

1. Tarkista, että `<kurssi-id>` on pieni, väliviivallinen ja yksilöllinen.
2. Tarkista, ettei `docs/kurssit/<kurssi-id>/` tai `tuotanto/kurssit/<kurssi-id>/` ole jo olemassa.
3. Aja `py -3 tyokalut/scaffold_course.py --id <kurssi-id>`.
4. Jos työkalua ei ole vielä toteutettu (HUB-030), pysähdy ja kerro se. Älä luo tiedostoja käsin.
5. Täytä `tuotanto/kurssit/<kurssi-id>/tuotanto.json`-tiedoston pakolliset kentät.
6. Aja `py -3 tyokalut/koosta_sivut.py`, niin katalogi ja julkinen lähdeluettelo päivittyvät.
7. Näytä luodut polut ja seuraava tehtävä.

## Rajat

- Älä kirjoita app-repoon.
- Älä hyväksy kurssia.
- Älä commitoi alkuperäisiä lähteitä.
- Älä kirjoita `.json`-tiedostoihin kommentteja.
