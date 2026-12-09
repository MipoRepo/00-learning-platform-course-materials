# Kurssituotannon tila

Tämä sivu kokoaa pää-TODO:n ja kurssien TODOt. Sivu generoidaan `todo.md`- ja `docs/kurssit/<id>/todo.md`-tiedostoista työkalulla `koosta_todo.py`.

!!! warning "Generoitu sivu"
    Älä muokkaa tätä sivua käsin. Päivitä TODO-tiedostot ja aja `koosta_todo.py` uudelleen.

## Yhteenveto

| Kohde | Arvo |
| :--- | ---: |
| Tehtäviä yhteensä | 86 |
| Valmiit | 67 |
| Työn alla | 0 |
| Tarkistuksessa | 0 |
| Estetty | 2 |
| Aloittamatta | 17 |
| Valmiusaste | 78 % |
| MVP-valmius | 92 % (67/73) |

Pää-TODO: `todo.md` (versio 1.22, päiväys 9.12.2026). Projektin tila: Toteutus käynnissä – pilottikurssi hyväksytty, viety app-repoon ja mergattu; deploy GitHubista Azureen seuraavana.

## Pää-TODO:n vaiheet

| Vaihe | Tehtäviä | Valmiit | Työn alla | Aloittamatta | Valmius |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Vaihe 0 – Päätökset ja repo | 8 | 8 | 0 | 0 | 100 % |
| Vaihe 1 – Runko ja sivusto | 17 | 17 | 0 | 0 | 100 % |
| Vaihe 2 – Lähdeputki | 9 | 9 | 0 | 0 | 100 % |
| Vaihe 3 – Sisältö ja hyväksyntä | 9 | 8 | 0 | 0 | 89 % |
| Vaihe 4 – JSON ja vienti | 7 | 6 | 0 | 1 | 86 % |
| Vaihe 5 – CI ja julkaisu | 8 | 7 | 0 | 1 | 88 % |
| Vaihe 6 – v1.1 backlog | 13 | 0 | 0 | 13 | 0 % |

## Seuraava tehtävä

!!! tip "Aloita tästä"
    **HUB-056** – Varmista app CI ja deploy GitHubista Azureen. Vaihe: Vaihe 4 – JSON ja vienti. Prioriteetti: P0. Tila: `todo`. Riippuu: HUB-055 (valmis).

## Kurssit

| Kurssi | Tila | Tehtäviä | Valmiit | Valmius | Seuraava tehtävä |
| :--- | :--- | ---: | ---: | ---: | :--- |
| [Fast English (B1–C1) – Demokurssi](kurssit/fast-english-b1-c2/index.md) | `hyväksytty` | 15 | 12 | 80 % | [FEC-014](kurssit/fast-english-b1-c2/todo.md) – Varmista julkaisu appissa |

## Estot

| Kohde | Tehtävä | Syy |
| :--- | :--- | :--- |
| Pää-TODO | HUB-044 | merkitty estetyksi |
| Fast English (B1–C1) – Demokurssi | FEC-008 | merkitty estetyksi |

## Tarkistusjono

Ei tarkistusta odottavia tehtäviä.

## Tietolähteet

- `todo.md` – pää-TODO
- `docs/kurssit/fast-english-b1-c2/todo.md` – Fast English (B1–C1) – Demokurssi

## Päivittäminen

Aja `py -3 tyokalut/koosta_todo.py` tai `/tila`. Älä muokkaa tätä sivua käsin.
