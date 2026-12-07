#!/usr/bin/env python3
"""Luo kurssin rungon kurssituotannon hubiin.

Työkalu luo sekä julkisen että tuotannollisen kansiorungon ja seed-tiedostot.
Se on idempotentti: olemassa olevia tiedostoja ei ylikirjoiteta ilman
--force-lippua.

Käyttö:
    py -3 tyokalut/scaffold_course.py --id uusi-kurssi --title "Uusi kurssi"
    py -3 tyokalut/scaffold_course.py --id uusi-kurssi --title "Uusi kurssi" --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from string import Template

COURSE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,59}$")
LANG_RE = re.compile(r"^[a-z]{2}$")
PREFIX_RE = re.compile(r"^[A-Z][A-Z0-9]{1,9}$")


INDEX_TEMPLATE = Template(
    """---
title: $title
status: luonnos
---

# $title

!!! warning "Luonnos"
    Kurssi on keskeneräinen. Tavoitteet, moduulit ja oppitunnit ovat vasta suunnitteluluonnos, eikä sisältöä ole hyväksytty.

## Perustiedot

| Kenttä | Arvo |
| :--- | :--- |
| Kurssitunnus | `$id` |
| Kielet | $languages_text |
| Tila | `luonnos` |
| Omistaja | $owner |
| Päivitetty | $date |

## Kurssin sivut

| Sivu | Sisältö |
| :--- | :--- |
| [Suunnitelma](suunnitelma.md) | Tavoitteet, moduulit, oppitunnit ja arviointi |
| [Kurssin TODO](todo.md) | Kurssin tehtävät, riippuvuudet ja tilat |
| [Luonnokset](luonnos/index.md) | Markdown-esikatselu ennen JSON-konversiota |
| [Lähteet](lahteet.md) | Julkinen lähdeluettelo |
| [Hyväksyntä](hyvaksynta.md) | Hyväksynnän tila ja historia |
| [Päätökset](paatokset.md) | Kurssin päätösloki ja avoimet kysymykset |

## Tuotannon tila

| Vaihe | Tila | Huomio |
| :--- | :--- | :--- |
| Suunnittelu | kesken | Täydennä tavoitteet ja moduulit |
| Lähteet | ei aloitettu | Lähderekisteri on tyhjä |
| Luonnokset | ei aloitettu | Ensimmäinen oppitunti puuttuu |
| Tarkistus | ei aloitettu | – |
| Hyväksyntä | ei aloitettu | – |
| JSON ja vienti | ei aloitettu | – |

## Seuraava askel

1. Täytä tavoitteet ja moduulit `suunnitelma.md`-sivulle.
2. Kokoa lähteet ja täytä lähderekisteri.
3. Kirjoita ensimmäinen oppitunti.

Koko projektin eteneminen on [pää-TODOssa](../../todo.md).
"""
)


TODO_TEMPLATE = Template(
    """---
title: $title – TODO
---

# $title – kurssin TODO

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
| $prefix-001 | Suunnittelu | Vahvista tavoitteet ja kohderyhmä | – | todo | Tavoitteet, esitiedot ja arviointi kirjattu `suunnitelma.md`-sivulle. |
| $prefix-002 | Lähteet | Kokoa lähteet | $prefix-001 | todo | Lähteet ovat `lahteet/alkuperaiset/`-kansiossa ja lisenssit kirjattu. |
| $prefix-003 | Lähteet | Aja lähteiden poiminta | $prefix-002 | todo | Jokaisella lähteellä on `source_id`, SHA-256 ja poimintaraportti. |
| $prefix-004 | Lähteet | Tarkista poiminnat ihmisenä | $prefix-003 | todo | Epävarmat kohdat on merkitty ja tarkistettu. |
| $prefix-005 | Suunnittelu | Laadi moduuli- ja oppituntirakenne | $prefix-004 | todo | Moduulit, oppitunnit ja tavoitteet ovat taulukkona `suunnitelma.md`-sivulla. |
| $prefix-006 | Luonnos | Kirjoita ensimmäinen oppitunti | $prefix-005 | todo | Markdown, front matter, lähdeviitteet ja tuetut lohkot valmiina. |
| $prefix-007 | Luonnos | Kirjoita loput oppitunnit | $prefix-006 | todo | Kaikki suunnitelman oppitunnit ovat `luonnos/`-kansiossa. |
| $prefix-008 | Käännös | Käännä sisältö toiselle kielelle | $prefix-007 | todo | Kieliversioilla on sama rakenne ja lohkojärjestys. |
| $prefix-009 | Tarkistus | Tarkista pedagogiikka, kieli ja lisenssit | $prefix-008 | todo | Sivut ovat `tarkistettu`-tilassa ja huomiot kirjattu. |
| $prefix-010 | Hyväksyntä | Hyväksy kurssi | $prefix-009 | todo | Ihminen on merkinnyt kurssin `hyväksytty`-tilaan ja kirjannut commitin. |
| $prefix-011 | JSON | Rakenna app-JSON | $prefix-010 | todo | `build_course_json.py` tuottaa deterministisen JSONin hyväksytyistä sivuista. |
| $prefix-012 | JSON | Validoi JSON | $prefix-011 | todo | `validate_course.py` on vihreä: tunnisteet, rakenne, lohkot ja lähteet. |
| $prefix-013 | Vienti | Vie kurssi app-repoon | $prefix-012 | todo | `export_course.py` tuottaa branchin ja PR:n sekä `vienti/export.json`-raportin. |
| $prefix-014 | Julkaisu | Varmista julkaisu appissa | $prefix-013 | todo | App-repon CI on vihreä, deploy onnistuu ja kurssi näkyy appissa. |

## Seuraava tehtävä

!!! tip "Aloita tästä"
    **$prefix-001** – Vahvista tavoitteet ja kohderyhmä. Täytä sen jälkeen `suunnitelma.md`-sivun tavoitteet ja arviointi.
"""
)


SUUNNITELMA_TEMPLATE = Template(
    """---
title: $title – suunnitelma
status: luonnos
---

# Kurssin suunnitelma

!!! warning "Luonnos"
    Täydennä tavoitteet, kohderyhmä ja moduulit ennen ensimmäistä oppituntia.

## Tavoite

Kirjaa tähän, mitä oppija osaa kurssin jälkeen.

## Kohderyhmä ja esitiedot

| Kohde | Kuvaus |
| :--- | :--- |
| Kohderyhmä | Täydennettävä |
| Esitiedot | Täydennettävä |
| Tavoitetaso | Täydennettävä |
| Opiskelutapa | Täydennettävä |

## Moduulit ja oppitunnit

| Moduuli | Oppitunnit | Tavoite |
| :--- | ---: | :--- |
| `01-ensimmainen-moduuli` | 0 | Täydennettävä |

Moduuli- ja oppituntitunnukset ovat nollapadattuja ja samoja kuin app-repossa, esimerkiksi `01-01-ensimmainen-oppitunti`.

## Oppitunnin rakenne

1. **Tavoite** – mitä oppija osaa oppitunnin jälkeen.
2. **Selitys** – sääntö tai ilmiö lyhyesti.
3. **Esimerkit** – 3–5 esimerkkiä.
4. **Harjoitus** – soveltava tehtävä.
5. **Yhteenveto** – keskeiset asiat.

MVP:ssä sallitut sisältölohkot ovat `heading`, `paragraph`, `table` ja `callout`. Lista, koodi, kuva ja video hylätään toistaiseksi.

## Arviointi

| Kohde | Menetelmä |
| :--- | :--- |
| Edistyminen | Täydennettävä |
| Osaaminen | Täydennettävä |
| Kurssin valmistuminen | Täydennettävä |

## Lähteet

Lähteet kirjataan `tuotanto/kurssit/$id/lahteet/lahderekisteri.json`-rekisteriin. Julkinen lähdeluettelo on [lähteet](lahteet.md)-sivulla.

!!! note "Lähdekuri"
    Älä keksi lähteitä. Jos lähteestä ei ole varmuutta, merkitse väite tarkistettavaksi tai jätä se pois.
"""
)


LAHTEET_TEMPLATE = Template(
    """---
title: $title – lähteet
---

# Julkinen lähdeluettelo

Tämä sivu näyttää kurssin lähteet julkisesti. Sivu generoidaan rekisteristä `tuotanto/kurssit/$id/lahteet/lahderekisteri.json` työkalulla `koosta_sivut.py` (HUB-035).

!!! info "Mitä julkisesti näytetään"
    Vain kentät, joiden `public_citation` sallii näyttämisen. Alkuperäiset tiedostot, purettu teksti ja snapshotit eivät ole julkisia eivätkä gitissä.

## Rekisterin tila

| Kohde | Arvo |
| :--- | :--- |
| Rekisteri | `lahderekisteri.json` |
| Lähteitä | 0 |
| Tarkistettu | 0 |
| Julkisesti viitattavia | 0 |
| Päivitetty | $date |

## Lähteet

| ID | Tyyppi | Otsikko | Tekijä / julkaisija | Lisenssi | Julkinen viittaus |
| :--- | :--- | :--- | :--- | :--- | :--- |
| – | – | Ei lähteitä vielä | – | – | – |

## Lähdekentät

| Kenttä | Merkitys |
| :--- | :--- |
| `source_id` | Pysyvä tunnus, esimerkiksi `SRC-0001` |
| `type` | `file`, `web`, `connector` tai `AI` |
| `format` | `pdf`, `txt`, `md`, `docx` tai `html` |
| `title` | Lähteen nimi |
| `author`, `publisher` | Tekijä ja julkaisija |
| `license` | Lisenssi tai käyttöoikeus |
| `original_location` | Alkuperäinen polku tai URL |
| `retrieved_at`, `published_at` | Nouto- ja julkaisupäivä (ISO 8601) |
| `original_sha256` | Alkuperäisen tiedoston tiiviste |
| `extraction_status` | `onnistui`, `osittainen`, `epaonnistui` tai `vaatii_tarkistuksen` |
| `review_status` | `tarkistamatta`, `ihminen_tarkistanut` tai `hylatty` |
| `public_citation` | Saako lähteen näyttää julkisesti |

## Lisenssit

- Lukeminen ei anna oikeutta julkaista sisältöä.
- Epäselvä lisenssi estää julkaisun.
- Pitkät lainaukset pidetään yksityisessä `kasitellyt/`-kansiossa.
- Julkinen sisältö kirjoitetaan omin sanoin.
"""
)


HYVAKSYNTA_TEMPLATE = Template(
    """---
title: $title – hyväksyntä
---

# Hyväksynnän tila

Tämä sivu kirjaa kurssin hyväksynnän. Hyväksyntä on aina **ihmisen** tekemä. Tekoäly voi valmistella ja tarkistaa, mutta ei hyväksyä.

## Nykyinen tila

| Kenttä | Arvo |
| :--- | :--- |
| Kurssin tila | `luonnos` |
| Hyväksyjä | – |
| Hyväksytty | – |
| Hyväksytty commit | – |
| Seuraava portti | `tarkistettu` |

## Tilat

```text
luonnos → tarkistettu → hyväksytty → viety → julkaistu
```

| Tila | Merkitys | Omistaja |
| :--- | :--- | :--- |
| `luonnos` | Keskeneräinen sisältö | Tekijä |
| `tarkistettu` | Pedagogiikka, lähteet, lisenssi ja kieli tarkistettu | Tarkistaja |
| `hyväksytty` | Valmis konversioon ja vientiin | Hyväksyjä (ihminen) |
| `viety` | Vienti tehty app-repoon | `export_course.py` |
| `julkaistu` | App deployattu ja savutesti tehty | App-repon deploy |

## Historia

| Päiväys | Tila | Tekijä | Huomio | Commit |
| :--- | :--- | :--- | :--- | :--- |
| $date | `luonnos` | $owner | Kurssin runko luotu | – |

## Säännöt

- Vain `hyväksytty`-tila sallii JSON-konversion ja viennin.
- Hyväksynnästä kirjataan nimi, päiväys ja commit.
- Hylkäys palauttaa tilan `luonnos`-tilaan ja syy kirjataan.
- Erillistä `hylatty`-tilaa ei ole.
- Kurssin tila on hitain yksittäinen tila.
- `hyvaksynta.md` ja `tuotanto.json` ovat `CODEOWNERS`-suojattuja.
"""
)


PAATOKSET_TEMPLATE = Template(
    """---
title: $title – päätökset
---

# Päätösloki ja avoimet kysymykset

Tämä sivu kirjaa kurssikohtaiset päätökset. Projektin laajat linjaukset ovat suunnitelmassa.

## Päätökset

| ID | Päätös | Perustelu | Päiväys |
| :--- | :--- | :--- | :--- |
| $prefix-D01 | Kurssin tunnus on `$id` | Tunnus on pieni, väliviivallinen ja yksilöllinen | $date |
| $prefix-D02 | Kielet ovat $languages_text | Kurssi tuotetaan näillä kielillä | $date |
| $prefix-D03 | Kurssi alkaa `luonnos`-tilasta | Hyväksyntä on ihmisen tehtävä | $date |

## Avoimet kysymykset

| ID | Kysymys | Vaikutus | Vastuu | Tila |
| :--- | :--- | :--- | :--- | :--- |
| $prefix-Q01 | Mitkä lähteet valitaan ja millä lisenssillä? | Julkaisuoikeus ja lähdeviitteet | $owner | avoin |
| $prefix-Q02 | Mikä on kurssin tarkka laajuus? | Moduulien ja oppituntien määrä | $owner | avoin |
| $prefix-Q03 | Milloin harjoitus- ja kysymyslohkot lisätään? | Oppituntien rakenne | $owner | avoin |

## Päätösten kirjaaminen

1. Kirjaa päätös taulukkoon ID:llä.
2. Perustele päätös yhdellä lauseella.
3. Päivitä `suunnitelma.md` ja tarvittaessa `todo.md`.
4. Jos päätös muuttaa laajuutta, siirrä uusi idea v1.1-backlogiin.
"""
)


URLS_TEMPLATE = Template(
    """# Verkkolähteet: yksi URL per rivi.
# Tyhjä rivi ja #-alkuiset rivit ohitetaan.
# Aja tämän jälkeen:
#   py -3 tyokalut/extract_sources.py --course $id
"""
)


LUONNOS_TEMPLATE = Template(
    """---
title: $title – luonnokset
status: luonnos
---

# Luonnokset

!!! warning "Luonnos"
    Tämä on Markdown-esikatselu ennen JSON-konversiota. Sisältöä ei ole tarkistettu eikä hyväksytty.

Luonnokset kirjoitetaan tähän kansioon yksi tiedosto per oppitunti. Tiedostonimi on sama kuin app-repon oppituntitunnus, esimerkiksi `01-01-ensimmainen-oppitunti.md`. Suomenkielinen perusversio on kansiossa `luonnos/` ja englanninkielinen käännös alikansiossa `luonnos/en/` samalla tiedostonimellä.

## Oppitunnit

Täydennä oppitunnit `suunnitelma.md`-sivun moduulitaulukon mukaisesti.

| Oppitunti | Tiedosto | Tila |
| :--- | :--- | :--- |
| Täydennettävä | `01-01-ensimmainen-oppitunti.md` | ei aloitettu |

## Luonnoksen rakenne

```yaml
---
id: 01-01-ensimmainen-oppitunti
title: Ensimmäinen oppitunti
module: 01-ensimmainen-moduuli
language: $default_language
status: luonnos
sources: [SRC-0001#p1]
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
5. Tarkista, että tiedostonimi vastaa app-repon tunnusta.
"""
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Luo kurssin rungon docs/ ja tuotanto/ -kansioihin.",
    )
    parser.add_argument("--id", required=True, dest="course_id", help="Kurssin tunnus, esim. fast-english-b1-c2")
    parser.add_argument("--title", required=True, help="Kurssin nimi")
    parser.add_argument("--languages", default="fi,en", help="Kielet pilkulla erotettuna (oletus: fi,en)")
    parser.add_argument("--owner", default="Mikko Pohjola", help="Kurssin omistaja")
    parser.add_argument("--task-prefix", default=None, help="Tehtävätunnuksen etuliite, esim. FEC")
    parser.add_argument("--root", default=None, help="Repon juurikansio (oletus: skriptin yläkansio)")
    parser.add_argument("--force", action="store_true", help="Ylikirjoita olemassa olevat tiedostot")
    parser.add_argument("--dry-run", action="store_true", help="Näytä toimenpiteet ilman kirjoituksia")
    return parser.parse_args(argv)


def validate_course_id(course_id: str) -> None:
    """Tarkista kurssitunnuksen muoto."""
    if not COURSE_ID_RE.fullmatch(course_id):
        raise ValueError(
            "Kurssitunnuksen pitää olla 2–60 merkkiä: pieniä kirjaimia, numeroita ja väliviivoja."
        )
    if "--" in course_id or course_id.endswith("-"):
        raise ValueError("Kurssitunnus ei saa sisältää kahta peräkkäistä väliviivaa eikä päättyä väliviivaan.")


def parse_languages(value: str) -> list[str]:
    """Jäsennä ja validoi kielikoodit."""
    languages = [part.strip() for part in value.split(",") if part.strip()]
    if not languages:
        raise ValueError("Vähintään yksi kieli tarvitaan.")
    for language in languages:
        if not LANG_RE.fullmatch(language):
            raise ValueError(f"Virheellinen kielikoodi: {language!r}. Käytä kahta pientä kirjainta, esim. fi.")
    if len(set(languages)) != len(languages):
        raise ValueError("Kielikoodit eivät saa toistua.")
    return languages


def derive_task_prefix(course_id: str) -> str:
    """Johda tehtävätunnuksen etuliite kurssitunnuksesta.

    Esimerkki: fast-english-b1-c2 -> FEC (Fast English Course).
    """
    letters = []
    for part in course_id.split("-"):
        if not part or part.isdigit() or re.fullmatch(r"[a-z]\d", part):
            continue
        letters.append(part[0].upper())
    prefix = "".join(letters) + "C"
    return prefix[:6] if prefix else "KUR"


def validate_prefix(prefix: str) -> str:
    """Tarkista ja normalisoi tehtäväetuliite."""
    normalized = prefix.strip().upper()
    if not PREFIX_RE.fullmatch(normalized):
        raise ValueError("Tehtäväetuliitteen pitää olla 2–10 merkkiä: isoja kirjaimia ja numeroita.")
    return normalized


def build_tuotanto_json(
    course_id: str,
    title: str,
    languages: list[str],
    owner: str,
    today: str,
) -> str:
    """Muodosta tuotannon metadata JSONina."""
    default_language = languages[0]
    data = {
        "course_id": course_id,
        "title": title,
        "status": "luonnos",
        "language": default_language,
        "languages": languages,
        "default_language": default_language,
        "level": "",
        "version": "0.1.0",
        "schema_version": "0.1.0",
        "owner": owner,
        "created": today,
        "updated": today,
        "approved_by": None,
        "approved_commit": None,
        "source_registry": "lahteet/lahderekisteri.json",
        "titles": {default_language: title},
        "descriptions": {},
        "modules": [],
        "paths": {
            "public": f"docs/kurssit/{course_id}",
            "drafts": f"docs/kurssit/{course_id}/luonnos",
            "sources": "lahteet",
            "runs": "ajot",
            "content": "sisalto",
            "validation": "validointi",
            "exports": "vienti",
        },
        "app": {
            "repo": "MipoRepo/learning-platform-app",
            "content_path": f"content-modules/{course_id}",
        },
        "notes": "Luotu scaffold_course.py-työkalulla. Vain hyväksytty sisältö viedään app-repoon.",
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def build_registry_json(course_id: str, today: str) -> str:
    """Muodosta tyhjä lähderekisteri."""
    data = {
        "registry_version": "1.0",
        "course_id": course_id,
        "updated": today,
        "sources": [],
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


class WriteResult:
    """Kerää kirjoitustoimenpiteet raporttia varten."""

    def __init__(self) -> None:
        self.created: list[str] = []
        self.kept: list[str] = []
        self.overwritten: list[str] = []


def write_file(
    path: Path,
    content: str,
    root: Path,
    force: bool,
    dry_run: bool,
    result: WriteResult,
) -> None:
    """Kirjoita tiedosto idempotentisti."""
    relative = path.relative_to(root).as_posix()

    if path.exists():
        try:
            current = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            current = None

        if current == content:
            result.kept.append(relative)
            return

        if not force:
            result.kept.append(f"{relative} (säilytetty, eri sisältö)")
            return

        if not dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
        result.overwritten.append(relative)
        return

    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
    result.created.append(relative)


def scaffold(args: argparse.Namespace) -> tuple[WriteResult, Path, Path]:
    """Luo kurssin rungon ja palauta raportti sekä polut."""
    course_id = args.course_id
    validate_course_id(course_id)

    title = args.title.strip()
    if not title:
        raise ValueError("Kurssin nimi ei saa olla tyhjä.")

    owner = args.owner.strip() or "Mikko Pohjola"
    languages = parse_languages(args.languages)
    prefix = validate_prefix(args.task_prefix) if args.task_prefix else derive_task_prefix(course_id)
    today = date.today().isoformat()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    if not root.is_dir():
        raise ValueError(f"Repon juurikansiota ei löytynyt: {root}")

    docs_dir = root / "docs" / "kurssit" / course_id
    prod_dir = root / "tuotanto" / "kurssit" / course_id

    result = WriteResult()

    values = {
        "id": course_id,
        "title": title,
        "date": today,
        "owner": owner,
        "prefix": prefix,
        "languages_text": ", ".join(languages),
        "default_language": languages[0],
    }

    files: list[tuple[Path, str]] = [
        (docs_dir / "index.md", INDEX_TEMPLATE.substitute(values)),
        (docs_dir / "todo.md", TODO_TEMPLATE.substitute(values)),
        (docs_dir / "suunnitelma.md", SUUNNITELMA_TEMPLATE.substitute(values)),
        (docs_dir / "lahteet.md", LAHTEET_TEMPLATE.substitute(values)),
        (docs_dir / "hyvaksynta.md", HYVAKSYNTA_TEMPLATE.substitute(values)),
        (docs_dir / "paatokset.md", PAATOKSET_TEMPLATE.substitute(values)),
        (docs_dir / "luonnos" / "index.md", LUONNOS_TEMPLATE.substitute(values)),
        (docs_dir / "luonnos" / "en" / ".gitkeep", ""),
        (docs_dir / "promptit" / ".gitkeep", ""),
        (prod_dir / "tuotanto.json", build_tuotanto_json(course_id, title, languages, owner, today)),
        (prod_dir / "lahteet" / "lahderekisteri.json", build_registry_json(course_id, today)),
        (prod_dir / "lahteet" / "urlit.txt", URLS_TEMPLATE.substitute(values)),
    ]

    for relative in (
        "lahteet/alkuperaiset",
        "lahteet/kasitellyt",
        "lahteet/snapshots",
        "ajot",
        "sisalto/fi",
        "sisalto/en",
        "validointi",
        "vienti",
    ):
        files.append((prod_dir / relative / ".gitkeep", ""))

    for path, content in files:
        write_file(path, content, root, args.force, args.dry_run, result)

    return result, docs_dir, prod_dir


def print_report(
    result: WriteResult,
    course_id: str,
    prefix: str,
    docs_dir: Path,
    prod_dir: Path,
    root: Path,
    dry_run: bool,
) -> None:
    """Tulosta selkeä yhteenveto."""
    mode = "DRY RUN – ei kirjoitettu" if dry_run else "VALMIS"
    print(f"{mode}: {course_id}")
    print(f"  Julkinen:  {docs_dir.relative_to(root).as_posix()}")
    print(f"  Tuotanto:  {prod_dir.relative_to(root).as_posix()}")
    print(f"  Tehtävät:  {prefix}-001 … {prefix}-014")
    print(f"  Luotu:     {len(result.created)}")
    print(f"  Säilytetty:{len(result.kept):>3}")
    print(f"  Korvattu:  {len(result.overwritten)}")

    if result.overwritten:
        print("  Ylikirjoitetut:")
        for path in result.overwritten:
            print(f"    - {path}")

    print("")
    print("Seuraava:")
    print(f"  1. Täytä docs/kurssit/{course_id}/suunnitelma.md")
    print(f"  2. Kokoa lähteet ja aja /tuo-lahteet {course_id}")


def main(argv: list[str] | None = None) -> int:
    """Komentorivin pääohjelma."""
    try:
        args = parse_args(argv)
        result, docs_dir, prod_dir = scaffold(args)
    except ValueError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Tiedostovirhe: {exc}", file=sys.stderr)
        return 1

    prefix = validate_prefix(args.task_prefix) if args.task_prefix else derive_task_prefix(args.course_id)
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    print_report(result, args.course_id, prefix, docs_dir, prod_dir, root, args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
