#!/usr/bin/env python3
"""Generoi kurssikatalogin ja julkiset lähdeluettelot.

Työkalu lukee jokaisen kurssin ``tuotanto.json``-tiedoston ja lähderekisterin.
Sen jälkeen se kirjoittaa:

- ``docs/kurssit/index.md`` – kurssikatalogi
- ``docs/kurssit/<kurssi-id>/lahteet.md`` – julkinen lähdeluettelo

Julkinen lähdeluettelo näyttää vain lähteet, joiden ``public_citation`` on
``true``. Alkuperäiset tiedostopolut, SHA-256-tiivisteet, snapshotit ja
purettu teksti eivät koskaan päädy julkiselle sivulle.

Käyttö:
    py -3 tyokalut/koosta_sivut.py
    py -3 tyokalut/koosta_sivut.py --check
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlsplit

TOOL_VERSION = "1.0"

COURSES_DIR = Path("tuotanto") / "kurssit"
PUBLIC_COURSES_DIR = Path("docs") / "kurssit"
CATALOG_PATH = PUBLIC_COURSES_DIR / "index.md"

KNOWN_STATUSES = {
    "luonnos",
    "tarkistettu",
    "hyväksytty",
    "viety",
    "julkaistu",
}

SOURCE_ID_RE = re.compile(r"^SRC-(\d{4,})$")


@dataclass
class RegistrySummary:
    """Rekisterin julkiseen sivuun tarvittavat luvut."""

    total: int = 0
    reviewed: int = 0
    public: int = 0
    updated: str | None = None
    public_sources: list[dict] = field(default_factory=list)


@dataclass
class Course:
    """Yhden kurssin katalogitiedot."""

    course_id: str
    title: str
    status: str
    level: str
    languages: list[str]
    updated: str
    public_index: bool
    registry: RegistrySummary


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Generoi kurssikatalogi ja julkiset lähdeluettelot.",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Repon juurikansio (oletus: skriptin yläkansio)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Älä kirjoita tiedostoja; epäonnistu, jos generoidut sivut ovat vanhentuneet",
    )
    return parser.parse_args(argv)


def read_json(path: Path) -> dict:
    """Lue JSON-tiedosto ja anna selkeä virhe, jos se ei onnistu."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Tiedostoa ei löytynyt: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Virheellinen JSON tiedostossa {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError(f"Tiedoston {path} juuren pitää olla JSON-objekti.")
    return data


def require_text(data: dict, key: str, where: str) -> str:
    """Vaadi, että kenttä on ei-tyhjä merkkijono."""
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Kenttä {key!r} puuttuu tai ei ole teksti: {where}")
    return value.strip()


def optional_text(data: dict, key: str) -> str | None:
    """Lue valinnainen merkkijono turvallisesti."""
    value = data.get(key)
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def read_languages(data: dict, where: str) -> list[str]:
    """Lue kurssin kielet listana."""
    languages = data.get("languages")
    if languages is None:
        language = data.get("language")
        languages = [language] if isinstance(language, str) and language.strip() else []

    if not isinstance(languages, list) or not languages:
        raise ValueError(f"Kenttä 'languages' puuttuu tai on tyhjä: {where}")
    if not all(isinstance(item, str) and item.strip() for item in languages):
        raise ValueError(f"Kentän 'languages' pitää sisältää vain tekstejä: {where}")
    return [item.strip() for item in languages]


def validate_date(value: str, where: str) -> str:
    """Tarkista, että päiväys on ISO 8601 -muodossa."""
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Päiväys {value!r} ei ole muodossa VVVV-KK-PP: {where}") from exc
    return value


def source_sort_key(source: dict) -> tuple[int, int, str]:
    """Järjestä lähteet SRC-numeron mukaan."""
    source_id = str(source.get("source_id", ""))
    match = SOURCE_ID_RE.fullmatch(source_id)
    if match:
        return (0, int(match.group(1)), source_id)
    return (1, 0, source_id)


def load_registry(path: Path, course_id: str) -> RegistrySummary:
    """Lue lähderekisteri ja laske julkiset luvut."""
    if not path.is_file():
        raise ValueError(f"Lähderekisteriä ei löytynyt: {path}")

    data = read_json(path)
    if data.get("course_id") != course_id:
        raise ValueError(
            f"Rekisterin course_id on {data.get('course_id')!r}, odotettiin {course_id!r}: {path}"
        )

    sources = data.get("sources")
    if not isinstance(sources, list):
        raise ValueError(f"Rekisterin 'sources' pitää olla lista: {path}")

    for source in sources:
        if not isinstance(source, dict):
            raise ValueError(f"Rekisterin lähde ei ole JSON-objekti: {path}")
        if not isinstance(source.get("source_id"), str) or not source["source_id"].strip():
            raise ValueError(f"Rekisteristä puuttuu source_id: {path}")

    public_sources = [
        source for source in sources if source.get("public_citation") is True
    ]
    public_sources.sort(key=source_sort_key)

    updated = optional_text(data, "updated")
    if updated:
        validate_date(updated, str(path))

    return RegistrySummary(
        total=len(sources),
        reviewed=sum(
            1 for source in sources if source.get("review_status") == "ihminen_tarkistanut"
        ),
        public=len(public_sources),
        updated=updated,
        public_sources=public_sources,
    )


def load_course(root: Path, course_dir: Path) -> Course:
    """Lue yhden kurssin metadata ja rekisteri."""
    course_id = course_dir.name
    metadata_path = course_dir / "tuotanto.json"
    metadata = read_json(metadata_path)

    metadata_id = require_text(metadata, "course_id", str(metadata_path))
    if metadata_id != course_id:
        raise ValueError(
            f"Kansion nimi {course_id!r} ja tiedoston course_id {metadata_id!r} eroavat: {metadata_path}"
        )

    title = require_text(metadata, "title", str(metadata_path))
    status = require_text(metadata, "status", str(metadata_path))
    if status not in KNOWN_STATUSES:
        allowed = ", ".join(sorted(KNOWN_STATUSES))
        raise ValueError(f"Tuntematon tila {status!r}: {metadata_path} (sallitut: {allowed})")

    updated = validate_date(
        require_text(metadata, "updated", str(metadata_path)),
        str(metadata_path),
    )
    level = optional_text(metadata, "level") or "–"
    languages = read_languages(metadata, str(metadata_path))

    registry_relative = optional_text(metadata, "source_registry") or "lahteet/lahderekisteri.json"
    registry_path = course_dir / registry_relative
    registry = load_registry(registry_path, course_id)

    public_index = (root / PUBLIC_COURSES_DIR / course_id / "index.md").is_file()

    return Course(
        course_id=course_id,
        title=title,
        status=status,
        level=level,
        languages=languages,
        updated=updated,
        public_index=public_index,
        registry=registry,
    )


def collect_courses(root: Path) -> list[Course]:
    """Lue kaikki kurssit ja järjestä ne tunnuksen mukaan."""
    courses_root = root / COURSES_DIR
    if not courses_root.is_dir():
        raise ValueError(f"Kurssikansiota ei löytynyt: {courses_root}")

    course_dirs = sorted(
        (
            path
            for path in courses_root.iterdir()
            if path.is_dir() and not path.name.startswith(".")
        ),
        key=lambda path: path.name,
    )

    courses: list[Course] = []
    for course_dir in course_dirs:
        metadata_path = course_dir / "tuotanto.json"
        if not metadata_path.is_file():
            raise ValueError(f"Kurssikansiosta puuttuu tuotanto.json: {course_dir}")
        courses.append(load_course(root, course_dir))

    return courses


def clean_text(value: object) -> str:
    """Muunna arvo yhden rivin tekstiksi."""
    if value is None:
        return "–"
    text = str(value).replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text or "–"


def escape_markdown(value: object) -> str:
    """Turvallinen teksti Markdown-taulukon soluun."""
    text = clean_text(value)
    # Kenoviiva ensin, jotta myöhemmät korvaukset eivät riko sitä.
    text = text.replace("\\", "\\\\")
    text = text.replace("|", "\\|")
    # Estä raa'an HTML:n tulkinta lähdetiedoista.
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    return text


def format_date(value: str | None) -> str:
    """Näytä ISO-päiväys muodossa p.k.vvvv."""
    if not value:
        return "–"
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return escape_markdown(value)
    return f"{parsed.day}.{parsed.month}.{parsed.year}"


def yaml_string(value: str) -> str:
    """Muodosta YAML-front matteriin turvallinen merkkijono."""
    return json.dumps(value, ensure_ascii=False)


def web_link(value: object) -> str:
    """Muodosta julkinen linkki vain http(s)-osoitteesta."""
    if not isinstance(value, str):
        return "–"

    url = value.strip()
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return "–"

    host = parts.hostname or parts.netloc
    # Sulkumerkit ja pystyviiva rikkoisivat Markdown-linkin, joten ne koodataan.
    safe = ":/?#@!$&'*+,;=%-._~"
    destination = quote(url, safe=safe)
    return f"[{escape_markdown(host)}]({destination})"


def author_and_publisher(source: dict) -> str:
    """Yhdistä tekijä ja julkaisija yhdeksi soluksi."""
    parts: list[str] = []
    for key in ("author", "publisher"):
        value = source.get(key)
        if isinstance(value, str) and value.strip():
            parts.append(value.strip())
    return " / ".join(parts) if parts else "–"


def render_catalog(courses: list[Course]) -> str:
    """Muodosta kurssikatalogisivu."""
    lines = [
        "# Kurssit",
        "",
        "Tämä sivu on kurssikatalogi. Se listaa kaikki hubissa tuotettavat kurssit, niiden tilan ja julkiset lähdeluettelot.",
        "",
        '!!! note "Generoitu sivu"',
        "    Tämän sivun generoi `koosta_sivut.py` tiedostoista `tuotanto/kurssit/*/tuotanto.json` ja `lahteet/lahderekisteri.json`. Älä muokkaa sivua käsin.",
        "",
        "## Kurssit",
        "",
        "| Kurssi | Taso | Kielet | Julkiset lähteet | Tila | Päivitetty | TODO |",
        "| :--- | :--- | :--- | ---: | :--- | :--- | :--- |",
    ]

    if courses:
        for course in courses:
            title = escape_markdown(course.title)
            if course.public_index:
                title = f"[{title}]({course.course_id}/index.md)"

            sources_cell = (
                f"[{course.registry.public} kpl]({course.course_id}/lahteet.md)"
            )
            todo_cell = f"[{course.course_id} TODO]({course.course_id}/todo.md)"
            languages = escape_markdown(", ".join(course.languages))
            lines.append(
                f"| {title} | {escape_markdown(course.level)} | {languages} "
                f"| {sources_cell} | `{escape_markdown(course.status)}` "
                f"| {format_date(course.updated)} | {todo_cell} |"
            )
    else:
        lines.append("| – | – | – | – | – | – | – |")

    lines.extend(
        [
            "",
            "## Tilat",
            "",
            "| Tila | Merkitys | Omistaja |",
            "| :--- | :--- | :--- |",
            "| `luonnos` | keskeneräinen sisältö | tekijä |",
            "| `tarkistettu` | pedagogiikka, lähteet, lisenssi ja kieli tarkistettu | tarkistaja |",
            "| `hyväksytty` | valmis konversioon ja vientiin | hyväksyjä (ihminen) |",
            "| `viety` | vienti tehty app-repoon | `export_course.py` |",
            "| `julkaistu` | app deployattu ja savutesti tehty | app-repon deploy |",
            "",
            "Hubi omistaa kolme ensimmäistä tilaa. App omistaa kaksi viimeistä.",
            "",
            "## Uuden kurssin lisääminen",
            "",
            "1. Aja `/uusi-kurssi <id>` tai `scaffold_course.py`.",
            "2. Täytä `tuotanto/kurssit/<id>/tuotanto.json`.",
            "3. Kirjoita kurssin suunnitelma ja TODO.",
            "4. Aja `koosta_sivut.py`, niin katalogi päivittyy.",
            "",
        ]
    )
    return "\n".join(lines)


def render_sources(course: Course) -> str:
    """Muodosta kurssin julkinen lähdeluettelosivu."""
    title = escape_markdown(course.title)
    registry_path = (
        f"tuotanto/kurssit/{course.course_id}/lahteet/lahderekisteri.json"
    )

    lines = [
        "---",
        f"title: {yaml_string(f'{course.title} – lähteet')}",
        "---",
        "",
        "# Julkinen lähdeluettelo",
        "",
        f"Kurssin **{title}** julkinen lähdeluettelo. Sivu generoidaan rekisteristä `{registry_path}` työkalulla `koosta_sivut.py`.",
        "",
        '!!! warning "Generoitu sivu"',
        "    Älä muokkaa tätä sivua käsin. Muutokset tehdään lähderekisteriin, minkä jälkeen sivu generoidaan uudelleen.",
        "",
        '!!! info "Mitä julkisesti näytetään"',
        "    Vain lähteet, joiden `public_citation` on `true`. Alkuperäiset tiedostot, purettu teksti, snapshotit ja tiedostopolut eivät ole julkisia eivätkä gitissä.",
        "",
        "## Rekisterin tila",
        "",
        "| Kohde | Arvo |",
        "| :--- | :--- |",
        f"| Lähteitä | {course.registry.total} |",
        f"| Ihmisen tarkistamia | {course.registry.reviewed} |",
        f"| Julkisesti viitattavia | {course.registry.public} |",
        f"| Rekisterin päiväys | {format_date(course.registry.updated)} |",
        "",
        "## Lähteet",
        "",
        "| ID | Tyyppi | Otsikko | Tekijä / julkaisija | Lisenssi | Lähde | Noudettu |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    if course.registry.public_sources:
        for source in course.registry.public_sources:
            lines.append(
                "| {source_id} | {type} | {title} | {author} | {license} | {link} | {retrieved} |".format(
                    source_id=escape_markdown(source.get("source_id")),
                    type=escape_markdown(source.get("type")),
                    title=escape_markdown(source.get("title") or source.get("source_id")),
                    author=escape_markdown(author_and_publisher(source)),
                    license=escape_markdown(source.get("license")),
                    link=web_link(source.get("original_location")),
                    retrieved=format_date(optional_text(source, "retrieved_at")),
                )
            )
    else:
        lines.append("| – | – | Ei julkisia lähteitä vielä | – | – | – | – |")

    lines.extend(
        [
            "",
            "## Julkiset lähdekentät",
            "",
            "| Kenttä | Merkitys |",
            "| :--- | :--- |",
            "| `source_id` | Pysyvä tunnus, esimerkiksi `SRC-0001` |",
            "| `type`, `format` | Lähteen tyyppi ja tiedostomuoto |",
            "| `title` | Lähteen nimi |",
            "| `author`, `publisher` | Tekijä ja julkaisija |",
            "| `license` | Lisenssi tai käyttöoikeus |",
            "| `published_at`, `retrieved_at` | Julkaisu- ja noutopäivä |",
            "| `review_status` | Ihmisen tarkistuksen tila |",
            "| `public_citation` | Saako lähteen näyttää julkisesti |",
            "",
            "## Lisenssit",
            "",
            "- Lukeminen ei anna oikeutta julkaista sisältöä.",
            "- Epäselvä lisenssi estää julkaisun.",
            "- Pitkät lainaukset pidetään yksityisessä `kasitellyt/`-kansiossa.",
            "- Julkinen sisältö kirjoitetaan omin sanoin.",
            "",
        ]
    )

    if course.public_index:
        lines.extend(
            [
                "Takaisin [kurssisivulle](index.md).",
                "",
            ]
        )

    return "\n".join(lines)


def collect_outputs(root: Path) -> dict[Path, str]:
    """Kerää kaikki generoitavat tiedostot muistiin."""
    courses = collect_courses(root)

    outputs: dict[Path, str] = {
        root / CATALOG_PATH: render_catalog(courses),
    }
    for course in courses:
        page_path = root / PUBLIC_COURSES_DIR / course.course_id / "lahteet.md"
        outputs[page_path] = render_sources(course)

    return outputs


def write_text_atomic(path: Path, content: str) -> None:
    """Kirjoita tiedosto atomisesti."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    temporary.replace(path)


def read_existing(path: Path) -> str | None:
    """Lue olemassa oleva tiedosto tai palauta None."""
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"Tiedostoa ei voitu lukea: {path} ({exc})") from exc


def write_outputs(outputs: dict[Path, str], check: bool) -> list[Path]:
    """Kirjoita muuttuneet tiedostot tai kerää ne check-tilassa."""
    changed: list[Path] = []
    for path, content in outputs.items():
        if read_existing(path) == content:
            continue
        changed.append(path)
        if not check:
            write_text_atomic(path, content)
    return changed


def run(args: argparse.Namespace) -> tuple[Path, list[Path]]:
    """Suorita generointi ja palauta juuri sekä muuttuneet polut."""
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    outputs = collect_outputs(root)
    changed = write_outputs(outputs, args.check)
    return root, changed


def main(argv: list[str] | None = None) -> int:
    """Komentorivin pääohjelma."""
    try:
        args = parse_args(argv)
        root, changed = run(args)
    except ValueError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 1

    relative = [path.relative_to(root).as_posix() for path in changed]

    if args.check:
        if relative:
            print("Virhe: generoidut sivut ovat vanhentuneet:", file=sys.stderr)
            for item in relative:
                print(f"  - {item}", file=sys.stderr)
            print("Aja: py -3 tyokalut/koosta_sivut.py", file=sys.stderr)
            return 1
        print("Generoidut sivut ovat ajan tasalla.")
        return 0

    if relative:
        print(f"Päivitetty {len(relative)} sivua:")
        for item in relative:
            print(f"  - {item}")
    else:
        print("Ei muutoksia.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
