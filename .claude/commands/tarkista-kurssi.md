---
description: Ajaa kurssin laadun tarkistukset ja listaa korjattavat kohdat
argument-hint: <kurssi-id>
allowed-tools: Read, Glob, Grep, Bash(py -3 tyokalut/validate_course.py:*)
---

# /tarkista-kurssi <kurssi-id>

Aja kurssin laadun tarkistukset.

## Vaiheet

1. Lue `docs/kurssit/<kurssi-id>/hyvaksynta.md` ja `todo.md`.
2. Aja `py -3 tyokalut/validate_course.py --course <kurssi-id> --drafts`.
3. Tarkista ihmisenä:
   - pedagoginen eteneminen ja esitiedot
   - väitteiden totuudenmukaisuus ja lähdeviitteet
   - lisenssi ja lainausten pituus
   - kielen oikeellisuus ja terminologia
   - kieliversioiden vastaavuus
4. Listaa korjattavat kohdat tiedostopolkuineen.
5. Ehdota seuraavaa tilaa: `luonnos` tai `tarkistettu`.

## Rajat

- Älä merkitse kurssia `hyväksytty`-tilaan.
- Älä ohita validointia `--force`-lipulla.
- Älä muokkaa skeemaa käsin.
- Jos työkalu puuttuu (HUB-048), tee vain ihmisen tarkistuslista.
