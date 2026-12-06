---
description: Vie hyväksytyn ja validoidun kurssin app-repoon
argument-hint: <kurssi-id>
allowed-tools: Read, Glob, Grep, Bash(py -3 tyokalut/export_course.py:*)
---

# /vie-appiin <kurssi-id>

Vie hyväksytty ja validoitu kurssi app-repoon.

## Vaiheet

1. Varmista, että kurssi on `hyväksytty` ja validointi on vihreä.
2. Varmista, että `vienti/export.json`-raportille on pohja tai edellinen versio.
3. Aja `py -3 tyokalut/export_course.py --course <kurssi-id>`.
4. Tarkista vientiraportti: `course_id`, `version`, `schema_version`, `source_commit`, `exported_at`, `approved_by`, `app_repo_commit`.
5. Avaa PR app-repoon tai tulosta selkeät vientiohjeet.
6. Odota app-repon CI:tä ja deployta.

## Rajat

- Älä muokkaa app-repon `content-modules/`-kansiota käsin.
- Älä merkitse kurssia `julkaistu`-tilaan ennen app-repon deployta.
- Älä ohita validointia.
- Jos työkalu puuttuu (HUB-053), pysähdy ja kerro se.
