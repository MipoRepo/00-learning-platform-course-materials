---
title: Fast English – TODO
---

# Fast English (B1 → C1) – kurssin TODO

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
| FEC-001 | Suunnittelu | Vahvista tavoitteet ja kohderyhmä | – | done | Tavoitteet, esitiedot ja arviointi kirjattu `suunnitelma.md`-sivulle. |
| FEC-002 | Lähteet | Kokoa pilottilähteet | FEC-001 | done | Lähteet ovat `lahteet/alkuperaiset/`-kansiossa ja lisenssit kirjattu. |
| FEC-003 | Lähteet | Aja lähteiden poiminta | FEC-002 | done | Jokaisella lähteellä on `source_id`, SHA-256 ja poimintaraportti. |
| FEC-004 | Lähteet | Tarkista poiminnat ihmisenä | FEC-003 | done | Epävarmat kohdat on merkitty ja tarkistettu. |
| FEC-005 | Suunnittelu | Laadi moduuli- ja oppituntirakenne | FEC-004 | done | Moduulit, oppitunnit ja tavoitteet ovat taulukkona `suunnitelma.md`-sivulla. |
| FEC-006 | Luonnos | Kirjoita oppitunti `00-01-kurssin-periaatteet` | FEC-005 | done | Markdown, front matter, lähdeviitteet ja tuetut lohkot valmiina. |
| FEC-007 | Luonnos | Kirjoita loput oppitunnit | FEC-006 | done | Kaikki 41 suunnitelman oppituntia ovat `luonnos/`-kansiossa, front matter ja lähdeviitteet valmiina. |
| FEC-008 | Käännös | Käännä sisältö englanniksi | FEC-007 | blocked | Odottaa erillistä käännösvaihetta; kurssi on toistaiseksi suomenkielinen. |
| FEC-009 | Tarkistus | Tarkista pedagogiikka, kieli ja lisenssit | FEC-004, FEC-007 | done | Sivut ovat `tarkistettu`-tilassa ja huomiot kirjattu. |
| FEC-010 | Hyväksyntä | Hyväksy kurssi | FEC-009 | done | Ihminen on merkinnyt kurssin `hyväksytty`-tilaan ja kirjannut commitin. |
| FEC-011 | JSON | Rakenna app-JSON | FEC-010 | done | `build_course_json.py` tuottaa deterministisen JSONin hyväksytyistä sivuista. |
| FEC-012 | JSON | Validoi JSON | FEC-011 | done | `validate_course.py` on vihreä: tunnisteet, rakenne, lohkot ja lähteet. |
| FEC-013 | Vienti | Vie kurssi app-repoon | FEC-012 | done | `export_course.py` tuottaa branchin ja PR:n sekä `vienti/export.json`-raportin. |
| FEC-014 | Julkaisu | Varmista julkaisu appissa | FEC-013 | todo | App-repon CI on vihreä, deploy onnistuu ja kurssi näkyy appissa. |
| FEC-015 | Jälkityö | Järjestä demokurssin sisältö uudelleen | FEC-014 | todo | Moduuli- ja oppituntijärjestys, otsikointi ja linkitys tarkistettu; muutos kirjattu `paatokset.md`-sivulle. Vaihdettu: järjestely tehty nyt (Moduuli 0–6, 31 oppituntia, C2 pakollinen). |

## Seuraava tehtävä

!!! tip "Aloita tästä"
    **FEC-014** – Varmista julkaisu appissa: deploy GitHubista Azureen ja savutesti julkaistua ympäristöä vasten. Kurssi on jo hyväksytty, rakennettu JSONiksi, viety app-repoon ja mergattu `main`:iin; app-repon CI on vihreä.

Kurssin seuraava portti on FEC-014 (deploy). Tehtävä **FEC-015** järjestää sisällön uudelleen vasta, kun MVP v1 on julkaistu appissa.

## Estot

| Este | Vaikutus | Ratkaisu |
| :--- | :--- | :--- |
| Lähdelisenssi epäselvä | Sisältöä ei voi julkaista | Pyydä lupa tai vaihda lähde |
| Englanninkieliset käännökset puuttuvat | Appissa näkyy vain suomi | Lisää käännökset erillisenä vaiheena |
| App-palvelinta ei ole vielä julkaistu | Kurssi ei näy oppijoille | Deploy GitHubista Azureen (FEC-014) |
