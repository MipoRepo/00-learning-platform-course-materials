# Kurssit

Tämä sivu on kurssikatalogi. Se listaa kaikki hubissa tuotettavat kurssit, niiden tilan ja julkiset lähdeluettelot.

!!! note "Generoitu sivu"
    Tämän sivun generoi `koosta_sivut.py` tiedostoista `tuotanto/kurssit/*/tuotanto.json` ja `lahteet/lahderekisteri.json`. Älä muokkaa sivua käsin.

## Kurssit

| Kurssi | Taso | Kielet | Julkiset lähteet | Tila | Päivitetty | TODO |
| :--- | :--- | :--- | ---: | :--- | :--- | :--- |
| [Fast English (B1–C1) – Demokurssi](fast-english-b1-c2/index.md) | B1-C2 | fi | [0 kpl](fast-english-b1-c2/lahteet.md) | `hyväksytty` | 9.12.2026 | [fast-english-b1-c2 TODO](fast-english-b1-c2/todo.md) |

## Tilat

| Tila | Merkitys | Omistaja |
| :--- | :--- | :--- |
| `luonnos` | keskeneräinen sisältö | tekijä |
| `tarkistettu` | pedagogiikka, lähteet, lisenssi ja kieli tarkistettu | tarkistaja |
| `hyväksytty` | valmis konversioon ja vientiin | hyväksyjä (ihminen) |
| `viety` | vienti tehty app-repoon | `export_course.py` |
| `julkaistu` | app deployattu ja savutesti tehty | app-repon deploy |

Hubi omistaa kolme ensimmäistä tilaa. App omistaa kaksi viimeistä.

## Uuden kurssin lisääminen

1. Aja `/uusi-kurssi <id>` tai `scaffold_course.py`.
2. Täytä `tuotanto/kurssit/<id>/tuotanto.json`.
3. Kirjoita kurssin suunnitelma ja TODO.
4. Aja `koosta_sivut.py`, niin katalogi päivittyy.
