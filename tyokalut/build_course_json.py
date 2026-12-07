#!/usr/bin/env python3
"""Rakenna app-repon JSON vain hyväksytyistä Markdown-sivuista.

Työkalu lukee kurssin ``tuotanto.json``-metadatan ja
``docs/kurssit/<id>/luonnos/``-kansion hyväksytyt sivut. Se muuntaa
sallitut Markdown-lohkot app-repon Pydantic-mallien mukaiseksi JSONiksi:

- ``sisalto/course.json`` – kurssin manifesti
- ``sisalto/<kieli>/<moduuli>/<oppitunti>.json`` – kielikohtainen oppitunti
- ``validointi/build.json`` – koosteen johdetut kentät

Työkalu ei kirjoita mitään, jos yksikin sivu on hyväksymättä tai rakenne
on tuntematon. Tuloste on deterministinen: 2 välilyöntiä, UTF-8,
loppurivi ja vakaa avainjärjestys.

Käyttö:
    py -3 tyokalut/build_course_json.py --course fast-english-b1-c2
    py -3 tyokalut/build_course_json.py --course fast-english-b1-c2 --check
    py -3 tyokalut/build_course_json.py --course fast-english-b1-c2 --dry-run
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Tuodaan yhteiset Markdown- ja metadata-aputoiminnot validaattorista,
# jotta front matter ja lohkosäännöt pysyvät samoina molemmissa työkaluissa.
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_course import (  # noqa: E402
    ADMONITION_RE,
    HEADING_RE,
    HORIZONTAL_RULE_RE,
    INLINE_HTML_RE,
    LIST_RE,
    TABLE_SEPARATOR_RE,
    Course,
    Report,
    collect_draft_paths,
    is_block_start,
    load_course,
    load_registry,
    non_empty_text,
    parse_front_matter,
    positive_int,
    read_json_file,
    relative,
    scan_security,
    split_front_matter,
    split_table_row,
)

TOOL_VERSION = "1.0"

CONTENT_DIR = Path("sisalto")
VALIDATION_DIR = Path("validointi")
SCHEMA_DIR = Path("skeemat")
DEFAULT_ESTIMATED_MINUTES = 30
APPROVED = "hyväksytty"
ALLOWED_CALLOUTS = {"note", "warning", "tip"}

LESSON_SLUG_RE = re.compile(
    r"^(?P<module>\d{2})-(?P<lesson>\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$"
)
MODULE_ID_RE = re.compile(r"^(?P<order>\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SOURCE_ITEM_RE = re.compile(r"^SRC-\d{4,}(#[A-Za-z0-9_.:-]+)?$")


@dataclass
class Draft:
    """Yksi hyväksytty Markdown-sivu ja siitä johdettu rakenne."""

    path: Path
    rel_path: str
    lesson_slug: str
    lesson_id: str
    language: str
    title: str
    module_id: str
    order: int
    estimated_minutes: int
    blocks: list[dict]
    signature: list[tuple]
    sources: list[str]


@dataclass
class ModuleMetadata:
    """Kurssimetadatan moduulitieto."""

    module_id: str
    order: int
    titles: dict[str, str]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Rakenna app-JSON hyväksytyistä Markdown-sivuista.",
    )
    parser.add_argument(
        "--course",
        required=True,
        dest="course_id",
        help="Kurssin tunnus, esim. fast-english-b1-c2",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Repon juurikansio (oletus: skriptin yläkansio)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Älä kirjoita; epäonnistu, jos generoitu JSON on vanhentunut",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Näytä muutokset ilman kirjoituksia",
    )
    return parser.parse_args(argv)


def render_json(data: Any) -> str:
    """Muodosta deterministinen JSON-teksti."""
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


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


def schema_version(root: Path) -> str:
    """Lue hubin skeemaversio."""
    path = root / SCHEMA_DIR / "VERSION"
    if not path.is_file():
        raise ValueError(f"Skeemaversiota ei löytynyt: {path}")
    try:
        version = path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise ValueError(f"Skeemaversiota ei voitu lukea: {path} ({exc})") from exc
    if not re.match(r"^\d+\.\d+\.\d+$", version):
        raise ValueError(f"Skeemaversion muoto on virheellinen: {version!r}")
    return version


# --- METADATA ---


def language_map(
    metadata: dict,
    key: str,
    course: Course,
    report: Report,
) -> dict[str, str]:
    """Lue kielikartta ja vaadi teksti jokaiselle kurssin kielelle."""
    raw = metadata.get(key)
    rel_path = relative(course.root, course.prod_dir / "tuotanto.json")
    if not isinstance(raw, dict):
        report.add("esto", "metadata", f"Kentän {key!r} pitää olla JSON-objekti.", rel_path)
        return {}

    result: dict[str, str] = {}
    for language in course.languages:
        value = raw.get(language)
        if not isinstance(value, str) or not value.strip():
            report.add(
                "esto",
                "metadata",
                f"Kentästä {key!r} puuttuu kielen {language!r} teksti.",
                rel_path,
            )
            continue
        result[language] = value.strip()

    for language in raw:
        if language not in course.languages:
            report.add(
                "varoitus",
                "metadata",
                f"Kentässä {key!r} on tuntematon kieli {language!r}.",
                rel_path,
            )
    return result


def load_modules_metadata(
    metadata: dict,
    course: Course,
    report: Report,
) -> dict[str, ModuleMetadata]:
    """Lue moduulien tunnukset, järjestykset ja otsikot."""
    rel_path = relative(course.root, course.prod_dir / "tuotanto.json")
    raw = metadata.get("modules")
    if not isinstance(raw, list) or not raw:
        report.add(
            "esto",
            "metadata",
            "Kentän 'modules' pitää olla ei-tyhjä lista. Lisää jokaisen moduulin module_id, order ja titles.",
            rel_path,
        )
        return {}

    modules: dict[str, ModuleMetadata] = {}
    orders: set[int] = set()
    for index, item in enumerate(raw, start=1):
        if not isinstance(item, dict):
            report.add("esto", "metadata", f"Moduuli {index} ei ole JSON-objekti.", rel_path)
            continue

        module_id = non_empty_text(item.get("module_id"))
        if module_id is None or not MODULE_ID_RE.match(module_id):
            report.add(
                "esto",
                "metadata",
                f"Moduulin {index} module_id puuttuu tai ei ole muotoa 01-moduuli.",
                rel_path,
            )
            continue
        if module_id in modules:
            report.add("esto", "metadata", f"Moduuli {module_id!r} toistuu.", rel_path)
            continue

        order = positive_int(item.get("order"))
        if order is None:
            report.add("esto", "metadata", f"Moduulilta {module_id!r} puuttuu positiivinen order.", rel_path)
            continue
        if order in orders:
            report.add("esto", "metadata", f"Moduulin järjestysnumero {order} toistuu.", rel_path)
            continue
        orders.add(order)

        titles = language_map(item, "titles", course, report)
        if len(titles) != len(course.languages):
            continue
        modules[module_id] = ModuleMetadata(module_id=module_id, order=order, titles=titles)

    return modules


# --- MARKDOWN-LOHKOT ---


def parse_callout_body(
    body_lines: list[tuple[int, str]],
) -> str:
    """Muodosta calloutin teksti sisennetyistä riveistä."""
    groups: list[list[str]] = []
    current: list[str] = []
    for _, line in body_lines:
        text = line.strip()
        if not text:
            if current:
                groups.append(current)
                current = []
            continue
        current.append(text)
    if current:
        groups.append(current)
    return "\n\n".join(" ".join(group) for group in groups)


def parse_table(
    table_lines: list[tuple[int, str]],
    rel_path: str,
    report: Report,
) -> dict | None:
    """Muunna Markdown-taulukko JSON-lohkoksi."""
    if len(table_lines) < 2:
        report.add(
            "virhe",
            "taulukko",
            "Taulukossa pitää olla otsikkorivi ja erotinrivi.",
            rel_path,
            table_lines[0][0] if table_lines else None,
        )
        return None

    header = [cell.replace("\\|", "|") for cell in split_table_row(table_lines[0][1])]
    separator = split_table_row(table_lines[1][1])
    width = len(header)
    start_line = table_lines[0][0]

    if not header or any(not cell for cell in header):
        report.add("virhe", "taulukko", "Taulukon otsikkosolu ei saa olla tyhjä.", rel_path, start_line)
    if len(separator) != width:
        report.add(
            "virhe",
            "taulukko",
            "Taulukon erotinrivin sarakemäärä ei vastaa otsikkoa.",
            rel_path,
            table_lines[1][0],
        )
    for cell in separator:
        if not TABLE_SEPARATOR_RE.match(cell):
            report.add(
                "virhe",
                "taulukko",
                f"Virheellinen taulukon erotinsolu: {cell!r}.",
                rel_path,
                table_lines[1][0],
            )
            break

    rows: list[list[str]] = []
    for number, line in table_lines[2:]:
        cells = [cell.replace("\\|", "|") for cell in split_table_row(line)]
        if len(cells) != width:
            report.add(
                "virhe",
                "taulukko",
                f"Taulukon rivillä on {len(cells)} solua, odotettiin {width}.",
                rel_path,
                number,
            )
        rows.append(cells)

    return {
        "headers": header,
        "rows": rows,
    }


def parse_blocks(
    body_lines: list[tuple[int, str]],
    rel_path: str,
    report: Report,
) -> tuple[list[dict], list[tuple]]:
    """Muunna Markdown-runko JSON-lohkoiksi ja rakenneallekirjoitukseksi."""
    blocks: list[dict] = []
    signature: list[tuple] = []
    index = 0

    while index < len(body_lines):
        line_number, raw_line = body_lines[index]
        stripped = raw_line.strip()

        if not stripped:
            index += 1
            continue

        if stripped.startswith(("```", "~~~")):
            fence = stripped[:3]
            report.add("virhe", "lohko", "Koodilohko ei ole tuettu MVP:ssä.", rel_path, line_number)
            index += 1
            while index < len(body_lines) and not body_lines[index][1].strip().startswith(fence):
                index += 1
            index += 1
            continue

        heading = HEADING_RE.match(stripped)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if level not in (2, 3):
                report.add(
                    "virhe",
                    "otsikko",
                    f"H{level}-otsikko ei ole sallittu; käytä H2- tai H3-otsikkoa.",
                    rel_path,
                    line_number,
                )
            if not text:
                report.add("virhe", "otsikko", "Otsikko on tyhjä.", rel_path, line_number)
            if INLINE_HTML_RE.search(text):
                report.add("virhe", "lohko", "Raaka HTML ei ole tuettu.", rel_path, line_number)
            block = {
                "id": f"b{len(blocks) + 1}",
                "type": "heading",
                "text": text,
                "level": level,
            }
            blocks.append(block)
            signature.append(("heading", level))
            index += 1
            continue

        if stripped.startswith("!!!"):
            match = ADMONITION_RE.match(stripped)
            variant = ""
            if match:
                variant = match.group(1).lower()
                if variant not in ALLOWED_CALLOUTS:
                    report.add(
                        "virhe",
                        "callout",
                        f"Callout-tyyppi {variant!r} ei ole sallittu; käytä tyyppiä note, warning tai tip.",
                        rel_path,
                        line_number,
                    )
            else:
                report.add("virhe", "callout", "Callout-rivi ei ole kelvollinen.", rel_path, line_number)

            index += 1
            body: list[tuple[int, str]] = []
            while index < len(body_lines):
                next_number, next_line = body_lines[index]
                if not next_line.strip():
                    body.append((next_number, next_line))
                    index += 1
                    continue
                if next_line.startswith("    ") or next_line.startswith("\t"):
                    body.append((next_number, next_line))
                    index += 1
                    continue
                break

            text = parse_callout_body(body)
            if not text:
                report.add("virhe", "callout", "Callout on tyhjä.", rel_path, line_number)
            for number, line in body:
                inner = line.strip()
                if LIST_RE.match(inner):
                    report.add("virhe", "callout", "Lista ei ole sallittu calloutin sisällössä.", rel_path, number)
                if inner.startswith("!!!"):
                    report.add("virhe", "callout", "Sisäkkäinen callout ei ole sallittu.", rel_path, number)

            title = None
            if match and match.group(2):
                title = match.group(2).strip()
                if len(title) >= 2 and title[0] == title[-1] and title[0] in {'"', "'"}:
                    title = title[1:-1].strip()
                if not title:
                    title = None

            block: dict[str, Any] = {
                "id": f"b{len(blocks) + 1}",
                "type": "callout",
                "text": text,
                "variant": variant,
            }
            if title:
                block["title"] = title
            blocks.append(block)
            signature.append(("callout", variant))
            continue

        if stripped.startswith("|"):
            table_lines: list[tuple[int, str]] = []
            while index < len(body_lines):
                next_number, next_line = body_lines[index]
                if not next_line.strip().startswith("|"):
                    break
                table_lines.append((next_number, next_line))
                index += 1
            table = parse_table(table_lines, rel_path, report)
            if table is not None:
                table_block = {
                    "id": f"b{len(blocks) + 1}",
                    "type": "table",
                    "headers": table["headers"],
                    "rows": table["rows"],
                }
                blocks.append(table_block)
                signature.append(("table", len(table["headers"]), len(table["rows"])))
            continue

        if LIST_RE.match(stripped):
            report.add("virhe", "lohko", "Lista ei ole tuettu MVP:ssä.", rel_path, line_number)
            index += 1
            continue

        if stripped.startswith(">"):
            report.add("virhe", "lohko", "Lainaus (blockquote) ei ole tuettu.", rel_path, line_number)
            index += 1
            continue

        if stripped.startswith("!["):
            report.add("virhe", "lohko", "Kuva ei ole tuettu MVP:ssä.", rel_path, line_number)
            index += 1
            continue

        if stripped.startswith("<"):
            report.add("virhe", "lohko", "Raaka HTML ei ole tuettu.", rel_path, line_number)
            index += 1
            continue

        if HORIZONTAL_RULE_RE.match(stripped):
            report.add("virhe", "lohko", "Vaakaviiva ei ole tuettu sisältölohko.", rel_path, line_number)
            index += 1
            continue

        # Kappale: kerää peräkkäiset ei-tyhjät rivit yhdeksi lohkoksi.
        paragraph_lines: list[str] = []
        while index < len(body_lines):
            next_number, next_line = body_lines[index]
            next_stripped = next_line.strip()
            if not next_stripped or is_block_start(next_stripped):
                break
            if "![" in next_line:
                report.add("virhe", "lohko", "Kuva ei ole tuettu MVP:ssä.", rel_path, next_number)
            if INLINE_HTML_RE.search(next_line):
                report.add("virhe", "lohko", "Raaka HTML ei ole tuettu.", rel_path, next_number)
            paragraph_lines.append(next_stripped)
            index += 1

        text = " ".join(paragraph_lines)
        if text:
            blocks.append(
                {
                    "id": f"b{len(blocks) + 1}",
                    "type": "paragraph",
                    "text": text,
                }
            )
            signature.append(("paragraph",))

    if not blocks:
        report.add("virhe", "rakenne", "Oppitunnissa ei ole yhtään sisältölohkoa.", rel_path)

    return blocks, signature


# --- LUONNOSTEN LUKU ---


def parse_draft(
    course: Course,
    path: Path,
    expected_language: str,
    modules: dict[str, ModuleMetadata],
    registry: set[str],
    report: Report,
) -> Draft | None:
    """Lue ja validoi yksi hyväksytty Markdown-sivu."""
    rel_path = relative(course.root, path)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        report.add("esto", "tiedosto", f"Tiedostoa ei voitu lukea: {exc}", rel_path)
        return None

    scan_security(rel_path, text, report)

    front_text, body_lines, body_start = split_front_matter(text)
    if front_text is None:
        report.add("esto", "front matter", "Front matter puuttuu tai sitä ei suljeta kolmella viivalla.", rel_path, 1)
        return None

    data = parse_front_matter(front_text, rel_path, report)
    if data is None:
        return None

    required = ("id", "title", "module", "language", "status", "sources")
    for key in required:
        if key not in data:
            report.add("esto", "front matter", f"Pakollinen kenttä {key!r} puuttuu.", rel_path)

    lesson_slug = non_empty_text(data.get("id"))
    if lesson_slug is None:
        report.add("esto", "front matter", "Kentän 'id' pitää olla ei-tyhjä teksti.", rel_path)
        return None
    if lesson_slug != path.stem:
        report.add(
            "esto",
            "tunniste",
            f"Tiedostonimi {path.stem!r} ja id {lesson_slug!r} eroavat.",
            rel_path,
        )
        return None

    slug_match = LESSON_SLUG_RE.match(lesson_slug)
    if slug_match is None:
        report.add(
            "esto",
            "tunniste",
            f"Oppituntitunnus {lesson_slug!r} ei ole muotoa 01-01-nimi.",
            rel_path,
        )
        return None

    module_id = non_empty_text(data.get("module"))
    if module_id is None:
        report.add("esto", "front matter", "Kentän 'module' pitää olla ei-tyhjä teksti.", rel_path)
        return None
    if module_id not in modules:
        report.add(
            "esto",
            "moduuli",
            f"Moduulia {module_id!r} ei löytynyt tuotanto.jsonin modules-listasta.",
            rel_path,
        )
        return None
    if not module_id.startswith(lesson_slug[:2]):
        report.add(
            "esto",
            "moduuli",
            f"Oppitunti {lesson_slug!r} ei kuulu moduuliin {module_id!r}.",
            rel_path,
        )
        return None

    title = non_empty_text(data.get("title"))
    if title is None:
        report.add("esto", "front matter", "Kentän 'title' pitää olla ei-tyhjä teksti.", rel_path)
        return None

    language = non_empty_text(data.get("language"))
    if language is None:
        report.add("esto", "front matter", "Kentän 'language' pitää olla ei-tyhjä teksti.", rel_path)
        return None
    if language != expected_language:
        report.add(
            "esto",
            "polku",
            f"Tiedosto on kielen {expected_language!r} kansiossa, mutta front matterissa on {language!r}.",
            rel_path,
        )
        return None
    if language not in course.languages:
        report.add("esto", "kieli", f"Kieli {language!r} ei ole kurssin kielilistassa.", rel_path)
        return None

    status = non_empty_text(data.get("status"))
    if status != APPROVED:
        report.add(
            "esto",
            "hyväksyntä",
            f"Sivu on tilassa {status!r}. Vain 'hyväksytty' voidaan muuntaa JSONiksi.",
            rel_path,
        )
        return None

    estimated_minutes = DEFAULT_ESTIMATED_MINUTES
    if "estimated_minutes" in data:
        parsed_minutes = positive_int(data.get("estimated_minutes"))
        if parsed_minutes is None:
            report.add(
                "esto",
                "front matter",
                "Kentän 'estimated_minutes' pitää olla positiivinen kokonaisluku.",
                rel_path,
            )
            return None
        estimated_minutes = parsed_minutes

    raw_sources = data.get("sources")
    sources: list[str] = []
    if not isinstance(raw_sources, list) or not raw_sources:
        report.add("esto", "lähteet", "Kentän 'sources' pitää olla ei-tyhjä lista.", rel_path)
        return None
    for item in raw_sources:
        if not isinstance(item, str) or not SOURCE_ITEM_RE.match(item.strip()):
            report.add(
                "esto",
                "lähteet",
                f"Lähdeviite {item!r} ei ole muotoa SRC-0001 tai SRC-0001#p12.",
                rel_path,
            )
            continue
        source_id = item.strip().split("#", 1)[0]
        sources.append(source_id)
        if source_id not in registry:
            report.add("esto", "lähteet", f"Lähdettä {source_id} ei löytynyt lähderekisteristä.", rel_path)

    numbered_body = [(body_start + index, line) for index, line in enumerate(body_lines)]
    blocks, signature = parse_blocks(numbered_body, rel_path, report)

    return Draft(
        path=path,
        rel_path=rel_path,
        lesson_slug=lesson_slug,
        lesson_id=f"{lesson_slug[:2]}-{lesson_slug[3:5]}",
        language=language,
        title=title,
        module_id=module_id,
        order=int(slug_match.group("lesson")),
        estimated_minutes=estimated_minutes,
        blocks=blocks,
        signature=signature,
        sources=sources,
    )


def load_drafts(
    course: Course,
    modules: dict[str, ModuleMetadata],
    registry: set[str],
    report: Report,
) -> dict[str, dict[str, Draft]]:
    """Lue kaikki luonnokset ja ryhmittele ne oppitunneittain ja kielittäin."""
    grouped: dict[str, dict[str, Draft]] = {}
    for path, expected_language in collect_draft_paths(course, report):
        draft = parse_draft(course, path, expected_language, modules, registry, report)
        if draft is None:
            continue
        versions = grouped.setdefault(draft.lesson_slug, {})
        if draft.language in versions:
            report.add(
                "esto",
                "tunniste",
                f"Oppitunnista {draft.lesson_slug!r} on useampi {draft.language!r}-versio.",
                draft.rel_path,
            )
            continue
        versions[draft.language] = draft

    if not grouped:
        report.add(
            "esto",
            "luonnokset",
            "Hyväksyttyjä oppituntiluonnoksia ei löytynyt. JSONia ei voi rakentaa.",
            relative(course.root, course.docs_dir / "luonnos"),
        )
    return grouped


def check_language_parity(
    grouped: dict[str, dict[str, Draft]],
    course: Course,
    report: Report,
) -> None:
    """Varmista, että jokaisella oppitunnilla on kaikki kielet ja sama rakenne."""
    expected = set(course.languages)
    for lesson_slug, versions in sorted(grouped.items()):
        missing = expected - set(versions)
        if missing:
            available = next(iter(versions.values()))
            report.add(
                "esto",
                "kieliversio",
                f"Oppitunnilta {lesson_slug!r} puuttuu kielet: {', '.join(sorted(missing))}.",
                available.rel_path,
            )
            continue

        reference_language = (
            course.default_language if course.default_language in versions else sorted(versions)[0]
        )
        reference = versions[reference_language]
        for language in sorted(versions):
            draft = versions[language]
            if draft.estimated_minutes != reference.estimated_minutes:
                report.add(
                    "esto",
                    "kieliversio",
                    f"Oppitunnin {lesson_slug!r} estimated_minutes eroaa: "
                    f"{reference_language}={reference.estimated_minutes}, {language}={draft.estimated_minutes}.",
                    draft.rel_path,
                )
            if draft.signature != reference.signature:
                for index in range(max(len(reference.signature), len(draft.signature))):
                    left = reference.signature[index] if index < len(reference.signature) else None
                    right = draft.signature[index] if index < len(draft.signature) else None
                    if left != right:
                        report.add(
                            "esto",
                            "kieliversio",
                            f"Oppitunnin {lesson_slug!r} lohko {index + 1} eroaa: "
                            f"{reference_language}={left!r}, {language}={right!r}.",
                            draft.rel_path,
                        )
                        break


# --- MANIFESTIN RAKENTAMINEN ---


def build_lessons_by_module(
    grouped: dict[str, dict[str, Draft]],
    modules: dict[str, ModuleMetadata],
    course: Course,
    report: Report,
) -> dict[str, list[dict[str, Draft]]]:
    """Ryhmittele oppitunnit moduuleihin ja tarkista järjestykset."""
    lessons: dict[str, list[dict[str, Draft]]] = {module_id: [] for module_id in modules}
    for lesson_slug, versions in sorted(grouped.items()):
        draft = versions.get(course.default_language) or next(iter(versions.values()))
        lessons.setdefault(draft.module_id, []).append(versions)

    for module_id, module_lessons in lessons.items():
        if not module_lessons:
            report.add(
                "esto",
                "moduuli",
                f"Moduulilla {module_id!r} ei ole yhtään hyväksyttyä oppituntia.",
                "tuotanto.json",
            )
            continue
        orders: set[int] = set()
        for versions in module_lessons:
            draft = versions.get(course.default_language) or next(iter(versions.values()))
            if draft.order in orders:
                report.add(
                    "esto",
                    "oppitunti",
                    f"Moduulissa {module_id!r} oppitunnin järjestysnumero {draft.order} toistuu.",
                    draft.rel_path,
                )
            orders.add(draft.order)

    return lessons


def build_outputs(
    course: Course,
    modules: dict[str, ModuleMetadata],
    grouped: dict[str, dict[str, Draft]],
    lessons_by_module: dict[str, list[dict[str, Draft]]],
    version: str,
    report: Report,
) -> tuple[dict[Path, str], dict]:
    """Muodosta kaikki kirjoitettavat tiedostot ja koosteraportti."""
    rel_metadata = relative(course.root, course.prod_dir / "tuotanto.json")
    titles = language_map(course.metadata, "titles", course, report)
    descriptions = language_map(course.metadata, "descriptions", course, report)

    updated = non_empty_text(course.metadata.get("updated"))
    if updated is None or not DATE_RE.match(updated):
        report.add("esto", "metadata", "Kentän 'updated' pitää olla muotoa YYYY-MM-DD.", rel_metadata)

    metadata_version = non_empty_text(course.metadata.get("schema_version"))
    if metadata_version != version:
        report.add(
            "esto",
            "skeema",
            f"tuotanto.jsonin schema_version {metadata_version!r} eroaa hubin versiosta {version!r}.",
            rel_metadata,
        )

    if course.metadata.get("status") != APPROVED:
        report.add(
            "esto",
            "hyväksyntä",
            f"Kurssin tila on {course.metadata.get('status')!r}. Vain 'hyväksytty' voidaan muuntaa JSONiksi.",
            rel_metadata,
        )
    for key in ("approved_by", "approved_commit"):
        if non_empty_text(course.metadata.get(key)) is None:
            report.add("esto", "hyväksyntä", f"Kenttä {key!r} puuttuu tai on tyhjä.", rel_metadata)

    if report.count("esto") or report.count("virhe"):
        return {}, {}

    manifest_modules: list[dict] = []
    content_dir = course.prod_dir / CONTENT_DIR
    lesson_count = 0
    total_minutes = 0

    for module in sorted(modules.values(), key=lambda item: item.order):
        module_lessons = lessons_by_module.get(module.module_id, [])
        manifest_lessons: list[dict] = []
        for versions in sorted(
            module_lessons,
            key=lambda item: (item.get(course.default_language) or next(iter(item.values()))).order,
        ):
            reference = versions.get(course.default_language) or next(iter(versions.values()))
            lesson_titles: dict[str, str] = {}
            files: dict[str, str] = {}
            for language in course.languages:
                draft = versions[language]
                lesson_titles[language] = draft.title
                files[language] = f"{language}/{module.module_id}/{draft.lesson_slug}.json"

            manifest_lessons.append(
                {
                    "lesson_id": reference.lesson_id,
                    "order": reference.order,
                    "titles": lesson_titles,
                    "files": files,
                    "estimated_minutes": reference.estimated_minutes,
                }
            )
            lesson_count += 1
            total_minutes += reference.estimated_minutes

        manifest_modules.append(
            {
                "module_id": module.module_id,
                "order": module.order,
                "titles": module.titles,
                "lessons": manifest_lessons,
            }
        )

    estimated_hours = max(1, math.ceil(total_minutes / 60)) if total_minutes else 0
    manifest = {
        "course_id": course.course_id,
        "available_languages": list(course.languages),
        "default_language": course.default_language,
        "titles": titles,
        "descriptions": descriptions,
        "estimated_hours": estimated_hours,
        "modules": manifest_modules,
    }

    outputs: dict[Path, str] = {
        content_dir / "course.json": render_json(manifest),
    }

    for versions in grouped.values():
        for language in course.languages:
            draft = versions[language]
            lesson_data = {
                "lesson_id": draft.lesson_id,
                "language": language,
                "title": draft.title,
                "estimated_minutes": draft.estimated_minutes,
                "blocks": draft.blocks,
            }
            outputs[content_dir / language / draft.module_id / f"{draft.lesson_slug}.json"] = render_json(
                lesson_data
            )

    report_data = {
        "course_id": course.course_id,
        "schema_version": version,
        "updated": updated,
        "module_count": len(manifest_modules),
        "lesson_count": lesson_count,
        "estimated_minutes": total_minutes,
        "estimated_hours": estimated_hours,
        "languages": list(course.languages),
        "files": sorted(
            path.relative_to(course.prod_dir).as_posix()
            for path in outputs
        ),
    }
    outputs[course.prod_dir / VALIDATION_DIR / "build.json"] = render_json(report_data)

    return outputs, report_data


# --- KIRJOITUS JA RAPORTTI ---


def find_stale(
    content_dir: Path,
    outputs: dict[Path, str],
    languages: list[str],
) -> list[Path]:
    """Etsi generoidut JSONit, joita ei enää tarvita."""
    expected = {path.resolve() for path in outputs}
    stale: list[Path] = []
    for language in languages:
        language_dir = content_dir / language
        if not language_dir.is_dir():
            continue
        for path in sorted(language_dir.rglob("*.json")):
            if path.resolve() not in expected:
                stale.append(path)
    return stale


def compute_changes(
    outputs: dict[Path, str],
    stale: list[Path],
) -> list[Path]:
    """Palauta tiedostot, jotka pitää kirjoittaa."""
    changed: list[Path] = []
    for path, content in sorted(outputs.items(), key=lambda item: item[0].as_posix()):
        if read_existing(path) != content:
            changed.append(path)
    return changed


def print_report(
    course: Course,
    report: Report,
    outputs: dict[Path, str],
    report_data: dict,
    changed: list[Path],
    stale: list[Path],
    check: bool,
    dry_run: bool,
) -> int:
    """Tulosta tulos ja palauta vientikoodi."""
    findings = report.sorted_findings()
    if findings:
        for finding in findings:
            print(finding.format())
        print("")

    if report.count("esto") or report.count("virhe"):
        summary = ", ".join(
            f"{severity} {report.count(severity)}" for severity in ("esto", "virhe", "varoitus")
        )
        print(f"Yhteenveto: {summary}")
        print("JSONia ei rakennettu.")
        return 1

    if report_data:
        print(f"Kurssi: {course.course_id}")
        print(f"Moduulit: {report_data['module_count']}")
        print(f"Oppitunnit: {report_data['lesson_count']}")
        print(
            f"Arvioitu aika: {report_data['estimated_minutes']} min "
            f"({report_data['estimated_hours']} h)"
        )
        print(f"Päivitetty: {report_data['updated']}")

    relative_changed = [
        path.relative_to(course.root).as_posix() if path.is_relative_to(course.root) else path.as_posix()
        for path in changed
    ]
    relative_stale = [
        path.relative_to(course.root).as_posix() if path.is_relative_to(course.root) else path.as_posix()
        for path in stale
    ]

    if check:
        if relative_changed or relative_stale:
            print("Virhe: generoitu JSON on vanhentunut.", file=sys.stderr)
            for item in relative_changed:
                print(f"  - päivitettävä: {item}", file=sys.stderr)
            for item in relative_stale:
                print(f"  - poistettava: {item}", file=sys.stderr)
            print("Aja: py -3 tyokalut/build_course_json.py --course <kurssi>", file=sys.stderr)
            return 1
        print("Generoitu JSON on ajan tasalla.")
        return 0

    if dry_run:
        if relative_changed or relative_stale:
            print(f"DRY RUN – päivitettäisiin {len(relative_changed)} tiedostoa:")
            for item in relative_changed:
                print(f"  - {item}")
            if relative_stale:
                print(f"DRY RUN – poistettaisiin {len(relative_stale)} vanhentunutta tiedostoa:")
                for item in relative_stale:
                    print(f"  - {item}")
        else:
            print("DRY RUN – ei muutoksia.")
        return 0

    if not relative_changed and not relative_stale:
        print("Ei muutoksia.")
        return 0

    if relative_changed:
        print(f"Kirjoitettu {len(relative_changed)} tiedostoa:")
        for item in relative_changed:
            print(f"  - {item}")
    if relative_stale:
        print(f"Poistettu {len(relative_stale)} vanhentunutta tiedostoa:")
        for item in relative_stale:
            print(f"  - {item}")
    return 0


def run(args: argparse.Namespace) -> int:
    """Suorita JSONin rakentaminen."""
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    course = load_course(root, args.course_id)
    version = schema_version(root)
    report = Report()

    registry = load_registry(course, report)
    modules = load_modules_metadata(course.metadata, course, report)
    if not modules:
        print_report(course, report, {}, {}, [], [], args.check, args.dry_run)
        return 1

    grouped = load_drafts(course, modules, registry, report)
    check_language_parity(grouped, course, report)
    lessons_by_module = build_lessons_by_module(grouped, modules, course, report)
    outputs, report_data = build_outputs(
        course,
        modules,
        grouped,
        lessons_by_module,
        version,
        report,
    )

    content_dir = course.prod_dir / CONTENT_DIR
    stale = find_stale(content_dir, outputs, course.languages) if outputs else []
    changed = compute_changes(outputs, stale) if outputs else []

    if outputs and not args.check and not args.dry_run:
        for path in changed:
            write_text_atomic(path, outputs[path])
        for path in stale:
            path.unlink()

    return print_report(
        course,
        report,
        outputs,
        report_data,
        changed,
        stale,
        args.check,
        args.dry_run,
    )


def main(argv: list[str] | None = None) -> int:
    """Komentorivin pääohjelma."""
    try:
        args = parse_args(argv)
        return run(args)
    except ValueError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
