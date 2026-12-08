---
title: Fast English – luonnokset
status: luonnos
---

# Luonnokset

!!! warning "Luonnos"
    Tämä on Markdown-esikatselu ennen JSON-konversiota. Sisältöä ei ole tarkistettu eikä hyväksytty.

Luonnokset kirjoitetaan tähän kansioon yksi tiedosto per oppitunti. Tiedostonimi on sama kuin oppituntitunnus, esimerkiksi `02-01-kieliopin-perusta.md`. Kurssi on toistaiseksi suomenkielinen: opetuskieli on suomi ja englanti on oppiaine sekä esimerkkikieli. Englanninkieliset käännökset lisätään myöhemmin erillisenä vaiheena.

[Aloita ensimmäisestä oppitunnista](01-01-opiskelumenetelma.md){ .md-button .md-button--primary }

!!! tip "B1:n kielioppikirja"
    Kertaa rakenteet ennen B1-oppitunteja tai niiden jälkeen. [Avaa A1–B1-kielioppikirja](../kielioppi/index.md): pikakertaus, seitsemän lukupakettia, kertausharjoitukset ja vastausavain.

## Oppitunnit

Klikkaa oppitunnin nimeä, niin pääset lukemaan koko oppitunnin. Jokainen sivu sisältää tavoitteen, selitykset, esimerkit, harjoituksen ja työelämän sovelluksen.

### Moduuli 1 – Kurssin periaatteet

| Oppitunti | Tiedosto | Tila |
| :--- | :--- | :--- |
| [1.1 Miten kurssi etenee ja miten opit tehokkaasti](01-01-opiskelumenetelma.md) | `01-01-opiskelumenetelma.md` | luonnos |

### Moduuli 2 – B1-tason kertaus ja vahvistaminen

| Oppitunti | Tiedosto | Tila |
| :--- | :--- | :--- |
| [2.1 B1:n kielioppi – aikamuodot, lauserakenne ja artikkelit](02-01-kieliopin-perusta.md) | `02-01-kieliopin-perusta.md` | luonnos |
| [2.2 Modaalisuus, arjen asiointi ja keskustelun ylläpito](02-02-modaalisuus-arki-ja-keskustelu.md) | `02-02-modaalisuus-arki-ja-keskustelu.md` | luonnos |
| [2.3 Kuuntelu, lukeminen ja ymmärrettävä kirjoittaminen](02-03-kuuntelu-lukeminen-kirjoittaminen.md) | `02-03-kuuntelu-lukeminen-kirjoittaminen.md` | luonnos |
| [2.4 Työelämäviestintä, ohjelmistosanasto ja B1-näyttö](02-04-tyoelama-ohjelmisto-ja-naytto.md) | `02-04-tyoelama-ohjelmisto-ja-naytto.md` | luonnos |

### Moduuli 3 – B2-tason rakentaminen

| Oppitunti | Tiedosto | Tila |
| :--- | :--- | :--- |
| [3.1 Edistynyt kielioppi ja sanasto – tarkkuutta B2-tasolle](03-01-edistynyt-kielioppi-ja-sanasto.md) | `03-01-edistynyt-kielioppi-ja-sanasto.md` | luonnos |
| [3.2 Yhteiskunta, vaativa kuuntelu ja lähteiden arviointi](03-02-yhteiskunta-kuuntelu-ja-lahteet.md) | `03-02-yhteiskunta-kuuntelu-ja-lahteet.md` | luonnos |
| [3.3 Ammatillinen kirjoittaminen, argumentointi ja kokoukset](03-03-kirjoittaminen-argumentointi-ja-kokoukset.md) | `03-03-kirjoittaminen-argumentointi-ja-kokoukset.md` | luonnos |
| [3.4 Palaute, projektin tila ja ketterät prosessit](03-04-palaute-projektit-ja-prosessit.md) | `03-04-palaute-projektit-ja-prosessit.md` | luonnos |
| [3.5 Tekninen keskustelu, tuote, asiakas ja B2-näyttö](03-05-tekninen-tuote-asiakas-ja-naytto.md) | `03-05-tekninen-tuote-asiakas-ja-naytto.md` | luonnos |

### Moduuli 4 – C1-tason saavuttaminen

| Oppitunti | Tiedosto | Tila |
| :--- | :--- | :--- |
| [4.1 Täsmällinen kieli ja edistynyt kielioppi](04-01-tasmallinen-kieli-ja-kielioppi.md) | `04-01-tasmallinen-kieli-ja-kielioppi.md` | luonnos |
| [4.2 Vaativa kuuntelu, lähdesynteesi ja vakuuttava argumentointi](04-02-vaativa-kuuntelu-lahteet-ja-argumentointi.md) | `04-02-vaativa-kuuntelu-lahteet-ja-argumentointi.md` | luonnos |
| [4.3 C1-kirjoittaminen, muutosviestintä ja neuvottelu](04-03-kirjoittaminen-johtaminen-ja-neuvottelu.md) | `04-03-kirjoittaminen-johtaminen-ja-neuvottelu.md` | luonnos |
| [4.4 Tekninen strategia, arkkitehtuuri ja tuotejohtaminen](04-04-tekninen-strategia-ja-tuotejohtaminen.md) | `04-04-tekninen-strategia-ja-tuotejohtaminen.md` | luonnos |
| [4.5 Johtotason viestintä, dokumentaatio ja C1-näyttö](04-05-johtotason-viestinta-dokumentaatio-ja-naytto.md) | `04-05-johtotason-viestinta-dokumentaatio-ja-naytto.md` | luonnos |

### Moduuli 5 – Ääntäminen ja puheharjoitukset

| Oppitunti | Tiedosto | Tila |
| :--- | :--- | :--- |
| [5.1 Ääntäminen, puherytmi ja 15 puheharjoitusta](05-01-aantaminen-ja-puheharjoitukset.md) | `05-01-aantaminen-ja-puheharjoitukset.md` | luonnos |

## Luonnoksen rakenne

Jokainen luonnos alkaa front matterilla:

```yaml
---
id: 02-01-kieliopin-perusta
title: B1:n kielioppi – aikamuodot, lauserakenne ja artikkelit
module: 02-b1-vahvistaminen
language: fi
status: luonnos
sources: [SRC-0001#moduuli-2]
estimated_minutes: 50
---
```

Front matter on authoring-metadataa. `build_course_json.py` poimii siitä tarvittavat kentät.

## Tuetut lohkot

| Markdown | JSON-lohko |
| :--- | :--- |
| H2, H3 | `heading` |
| Leipäteksti | `paragraph` |
| Taulukko | `table` |
| `!!! note`, `!!! warning`, `!!! tip` | `callout` |
| Lista, koodi, kuva, video | Hylätään MVP:ssä |

## Kirjoitusohje

1. Kirjoita yksi oppitunti kerrallaan.
2. Käytä lyhyitä kappaleita ja konkreettisia esimerkkejä.
3. Merkitse jokainen väite lähteeseen tai AI-tiedoksi.
4. Älä käytä listoja tai kuvia, koska ne hylätään konversiossa.
5. Tarkista, että tiedostonimi vastaa oppituntitunnusta.
