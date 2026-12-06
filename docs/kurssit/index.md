# Kurssit

Tämä sivu on kurssikatalogi. Se listaa kaikki hubissa tuotettavat kurssit, niiden tilan ja julkiset esikatselut.

!!! note "Generoitu sivu"
    Tuotannossa tämän sivun generoi `koosta_sivut.py` tiedostoista `tuotanto/kurssit/*/tuotanto.json`. Älä muokkaa taulukkoa käsin, kun generaattori on käytössä (HUB-035). Siihen asti taulukko on ylläpidetty käsin.

## Kurssit

| Kurssi | Taso | Kielet | Moduulit | Oppitunnit | Tila | Päivitetty |
| :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| [Fast English (B1 → C2)](fast-english-b1-c2/index.md) | B1–C2 | fi, en | 6 (luonnos) | 14 (luonnos) | `luonnos` | 5.12.2026 |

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
4. Lisää kurssi katalogiin (toistaiseksi käsin, myöhemmin generaattorilla).
