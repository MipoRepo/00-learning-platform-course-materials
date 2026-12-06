# Kurssituotannon tila

Tämä sivu kokoaa pää-TODO:n ja kurssien TODOt. Sivu generoidaan `todo.md`- ja `docs/kurssit/<id>/todo.md`-tiedostoista työkalulla `koosta_todo.py`.

!!! warning "Generoitu sivu"
    Älä muokkaa tätä sivua käsin. Päivitä TODO-tiedostot ja aja `koosta_todo.py` uudelleen.

## Yhteenveto

| Kohde | Arvo |
| :--- | ---: |
| Tehtäviä yhteensä | 79 |
| Valmiit | 38 |
| Työn alla | 1 |
| Tarkistuksessa | 0 |
| Estetty | 0 |
| Aloittamatta | 40 |
| Valmiusaste | 48 % |
| MVP-valmius | 53 % (38/72) |

Pää-TODO: `todo.md` (versio 1.7, päiväys 6.12.2026). Projektin tila: Toteutus käynnissä – runko, sivusto ja lähdeputki valmiina.

## Pää-TODO:n vaiheet

| Vaihe | Tehtäviä | Valmiit | Työn alla | Aloittamatta | Valmius |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Vaihe 0 – Päätökset ja repo | 8 | 8 | 0 | 0 | 100 % |
| Vaihe 1 – Runko ja sivusto | 17 | 17 | 0 | 0 | 100 % |
| Vaihe 2 – Lähdeputki | 9 | 7 | 0 | 2 | 78 % |
| Vaihe 3 – Sisältö ja hyväksyntä | 9 | 2 | 0 | 7 | 22 % |
| Vaihe 4 – JSON ja vienti | 7 | 0 | 0 | 7 | 0 % |
| Vaihe 5 – CI ja julkaisu | 8 | 4 | 1 | 3 | 50 % |
| Vaihe 6 – v1.1 backlog | 7 | 0 | 0 | 7 | 0 % |

## Seuraava tehtävä

!!! tip "Aloita tästä"
    **HUB-060** – Toteuta CI `validate.yml`. Vaihe: Vaihe 5 – CI ja julkaisu. Prioriteetti: P0. Tila: `doing`. Riippuu: HUB-026 (valmis), HUB-048 (aloittamatta).

## Kurssit

| Kurssi | Tila | Tehtäviä | Valmiit | Valmius | Seuraava tehtävä |
| :--- | :--- | ---: | ---: | ---: | :--- |
| [Fast English (B1 → C2) – Tehokurssi](kurssit/fast-english-b1-c2/index.md) | `luonnos` | 14 | 0 | 0 % | [FEC-001](kurssit/fast-english-b1-c2/todo.md) – Vahvista tavoitteet ja kohderyhmä |

## Estot

| Kohde | Tehtävä | Syy |
| :--- | :--- | :--- |
| Pää-TODO | HUB-050 | ulkoinen riippuvuus: app-repo |

## Tarkistusjono

Ei tarkistusta odottavia tehtäviä.

## Tietolähteet

- `todo.md` – pää-TODO
- `docs/kurssit/fast-english-b1-c2/todo.md` – Fast English (B1 → C2) – Tehokurssi

## Päivittäminen

Aja `py -3 tyokalut/koosta_todo.py` tai `/tila`. Älä muokkaa tätä sivua käsin.
