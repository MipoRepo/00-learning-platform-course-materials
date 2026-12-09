# Kurssituotannon tila

Tämä sivu kokoaa pää-TODO:n ja kurssien TODOt. Sivu generoidaan `todo.md`- ja `docs/kurssit/<id>/todo.md`-tiedostoista työkalulla `koosta_todo.py`.

!!! warning "Generoitu sivu"
    Älä muokkaa tätä sivua käsin. Päivitä TODO-tiedostot ja aja `koosta_todo.py` uudelleen.

## Yhteenveto

| Kohde | Arvo |
| :--- | ---: |
| Tehtäviä yhteensä | 80 |
| Valmiit | 57 |
| Työn alla | 1 |
| Tarkistuksessa | 2 |
| Estetty | 2 |
| Aloittamatta | 18 |
| Valmiusaste | 71 % |
| MVP-valmius | 78 % (57/73) |

Pää-TODO: `todo.md` (versio 1.18, päiväys 8.12.2026). Projektin tila: Toteutus käynnissä – pilottikurssin 16 oppituntia luonnosteltu.

## Pää-TODO:n vaiheet

| Vaihe | Tehtäviä | Valmiit | Työn alla | Aloittamatta | Valmius |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Vaihe 0 – Päätökset ja repo | 8 | 8 | 0 | 0 | 100 % |
| Vaihe 1 – Runko ja sivusto | 17 | 17 | 0 | 0 | 100 % |
| Vaihe 2 – Lähdeputki | 9 | 8 | 0 | 0 | 89 % |
| Vaihe 3 – Sisältö ja hyväksyntä | 9 | 7 | 0 | 1 | 78 % |
| Vaihe 4 – JSON ja vienti | 7 | 5 | 0 | 2 | 71 % |
| Vaihe 5 – CI ja julkaisu | 8 | 7 | 0 | 1 | 88 % |
| Vaihe 6 – v1.1 backlog | 7 | 0 | 0 | 7 | 0 % |

## Seuraava tehtävä

!!! tip "Aloita tästä"
    **HUB-046** – Toteuta tarkistusprosessi. Vaihe: Vaihe 3 – Sisältö ja hyväksyntä. Prioriteetti: P0. Tila: `todo`. Riippuu: HUB-042 (valmis).

## Kurssit

| Kurssi | Tila | Tehtäviä | Valmiit | Valmius | Seuraava tehtävä |
| :--- | :--- | ---: | ---: | ---: | :--- |
| [Fast English (B1–C1) – Demokurssi](kurssit/fast-english-b1-c2/index.md) | `hyväksytty` | 15 | 5 | 33 % | [FEC-007](kurssit/fast-english-b1-c2/todo.md) – Kirjoita loput oppitunnit |

## Estot

| Kohde | Tehtävä | Syy |
| :--- | :--- | :--- |
| Pää-TODO | HUB-044 | merkitty estetyksi |
| Fast English (B1–C1) – Demokurssi | FEC-008 | merkitty estetyksi |

## Tarkistusjono

| Kohde | Tehtävä | Päivitetty |
| :--- | :--- | :--- |
| Pää-TODO | HUB-038 – Tee ihmisen laadunvarmistus | 8.12.2026 |
| Fast English (B1–C1) – Demokurssi | FEC-004 – Tarkista poiminnat ihmisenä | – |

## Tietolähteet

- `todo.md` – pää-TODO
- `docs/kurssit/fast-english-b1-c2/todo.md` – Fast English (B1–C1) – Demokurssi

## Päivittäminen

Aja `py -3 tyokalut/koosta_todo.py` tai `/tila`. Älä muokkaa tätä sivua käsin.
