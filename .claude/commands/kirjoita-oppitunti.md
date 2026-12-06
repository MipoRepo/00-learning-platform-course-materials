---
description: Kirjoittaa yhden oppitunnin Markdown-luonnoksen
argument-hint: <kurssi-id> <oppitunti-id>
allowed-tools: Read, Glob, Grep, Write
---

# /kirjoita-oppitunti <kurssi-id> <oppitunti-id>

Kirjoita yhden oppitunnin Markdown-luonnos.

## Vaiheet

1. Lue `docs/kurssit/<kurssi-id>/suunnitelma.md` ja kurssin TODO.
2. Lue järjestelmäprompti `promptit/00-jarjestelma.md` ja oppituntiprompti `promptit/03-oppitunti.md`.
3. Lue lähderekisteri `tuotanto/kurssit/<kurssi-id>/lahteet/lahderekisteri.json`.
4. Kirjoita tiedosto `docs/kurssit/<kurssi-id>/luonnos/<oppitunti-id>.md`.
5. Käytä front matteria: `id`, `title`, `module`, `language`, `status: luonnos`, `sources`.
6. Käytä vain tuettuja lohkoja: otsikko, kappale, taulukko ja callout.
7. Merkitse jokainen väite lähteeseen tai AI-tiedoksi.

## Rajat

- Älä kirjoita JSONia.
- Älä merkitse sivua `tarkistettu`- tai `hyväksytty`-tilaan.
- Älä käytä listoja, koodia, kuvia tai videoita.
- Älä keksi lähdeviitteitä.
