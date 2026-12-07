# Oppitunnin mallipohja

Jokainen oppitunti on yksi Markdown-tiedosto kurssin `luonnos/`-kansiossa. Tiedostonimi on sama kuin app-repon oppituntitunnus. Suomenkielinen perusversio on `luonnos/<tunnus>.md` ja englanninkielinen käännös `luonnos/en/<tunnus>.md`.

## Front matter

```yaml
---
id: 01-01-sanajarjestys
title: Sanajärjestys
module: 01-perusrakenteet
language: fi
status: luonnos
sources: [SRC-0001#p18]
---
```

| Kenttä | Pakollinen | Merkitys |
| :--- | :--- | :--- |
| `id` | kyllä | Oppituntitunnus, esimerkiksi `01-01-sanajarjestys` |
| `title` | kyllä | Oppitunnin otsikko |
| `module` | kyllä | Moduulitunnus |
| `language` | kyllä | `fi` tai `en` |
| `status` | kyllä | `luonnos`, `tarkistettu` tai `hyväksytty` |
| `sources` | kyllä | Lähdeviitteet muodossa `SRC-0001#p18` |
| `estimated_minutes` | ei | Oppitunnin kesto minuutteina; oletus 30 |

Vain `status: hyväksytty` -sivu voidaan muuntaa app-JSONiksi. `build_course_json.py` lukee front matterista `title`-kentän, lohkot rungosta ja valinnaisen `estimated_minutes`-keston.

## Sallitut lohkot

| Markdown | JSON-lohko |
| :--- | :--- |
| H2, H3 | `heading` |
| Leipäteksti | `paragraph` |
| Taulukko | `table` |
| `!!! note`, `!!! warning`, `!!! tip` | `callout` |

Lista, koodi, kuva ja video hylätään MVP:ssä.

## Runko

```markdown
---
id: 01-01-sanajarjestys
title: Sanajärjestys
module: 01-perusrakenteet
language: fi
status: luonnos
sources: [SRC-0001#p18]
---

## Tavoite

Oppija tunnistaa englannin perussanajärjestyksen.

## Selitys

Englannissa peruslauseen sanajärjestys on yleensä subjekti + verbi + objekti.

## Esimerkit

| Lause | Rakenne |
| :--- | :--- |
| She reads books. | S + V + O |

## Harjoitus

Kirjoita kolme lausetta, joissa on subjekti, verbi ja objekti.

## Yhteenveto

Sanajärjestys on englannin perusta.
```

## Tarkistuslista

- [ ] Tiedostonimi vastaa app-repon tunnusta.
- [ ] Front matter on täydellinen.
- [ ] Jokainen väite viittaa lähteeseen tai on merkitty AI-tiedoksi.
- [ ] Vain tuetut lohkot ovat käytössä.
- [ ] Kieliversiolla on sama rakenne.
- [ ] Sivu on merkitty `tarkistettu`-tilaan vasta ihmisen tarkistuksen jälkeen.
