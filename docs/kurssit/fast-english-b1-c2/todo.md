---
title: Fast English – TODO
---

# Fast English (B1 → C2) – kurssin TODO

Tämä on **kurssikohtainen TODO**. Projektin yleiset tehtävät ovat [pää-TODOssa](../../todo.md). Tehtävät etenevät järjestyksessä: älä aloita tehtävää ennen kuin sen `Riippuu`-tehtävät ovat `done`.

| Tila | Merkitys |
| :--- | :--- |
| `todo` | ei aloitettu |
| `doing` | työn alla |
| `review` | odottaa tarkistusta |
| `done` | valmis |
| `blocked` | estetty |

## Tehtävät

| ID | Vaihe | Tehtävä | Riippuu | Tila | Valmis kun |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FEC-001 | Suunnittelu | Vahvista tavoitteet ja kohderyhmä | – | todo | Tavoitteet, esitiedot ja arviointi kirjattu `suunnitelma.md`-sivulle. |
| FEC-002 | Lähteet | Kokoa pilottilähteet | FEC-001 | todo | Lähteet ovat `lahteet/alkuperaiset/`-kansiossa ja lisenssit kirjattu. |
| FEC-003 | Lähteet | Aja lähteiden poiminta | FEC-002 | todo | Jokaisella lähteellä on `source_id`, SHA-256 ja poimintaraportti. |
| FEC-004 | Lähteet | Tarkista poiminnat ihmisenä | FEC-003 | todo | Epävarmat kohdat on merkitty ja tarkistettu. |
| FEC-005 | Suunnittelu | Laadi moduuli- ja oppituntirakenne | FEC-004 | todo | Moduulit, oppitunnit ja tavoitteet ovat taulukkona `suunnitelma.md`-sivulla. |
| FEC-006 | Luonnos | Kirjoita oppitunti `01-01-sanajarjestys` | FEC-005 | todo | Markdown, front matter, lähdeviitteet ja tuetut lohkot valmiina sekä promptin toiminnallinen testi kirjattuna `ajot/`-lokkiin. |
| FEC-007 | Luonnos | Kirjoita loput oppitunnit | FEC-006 | todo | Kaikki suunnitelman oppitunnit ovat `luonnos/`-kansiossa. |
| FEC-008 | Käännös | Käännä sisältö englanniksi | FEC-007 | todo | `en`-versioilla on sama rakenne ja lohkojärjestys kuin `fi`-versioilla. |
| FEC-009 | Tarkistus | Tarkista pedagogiikka, kieli ja lisenssit | FEC-008 | todo | Sivut ovat `tarkistettu`-tilassa ja huomiot kirjattu. |
| FEC-010 | Hyväksyntä | Hyväksy kurssi | FEC-009 | todo | Ihminen on merkinnyt kurssin `hyväksytty`-tilaan ja kirjannut commitin. |
| FEC-011 | JSON | Rakenna app-JSON | FEC-010 | todo | `build_course_json.py` tuottaa deterministisen JSONin hyväksytyistä sivuista. |
| FEC-012 | JSON | Validoi JSON | FEC-011 | todo | `validate_course.py` on vihreä: tunnisteet, rakenne, lohkot ja lähteet. |
| FEC-013 | Vienti | Vie kurssi app-repoon | FEC-012 | todo | `export_course.py` tuottaa branchin ja PR:n sekä `vienti/export.json`-raportin. |
| FEC-014 | Julkaisu | Varmista julkaisu appissa | FEC-013 | todo | App-repon CI on vihreä, deploy onnistuu ja kurssi näkyy appissa. |

## Seuraava tehtävä

!!! tip "Aloita tästä"
    **FEC-001** – Vahvista tavoitteet ja kohderyhmä. Täytä sen jälkeen `suunnitelma.md`-sivun tavoitteet ja arviointi.

## Estot

| Este | Vaikutus | Ratkaisu |
| :--- | :--- | :--- |
| Lähdelisenssi epäselvä | Sisältöä ei voi julkaista | Pyydä lupa tai vaihda lähde |
| App-repon skeema puuttuu | JSON-validointi estyy | Toteuta `sync_schema.py` (HUB-050) |
| Ensimmäinen oppitunti ei valmistu | Koko ketjua ei voi testata | Pidä oppitunti pienenä ja hyväksy se ensin |
