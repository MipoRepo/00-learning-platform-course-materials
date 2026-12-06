---
description: Validoi hyväksytyn sisällön ja muodostaa app-JSONin
argument-hint: <kurssi-id>
allowed-tools: Read, Glob, Grep, Bash(py -3 tyokalut/build_course_json.py:*), Bash(py -3 tyokalut/validate_course.py:*)
---

# /rakenna-json <kurssi-id>

Validoi hyväksytty sisältö ja muodosta app-JSON.

## Vaiheet

1. Varmista, että kurssi on `hyväksytty`-tilassa ja `tuotanto.json` sisältää `approved_commit`-kentän.
2. Varmista, että jokainen sivu on `hyväksytty`.
3. Aja `py -3 tyokalut/build_course_json.py --course <kurssi-id>`.
4. Aja `py -3 tyokalut/validate_course.py --course <kurssi-id>`.
5. Tarkista, että `sisalto/course.json` ja kieliversiot ovat syntyneet.
6. Kirjaa tulos `tuotanto/kurssit/<kurssi-id>/validointi/`-kansioon.

## Rajat

- Älä rakenna JSONia keskeneräisestä sisällöstä.
- Älä muokkaa generoitua JSONia käsin.
- Älä kirjoita app-repoon.
- Jos työkalu puuttuu (HUB-051), pysähdy ja kerro se.
