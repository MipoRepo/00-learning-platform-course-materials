#!/usr/bin/env python3
"""Validoi kurssin Markdown-luonnokset tai rakennetun app-JSONin.

Työkalulla on kaksi tilaa:

- ``--drafts`` validoi ``docs/kurssit/<id>/luonnos/``-kansion Markdownit.
- ilman ``--drafts``-lippua työkalu validoi ``sisalto/course.json``-manifestin
  ja kielikohtaiset oppituntitiedostot.

Työkalu ei muokkaa tiedostoja. Se tulostaa löydökset vakavuusluokissa ja
palauttaa ei-nolla-vientikoodin, jos estäviä tai virheellisiä löydöksiä on.

Käyttö:
    py -3 tyokalut/validate_course.py --course fast-english-b1-c2 --drafts
    py -3 tyokalut/validate_course.py --course fast-english-b1-c2
    py -3 tyokalut/validate_course.py --course fast-english-b1-c2 --drafts --strict
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# PyYAML tulee MkDocs Materialin mukana, mutta tarkistetaan se erikseen.
try:
    import yaml
except ImportError:  # pragma: no cover - ympäristövirhe
    yaml = None  # type: ignore[assignment]

# jsonschema on valinnainen: sitä käytetään vain, jos skeemat ovat olemassa.
try:
    import jsonschema
except ImportError:  # pragma: no cover - ympäristövirhe
    jsonschema = None  # type: ignore[assignment]


TOOL_VERSION = "1.0"

COURSES_DIR = Path("tuotanto") / "kurssit"
PUBLIC_COURSES_DIR = Path("docs") / "kurssit"
CONTENT_DIR = Path("sisalto")
SCHEMA_DIR = Path("skeemat")

ALLOWED_BLOCKS = {"heading", "paragraph", "table", "callout"}
ALLOWED_CALLOUTS = {"note", "warning", "tip"}
DRAFT_STATUSES = {"luonnos", "tarkistettu", "hyväksytty"}
COURSE_STATUSES = {"luonnos", "tarkistettu", "hyväksytty", "viety", "julkaistu"}

SEVERITIES = ("esto", "virhe", "varoitus", "huomio")
SEVERITY_LABELS = {
    "esto": "ESTO",
    "virhe": "VIRHE",
    "varoitus": "VAROITUS",
    "huomio": "HUOMIO",
}

COURSE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
SOURCE_ITEM_RE = re.compile(r"^SRC-\d{4,}(#[A-Za-z0-9_.:-]+)?$")
SOURCE_REF_RE = re.compile(r"\bSRC-(\d{4,})(?:#[A-Za-z0-9_.:-]+)?\b")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")

# Hyväksyntä on ihmisen päätös. Commit-tiivisteen pitää olla gitin
# lyhyt tai täysi SHA, ja automaation nimet hylätään hyväksyjänä.
APPROVAL_STATUSES = {"hyväksytty", "viety", "julkaistu"}
COMMIT_RE = re.compile(r"^[0-9a-f]{7,40}$")
AUTOMATION_RE = re.compile(
    r"(?i)(?:\b(?:bot|claude|copilot|chatgpt|openai|anthropic|codex|gemini|automation)\b"
    r"|github-actions)"
)
CO_AUTHOR_RE = re.compile(r"(?im)^\s*co-authored-by:\s*(.+)$")
LIST_RE = re.compile(r"^([-*+]|\d+[.)])\s+")
TABLE_SEPARATOR_RE = re.compile(r"^:?-{3,}:?$")
ADMONITION_RE = re.compile(r"^!!!\s+([A-Za-z_-]+)(?:\s+(.*))?$")
HTML_RE = re.compile(r"^<[/!]?[A-Za-z]")
INLINE_HTML_RE = re.compile(
    r"</?(?:b|i|em|strong|span|div|p|br|a|img|script|style|table|tr|td|th|ul|ol|li|h[1-6])\b[^>]*>",
    re.IGNORECASE,
)
HORIZONTAL_RULE_RE = re.compile(r"^([-*_]\s*){3,}$")
MODULE_ROW_RE = re.compile(r"^\s*\|\s*`([a-z0-9][a-z0-9-]*)`\s*\|")
MODULE_FALLBACK_RE = re.compile(r"^\s*\|\s*`(\d{2}-[a-z][a-z0-9-]*)`\s*\|")

LOOPBACK_RE = re.compile(r"\b127\.0\.0\.1\b")
ABSOLUTE_PATH_RE = re.compile(r"(?:^|[\s(\"'`=])([A-Za-z]:[\\/]|/Users/|/home/)")
SECRET_RE = re.compile(
    r"(?i)\b(api[_-]?key|secret|password|token)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}"
)


@dataclass(frozen=True)
class Finding:
    """Yksi validoinnin löydös."""

    severity: str
    rule: str
    message: str
    path: str = ""
    line: int | None = None

    def format(self) -> str:
        """Muodosta tulostettava rivi."""
        location = self.path
        if self.line is not None:
            location = f"{location}:{self.line}" if location else f"rivi {self.line}"
        prefix = f"[{SEVERITY_LABELS[self.severity]}]"
        if location:
            return f"  {prefix} {location} – {self.rule}: {self.message}"
        return f"  {prefix} {self.rule}: {self.message}"


@dataclass
class Report:
    """Kerää löydökset ja laskee yhteenvedon."""

    findings: list[Finding] = field(default_factory=list)

    def add(
        self,
        severity: str,
        rule: str,
        message: str,
        path: str | Path | None = None,
        line: int | None = None,
    ) -> None:
        """Lisää löydös."""
        if severity not in SEVERITIES:
            raise ValueError(f"Tuntematon vakavuusluokka: {severity!r}")
        if isinstance(path, Path):
            path = path.as_posix()
        self.findings.append(
            Finding(
                severity=severity,
                rule=rule,
                message=message,
                path=path or "",
                line=line,
            )
        )

    def count(self, severity: str) -> int:
        """Laske tietyn vakavuuden löydökset."""
        return sum(1 for finding in self.findings if finding.severity == severity)

    def failed(self, strict: bool) -> bool:
        """Onko validointi epäonnistunut."""
        if self.count("esto") or self.count("virhe"):
            return True
        return strict and self.count("varoitus") > 0

    def sorted_findings(self) -> list[Finding]:
        """Järjestä löydökset vakavuuden, polun ja rivin mukaan."""
        order = {severity: index for index, severity in enumerate(SEVERITIES)}
        return sorted(
            self.findings,
            key=lambda item: (
                order[item.severity],
                item.path,
                item.line if item.line is not None else 0,
                item.rule,
            ),
        )


@dataclass
class Course:
    """Validoinnissa tarvittavat kurssin perustiedot."""

    course_id: str
    root: Path
    prod_dir: Path
    docs_dir: Path
    metadata: dict
    languages: list[str]
    default_language: str


@dataclass
class Draft:
    """Yhden Markdown-luonnoksen validoitu tiedosto."""

    path: Path
    rel_path: str
    lesson_id: str
    language: str
    status: str
    source_ids: set[str]
    inline_sources: set[str]
    signature: list[tuple]


# --- YLEISET APUTOIMINNOT ---


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Validoi kurssin luonnokset tai rakennetun app-JSONin.",
    )
    parser.add_argument(
        "--course",
        required=True,
        dest="course_id",
        help="Kurssin tunnus, esim. fast-english-b1-c2",
    )
    parser.add_argument(
        "--drafts",
        action="store_true",
        help="Validoi Markdown-luonnokset JSONin sijaan",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Käsittele myös varoitukset virheinä",
    )
    parser.add_argument(
        "--require-approved",
        action="store_true",
        dest="require_approved",
        help="Vaadi, että kurssi ja sivut ovat hyväksytty-tilassa",
    )
    parser.add_argument(
        "--approval-history",
        action="store_true",
        dest="approval_history",
        help="Tarkista approved_commit git-historiasta ja ihmisen tekemänä",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Repon juurikansio (oletus: skriptin yläkansio)",
    )
    return parser.parse_args(argv)


def relative(root: Path, path: Path) -> str:
    """Palauta polku repo-suhteisena, jos mahdollista."""
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except (OSError, ValueError):
        return path.name


def is_within(path: Path, parent: Path) -> bool:
    """Onko polku parent-kansion sisällä."""
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except (OSError, ValueError):
        return False


def read_json_file(path: Path) -> Any:
    """Lue JSON ja anna selkeä virhe."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Tiedostoa ei löytynyt: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Virheellinen JSON tiedostossa {path}: {exc}") from exc
    except OSError as exc:
        raise ValueError(f"Tiedostoa ei voitu lukea: {path} ({exc})") from exc


def safe_read_json(path: Path, rel_path: str, report: Report) -> Any | None:
    """Lue JSON ja kirjaa virhe löydöksenä."""
    try:
        return read_json_file(path)
    except ValueError as exc:
        report.add("virhe", "json", str(exc), rel_path)
        return None


def non_empty_text(value: object) -> str | None:
    """Palauta siistitty teksti tai None."""
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def positive_int(value: object) -> int | None:
    """Palauta positiivinen kokonaisluku tai None."""
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value if value > 0 else None


# --- FRONT MATTER JA MARKDOWN ---


def split_front_matter(text: str) -> tuple[str | None, list[str], int]:
    """Jaa tiedosto front matteriin ja runkoon.

    Palauttaa ``(front_matter, body_lines, body_start_line)``. Jos front
    matteria ei ole tai se ei sulkeudu, ensimmäinen arvo on ``None``.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, lines, 1
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "\n".join(lines[1:index]), lines[index + 1 :], index + 2
    return None, lines, 1


def parse_front_matter(
    front_text: str,
    rel_path: str,
    report: Report,
) -> dict | None:
    """Lue YAML-front matter turvallisesti."""
    if yaml is None:
        raise ValueError("PyYAML puuttuu. Asenna se: pip install PyYAML")
    try:
        data = yaml.safe_load(front_text)
    except yaml.YAMLError as exc:
        report.add("esto", "front matter", f"Front matter ei ole kelvollista YAMLia: {exc}", rel_path)
        return None
    if not isinstance(data, dict):
        report.add("esto", "front matter", "Front matterin pitää olla YAML-objekti.", rel_path)
        return None
    return data


def front_key_line(front_text: str, key: str) -> int:
    """Etsi front matterin kentän rivinumero."""
    for number, line in enumerate(front_text.splitlines(), start=2):
        if re.match(rf"^{re.escape(key)}\s*:", line):
            return number
    return 1


def scan_security(rel_path: str, text: str, report: Report) -> None:
    """Etsi kielletyt polut, loopback-osoitteet ja salaisuudet."""
    checks = (
        (
            LOOPBACK_RE,
            "Loopback-osoite 127.0.0.1 on kielletty. Käytä tarvittaessa localhostia.",
        ),
        (
            ABSOLUTE_PATH_RE,
            "Absoluuttinen paikallinen tiedostopolku on kielletty.",
        ),
        (
            SECRET_RE,
            "Mahdollinen salaisuus, API-avain tai token tiedostossa.",
        ),
    )
    for pattern, message in checks:
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            report.add("esto", "tietoturva", message, rel_path, line)


def split_table_row(line: str) -> list[str]:
    """Jaa Markdown-taulukon rivi soluiksi."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", text)]


def is_block_start(stripped: str) -> bool:
    """Alkaako rivi uuden lohkon."""
    return bool(
        stripped.startswith(("|", "!!!", "#", "```", "~~~", ">", "!["))
        or LIST_RE.match(stripped)
        or HTML_RE.match(stripped)
        or HORIZONTAL_RULE_RE.match(stripped)
    )


def scan_blocks(
    body_lines: list[tuple[int, str]],
    rel_path: str,
    report: Report,
) -> list[tuple]:
    """Tarkista sallitut lohkot ja palauta rakenneallekirjoitus."""
    signature: list[tuple] = []
    index = 0
    block_count = 0

    while index < len(body_lines):
        line_number, raw_line = body_lines[index]
        stripped = raw_line.strip()

        if not stripped:
            index += 1
            continue

        # Koodilohko on kielletty, mutta ohita sen sisältö siististi.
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
            if level == 1:
                report.add("virhe", "otsikko", "H1-otsikko ei ole sallittu; otsikko tulee front matterista.", rel_path, line_number)
            elif level > 3:
                report.add("virhe", "otsikko", f"H{level}-otsikko ei ole sallittu; käytä H2- tai H3-otsikkoa.", rel_path, line_number)
            if not text:
                report.add("virhe", "otsikko", "Otsikko on tyhjä.", rel_path, line_number)
            if INLINE_HTML_RE.search(text):
                report.add("virhe", "lohko", "Raaka HTML ei ole tuettu.", rel_path, line_number)
            signature.append(("heading", level))
            block_count += 1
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

            # Calloutin runko on sisennetty seuraavilla riveillä.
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

            non_empty = [(number, line) for number, line in body if line.strip()]
            if not non_empty:
                report.add("virhe", "callout", "Callout on tyhjä.", rel_path, line_number)
            for number, line in non_empty:
                inner = line.strip()
                if LIST_RE.match(inner):
                    report.add("virhe", "callout", "Lista ei ole sallittu calloutin sisällössä.", rel_path, number)
                if inner.startswith("!!!"):
                    report.add("virhe", "callout", "Sisäkkäinen callout ei ole sallittu.", rel_path, number)
            signature.append(("callout", variant))
            block_count += 1
            continue

        if stripped.startswith("|"):
            table_lines: list[tuple[int, str]] = []
            while index < len(body_lines):
                next_number, next_line = body_lines[index]
                if not next_line.strip().startswith("|"):
                    break
                table_lines.append((next_number, next_line))
                index += 1
            signature.append(validate_markdown_table(table_lines, rel_path, report))
            block_count += 1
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

        if HTML_RE.match(stripped):
            report.add("virhe", "lohko", "Raaka HTML ei ole tuettu.", rel_path, line_number)
            index += 1
            continue

        if HORIZONTAL_RULE_RE.match(stripped):
            report.add("varoitus", "lohko", "Vaakaviiva ei ole tuettu sisältölohko.", rel_path, line_number)
            index += 1
            continue

        # Kappale: kerää peräkkäiset ei-tyhjät rivit yhdeksi lohkoksi.
        if "![" in raw_line:
            report.add("virhe", "lohko", "Kuva ei ole tuettu MVP:ssä.", rel_path, line_number)
        if INLINE_HTML_RE.search(raw_line):
            report.add("virhe", "lohko", "Raaka HTML ei ole tuettu.", rel_path, line_number)
        index += 1
        while index < len(body_lines):
            next_number, next_line = body_lines[index]
            next_stripped = next_line.strip()
            if not next_stripped or is_block_start(next_stripped):
                break
            if "![" in next_line:
                report.add("virhe", "lohko", "Kuva ei ole tuettu MVP:ssä.", rel_path, next_number)
            if INLINE_HTML_RE.search(next_line):
                report.add("virhe", "lohko", "Raaka HTML ei ole tuettu.", rel_path, next_number)
            index += 1
        signature.append(("paragraph",))
        block_count += 1

    if block_count == 0:
        report.add("virhe", "rakenne", "Oppitunnissa ei ole yhtään sisältölohkoa.", rel_path)
    return signature


def validate_markdown_table(
    table_lines: list[tuple[int, str]],
    rel_path: str,
    report: Report,
) -> tuple:
    """Tarkista Markdown-taulukon rakenne."""
    if len(table_lines) < 2:
        report.add("virhe", "taulukko", "Taulukossa pitää olla otsikkorivi ja erotinrivi.", rel_path, table_lines[0][0] if table_lines else None)
        return ("table", 0, 0)

    start_line = table_lines[0][0]
    header = split_table_row(table_lines[0][1])
    separator = split_table_row(table_lines[1][1])
    width = len(header)

    if not header or any(not cell for cell in header):
        report.add("virhe", "taulukko", "Taulukon otsikkosolu ei saa olla tyhjä.", rel_path, start_line)
    if len(separator) != width:
        report.add("virhe", "taulukko", "Taulukon erotinrivin sarakemäärä ei vastaa otsikkoa.", rel_path, table_lines[1][0])
    for cell in separator:
        if not TABLE_SEPARATOR_RE.match(cell):
            report.add("virhe", "taulukko", f"Virheellinen taulukon erotinsolu: {cell!r}.", rel_path, table_lines[1][0])
            break

    data_rows = 0
    for number, line in table_lines[2:]:
        cells = split_table_row(line)
        if len(cells) != width:
            report.add("virhe", "taulukko", f"Taulukon rivillä on {len(cells)} solua, odotettiin {width}.", rel_path, number)
        data_rows += 1

    if data_rows == 0:
        report.add("varoitus", "taulukko", "Taulukossa ei ole yhtään datariviä.", rel_path, start_line)

    return ("table", width, data_rows)


# --- KURSSIN LATAAIMINEN ---


def metadata_languages(metadata: dict) -> list[str]:
    """Lue kurssin kielet metadataista."""
    raw = metadata.get("languages")
    if raw is None:
        language = metadata.get("language")
        raw = [language] if isinstance(language, str) and language.strip() else []
    if not isinstance(raw, list):
        return []
    result: list[str] = []
    for item in raw:
        if isinstance(item, str) and item.strip() and item.strip() not in result:
            result.append(item.strip())
    return result


def load_course(root: Path, course_id: str) -> Course:
    """Lue kurssin metadata ja tarkista kansion nimi."""
    if not COURSE_ID_RE.match(course_id):
        raise ValueError(f"Virheellinen kurssitunnus: {course_id!r}")

    prod_dir = root / COURSES_DIR / course_id
    docs_dir = root / PUBLIC_COURSES_DIR / course_id
    metadata_path = prod_dir / "tuotanto.json"
    if not metadata_path.is_file():
        raise ValueError(f"Kurssin metadataa ei löytynyt: {metadata_path}")

    metadata = read_json_file(metadata_path)
    if not isinstance(metadata, dict):
        raise ValueError(f"Tiedoston {metadata_path} juuren pitää olla JSON-objekti.")

    languages = metadata_languages(metadata)
    default_language = metadata.get("default_language")
    if not isinstance(default_language, str) or default_language not in languages:
        default_language = languages[0] if languages else "fi"

    return Course(
        course_id=course_id,
        root=root,
        prod_dir=prod_dir,
        docs_dir=docs_dir,
        metadata=metadata,
        languages=languages or ["fi"],
        default_language=default_language,
    )


def validate_metadata(course: Course, report: Report) -> None:
    """Tarkista kurssin metadata."""
    metadata = course.metadata
    rel_path = relative(course.root, course.prod_dir / "tuotanto.json")

    metadata_id = metadata.get("course_id")
    if metadata_id != course.course_id:
        report.add(
            "virhe",
            "metadata",
            f"Kansion nimi {course.course_id!r} ja course_id {metadata_id!r} eroavat.",
            rel_path,
        )

    title = metadata.get("title")
    if not isinstance(title, str) or not title.strip():
        report.add("virhe", "metadata", "Kenttä 'title' puuttuu tai on tyhjä.", rel_path)

    status = metadata.get("status")
    if not isinstance(status, str) or status not in COURSE_STATUSES:
        allowed = ", ".join(sorted(COURSE_STATUSES))
        report.add(
            "virhe",
            "metadata",
            f"Tuntematon kurssin tila {status!r} (sallitut: {allowed}).",
            rel_path,
        )

    raw_languages = metadata.get("languages")
    if raw_languages is not None and not isinstance(raw_languages, list):
        report.add("virhe", "metadata", "Kentän 'languages' pitää olla lista.", rel_path)
    if not course.languages:
        report.add("virhe", "metadata", "Kurssilla pitää olla vähintään yksi kieli.", rel_path)

    raw_default = metadata.get("default_language")
    if raw_default is not None and raw_default not in course.languages:
        report.add(
            "virhe",
            "metadata",
            f"Oletuskieli {raw_default!r} ei ole kielilistassa.",
            rel_path,
        )


def load_registry(course: Course, report: Report) -> set[str]:
    """Lue lähderekisteri ja palauta source_id-tunnukset."""
    configured = course.metadata.get("source_registry")
    relative_path = configured if non_empty_text(configured) else "lahteet/lahderekisteri.json"
    registry_path = course.prod_dir / relative_path

    if not is_within(registry_path, course.prod_dir):
        report.add(
            "esto",
            "rekisteri",
            "Kenttä 'source_registry' osoittaa kurssikansion ulkopuolelle.",
            relative(course.root, course.prod_dir / "tuotanto.json"),
        )
        registry_path = course.prod_dir / "lahteet" / "lahderekisteri.json"

    if not registry_path.is_file():
        raise ValueError(f"Lähderekisteriä ei löytynyt: {registry_path}")

    data = read_json_file(registry_path)
    rel_path = relative(course.root, registry_path)
    if not isinstance(data, dict):
        raise ValueError(f"Rekisterin {registry_path} juuren pitää olla JSON-objekti.")

    if data.get("course_id") != course.course_id:
        report.add(
            "virhe",
            "rekisteri",
            f"Rekisterin course_id on {data.get('course_id')!r}, odotettiin {course.course_id!r}.",
            rel_path,
        )

    sources = data.get("sources")
    if not isinstance(sources, list):
        report.add("virhe", "rekisteri", "Kentän 'sources' pitää olla lista.", rel_path)
        return set()

    source_ids: set[str] = set()
    for index, source in enumerate(sources, start=1):
        if not isinstance(source, dict):
            report.add("virhe", "rekisteri", f"Lähde {index} ei ole JSON-objekti.", rel_path)
            continue
        source_id = source.get("source_id")
        if not isinstance(source_id, str) or not source_id.strip():
            report.add("virhe", "rekisteri", f"Lähteeltä {index} puuttuu source_id.", rel_path)
            continue
        source_id = source_id.strip()
        if source_id in source_ids:
            report.add("virhe", "rekisteri", f"Lähdetunnus {source_id} toistuu rekisterissä.", rel_path)
        source_ids.add(source_id)

    return source_ids


def load_plan_modules(course: Course, report: Report) -> set[str]:
    """Lue moduulitunnukset kurssin suunnitelmasta."""
    plan_path = course.docs_dir / "suunnitelma.md"
    rel_path = relative(course.root, plan_path)
    if not plan_path.is_file():
        raise ValueError(f"Kurssin suunnitelmaa ei löytynyt: {plan_path}")

    try:
        text = plan_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"Suunnitelmaa ei voitu lukea: {plan_path} ({exc})") from exc

    modules: list[str] = []
    in_section = False
    for line in text.splitlines():
        if re.match(r"^##\s+Moduulit", line, re.IGNORECASE):
            in_section = True
            continue
        if in_section and re.match(r"^##\s+", line):
            break
        if not in_section:
            continue
        match = MODULE_ROW_RE.match(line)
        if match:
            modules.append(match.group(1))

    if not modules:
        # Varayritys: etsi moduulimaisia tunnuksia mistä tahansa taulukosta.
        for line in text.splitlines():
            match = MODULE_FALLBACK_RE.match(line)
            if match:
                modules.append(match.group(1))

    if not modules:
        report.add(
            "huomio",
            "suunnitelma",
            "Suunnitelmasta ei löytynyt moduulitunnuksia. Tarkista 'Moduulit ja oppitunnit' -taulukko.",
            rel_path,
        )

    seen: set[str] = set()
    result: set[str] = set()
    for module_id in modules:
        if module_id in seen:
            report.add("virhe", "suunnitelma", f"Moduulitunnus {module_id} toistuu suunnitelmassa.", rel_path)
            continue
        seen.add(module_id)
        result.add(module_id)
    return result


# --- LUONNOSTEN VALIDOINTI ---


def collect_draft_paths(course: Course, report: Report) -> list[tuple[Path, str]]:
    """Kerää luonnostiedostot ja niiden odotettu kieli."""
    luonnos_dir = course.docs_dir / "luonnos"
    if not luonnos_dir.is_dir():
        raise ValueError(f"Luonnoskansiota ei löytynyt: {luonnos_dir}")

    paths: list[tuple[Path, str]] = []
    for path in sorted(luonnos_dir.glob("*.md")):
        if path.name == "index.md":
            continue
        paths.append((path, course.default_language))

    for directory in sorted(item for item in luonnos_dir.iterdir() if item.is_dir()):
        if directory.name.startswith("."):
            continue
        if directory.name not in course.languages:
            report.add(
                "virhe",
                "kielikansio",
                f"Tuntematon kielikansio {directory.name!r}.",
                relative(course.root, directory),
            )
            continue
        for path in sorted(directory.glob("*.md")):
            if path.name == "index.md":
                continue
            paths.append((path, directory.name))
        for child in directory.iterdir():
            if child.is_dir():
                report.add(
                    "virhe",
                    "kielikansio",
                    f"Kielikansion {directory.name!r} alla ei saa olla alikansioita.",
                    relative(course.root, child),
                )

    return paths


def validate_front_matter(
    data: dict,
    front_text: str,
    path: Path,
    expected_language: str,
    course: Course,
    registry: set[str],
    modules: set[str],
    rel_path: str,
    report: Report,
) -> tuple[str | None, str, str, set[str]]:
    """Tarkista front matter ja palauta tunniste, kieli, tila ja lähteet."""
    required = ("id", "title", "module", "language", "status", "sources")
    for key in required:
        if key not in data:
            report.add(
                "virhe",
                "front matter",
                f"Pakollinen kenttä {key!r} puuttuu.",
                rel_path,
                front_key_line(front_text, key),
            )

    lesson_id: str | None = None
    raw_id = data.get("id")
    if raw_id is None:
        pass
    elif not isinstance(raw_id, str) or not raw_id.strip():
        report.add("virhe", "front matter", "Kentän 'id' pitää olla ei-tyhjä teksti.", rel_path, front_key_line(front_text, "id"))
    else:
        lesson_id = raw_id.strip()
        if not COURSE_ID_RE.match(lesson_id):
            report.add(
                "virhe",
                "tunniste",
                f"Oppituntitunnus {lesson_id!r} ei ole pienellä kirjoitettu ja väliviivallinen.",
                rel_path,
                front_key_line(front_text, "id"),
            )
        if lesson_id != path.stem:
            report.add(
                "virhe",
                "tunniste",
                f"Tiedostonimi {path.stem!r} ja id {lesson_id!r} eroavat.",
                rel_path,
                front_key_line(front_text, "id"),
            )

    title = data.get("title")
    if title is not None and (not isinstance(title, str) or not title.strip()):
        report.add("virhe", "front matter", "Kenttä 'title' ei saa olla tyhjä.", rel_path, front_key_line(front_text, "title"))

    module = data.get("module")
    if module is not None:
        if not isinstance(module, str) or not module.strip():
            report.add("virhe", "front matter", "Kentän 'module' pitää olla ei-tyhjä teksti.", rel_path, front_key_line(front_text, "module"))
        elif modules and module.strip() not in modules:
            report.add(
                "virhe",
                "moduuli",
                f"Moduulia {module.strip()!r} ei löytynyt suunnitelmasta.",
                rel_path,
                front_key_line(front_text, "module"),
            )
        elif not modules:
            report.add(
                "virhe",
                "moduuli",
                "Moduulia ei voi tarkistaa, koska suunnitelmassa ei ole moduulitunnuksia.",
                rel_path,
                front_key_line(front_text, "module"),
            )

    language = data.get("language")
    if language is not None:
        if not isinstance(language, str) or not language.strip():
            report.add("virhe", "front matter", "Kentän 'language' pitää olla ei-tyhjä teksti.", rel_path, front_key_line(front_text, "language"))
        elif language.strip() not in course.languages:
            report.add(
                "virhe",
                "kieli",
                f"Kieli {language.strip()!r} ei ole kurssin kielilistassa.",
                rel_path,
                front_key_line(front_text, "language"),
            )
        elif language.strip() != expected_language:
            report.add(
                "virhe",
                "polku",
                f"Tiedosto on kielen {expected_language!r} kansiossa, mutta front matterissa on {language.strip()!r}.",
                rel_path,
                front_key_line(front_text, "language"),
            )

    status = data.get("status")
    if status is not None:
        if not isinstance(status, str) or status not in DRAFT_STATUSES:
            report.add(
                "virhe",
                "tila",
                f"Tuntematon luonnoksen tila {status!r}; sallitut: luonnos, tarkistettu, hyväksytty.",
                rel_path,
                front_key_line(front_text, "status"),
            )

    source_ids: set[str] = set()
    raw_sources = data.get("sources")
    if raw_sources is not None:
        if not isinstance(raw_sources, list):
            report.add("virhe", "lähteet", "Kentän 'sources' pitää olla lista.", rel_path, front_key_line(front_text, "sources"))
        elif not raw_sources:
            report.add("virhe", "lähteet", "Kenttä 'sources' ei saa olla tyhjä.", rel_path, front_key_line(front_text, "sources"))
        else:
            for item in raw_sources:
                if not isinstance(item, str) or not SOURCE_ITEM_RE.match(item.strip()):
                    report.add(
                        "virhe",
                        "lähteet",
                        f"Lähdeviite {item!r} ei ole muotoa SRC-0001 tai SRC-0001#p12.",
                        rel_path,
                        front_key_line(front_text, "sources"),
                    )
                    continue
                source_id = item.strip().split("#", 1)[0]
                source_ids.add(source_id)
                if source_id not in registry:
                    report.add(
                        "virhe",
                        "lähteet",
                        f"Lähdettä {source_id} ei löytynyt lähderekisteristä.",
                        rel_path,
                        front_key_line(front_text, "sources"),
                    )

    return lesson_id, str(language).strip() if isinstance(language, str) else expected_language, str(status), source_ids


def scan_inline_sources(
    body_lines: list[tuple[int, str]],
    registry: set[str],
    rel_path: str,
    report: Report,
) -> set[str]:
    """Tarkista rungon SRC-viittaukset."""
    found: set[str] = set()
    for line_number, line in body_lines:
        for match in SOURCE_REF_RE.finditer(line):
            source_id = f"SRC-{match.group(1)}"
            found.add(source_id)
            if source_id not in registry:
                report.add(
                    "virhe",
                    "lähteet",
                    f"Rungon lähdeviite {source_id} ei löydy lähderekisteristä.",
                    rel_path,
                    line_number,
                )
    return found


def validate_draft(
    course: Course,
    path: Path,
    expected_language: str,
    registry: set[str],
    modules: set[str],
    report: Report,
) -> Draft | None:
    """Validoi yksi Markdown-luonnos."""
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

    lesson_id, language, status, source_ids = validate_front_matter(
        data,
        front_text,
        path,
        expected_language,
        course,
        registry,
        modules,
        rel_path,
        report,
    )

    numbered_body = [(body_start + index, line) for index, line in enumerate(body_lines)]
    signature = scan_blocks(numbered_body, rel_path, report)
    inline_sources = scan_inline_sources(numbered_body, registry, rel_path, report)

    body_text = "\n".join(line for _, line in numbered_body)
    if not inline_sources and "(AI, vaatii tarkistuksen)" not in body_text:
        report.add(
            "varoitus",
            "lähteet",
            "Runko ei sisällä lähdeviitteitä eikä AI-merkintöjä.",
            rel_path,
            body_start,
        )

    if lesson_id is None:
        return None

    return Draft(
        path=path,
        rel_path=rel_path,
        lesson_id=lesson_id,
        language=language,
        status=status,
        source_ids=source_ids,
        inline_sources=inline_sources,
        signature=signature,
    )


def check_draft_approval(drafts: list[Draft], report: Report) -> None:
    """Vaadi, että jokainen luonnos on hyväksytty."""
    for draft in drafts:
        if draft.status != "hyväksytty":
            report.add(
                "esto",
                "hyväksyntä",
                f"Luonnos on tilassa {draft.status!r}, mutta --require-approved vaatii tilan 'hyväksytty'.",
                draft.rel_path,
            )


def compare_drafts(reference: Draft, other: Draft, report: Report) -> None:
    """Vertaa kahden kieliversion rakennetta."""
    for index in range(max(len(reference.signature), len(other.signature))):
        left = reference.signature[index] if index < len(reference.signature) else None
        right = other.signature[index] if index < len(other.signature) else None
        if left != right:
            report.add(
                "virhe",
                "kieliversio",
                f"Lohko {index + 1} eroaa: {reference.language}={left!r}, {other.language}={right!r}.",
                other.rel_path,
            )
            break

    if reference.source_ids != other.source_ids:
        report.add(
            "virhe",
            "kieliversio",
            "Front matterin lähdeluettelo eroaa kieliversioiden välillä.",
            other.rel_path,
        )

    if len(reference.inline_sources) != len(other.inline_sources):
        report.add(
            "varoitus",
            "kieliversio",
            "Rungon lähdeviitteiden määrä eroaa kieliversioiden välillä.",
            other.rel_path,
        )


def check_draft_parity(course: Course, drafts: list[Draft], report: Report) -> None:
    """Tarkista tunnisteiden yksilöllisyys ja kieliversioiden vastaavuus."""
    by_language: dict[str, dict[str, Draft]] = {
        language: {} for language in course.languages
    }
    for draft in drafts:
        bucket = by_language.setdefault(draft.language, {})
        if draft.lesson_id in bucket:
            report.add(
                "virhe",
                "tunniste",
                f"Oppituntitunnus {draft.lesson_id!r} toistuu kielessä {draft.language!r}.",
                draft.rel_path,
            )
            continue
        bucket[draft.lesson_id] = draft

    if len(course.languages) < 2:
        return

    all_ids = sorted(
        {lesson_id for bucket in by_language.values() for lesson_id in bucket}
    )
    for lesson_id in all_ids:
        present = {
            language: by_language[language][lesson_id]
            for language in course.languages
            if lesson_id in by_language.get(language, {})
        }
        missing = [language for language in course.languages if language not in present]
        if missing and present:
            first = present[sorted(present)[0]]
            report.add(
                "virhe",
                "kieliversio",
                f"Kieliversio puuttuu: {', '.join(missing)} (oppitunti {lesson_id}).",
                first.rel_path,
            )
        if len(present) < 2:
            continue

        reference_language = (
            course.default_language
            if course.default_language in present
            else sorted(present)[0]
        )
        reference = present[reference_language]
        for language, draft in sorted(present.items()):
            if language != reference_language:
                compare_drafts(reference, draft, report)


# --- JSON-VALIDOINTI ---


def require_text_field(
    data: dict,
    key: str,
    rel_path: str,
    report: Report,
    rule: str = "json",
) -> str | None:
    """Vaadi ei-tyhjä tekstikenttä."""
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        report.add("virhe", rule, f"Kenttä {key!r} puuttuu tai ei ole teksti.", rel_path)
        return None
    return value.strip()


def require_positive_int(
    data: dict,
    key: str,
    rel_path: str,
    report: Report,
    rule: str = "json",
) -> int | None:
    """Vaadi positiivinen kokonaisluku."""
    value = data.get(key)
    parsed = positive_int(value)
    if parsed is None:
        report.add("virhe", rule, f"Kentän {key!r} pitää olla positiivinen kokonaisluku.", rel_path)
        return None
    return parsed


def validate_language_dict(
    data: dict,
    key: str,
    languages: list[str],
    rel_path: str,
    report: Report,
    rule: str = "json",
) -> None:
    """Vaadi, että sanakirja kattaa kaikki kurssin kielet."""
    value = data.get(key)
    if not isinstance(value, dict):
        report.add("virhe", rule, f"Kentän {key!r} pitää olla JSON-objekti.", rel_path)
        return
    for language in languages:
        text = value.get(language)
        if not isinstance(text, str) or not text.strip():
            report.add(
                "virhe",
                rule,
                f"Kentästä {key!r} puuttuu kielen {language!r} teksti.",
                rel_path,
            )
    for language in value:
        if language not in languages:
            report.add(
                "varoitus",
                rule,
                f"Kentässä {key!r} on tuntematon kieli {language!r}.",
                rel_path,
            )


def validate_json_blocks(
    blocks: object,
    rel_path: str,
    report: Report,
) -> list[tuple]:
    """Tarkista JSON-sisältölohkot ja palauta rakenneallekirjoitus."""
    if not isinstance(blocks, list) or not blocks:
        report.add("virhe", "lohko", "Kentän 'blocks' pitää olla ei-tyhjä lista.", rel_path)
        return []

    signature: list[tuple] = []
    seen_ids: set[str] = set()

    for index, block in enumerate(blocks, start=1):
        if not isinstance(block, dict):
            report.add("virhe", "lohko", f"Lohko {index} ei ole JSON-objekti.", rel_path)
            continue

        block_id = block.get("id")
        if not isinstance(block_id, str) or not block_id.strip():
            report.add("virhe", "lohko", f"Lohkolta {index} puuttuu 'id'.", rel_path)
        elif block_id.strip() in seen_ids:
            report.add("virhe", "lohko", f"Lohkon id {block_id!r} toistuu oppitunnissa.", rel_path)
        else:
            seen_ids.add(block_id.strip())

        block_type = block.get("type")
        if not isinstance(block_type, str) or block_type not in ALLOWED_BLOCKS:
            report.add(
                "virhe",
                "lohko",
                f"Lohkon {index} tyyppi {block_type!r} ei ole sallittu.",
                rel_path,
            )
            continue

        text = block.get("text")
        if block_type in {"heading", "paragraph", "callout"}:
            if not isinstance(text, str) or not text.strip():
                report.add(
                    "virhe",
                    "lohko",
                    f"Lohkon {index} tyyppi {block_type!r} vaatii ei-tyhjän 'text'-kentän.",
                    rel_path,
                )

        if block_type == "heading":
            level = block.get("level")
            if level not in (2, 3):
                report.add(
                    "virhe",
                    "lohko",
                    f"Otsikkolohkon {index} 'level' pitää olla 2 tai 3.",
                    rel_path,
                )
            signature.append(("heading", level))
            continue

        if block_type == "paragraph":
            signature.append(("paragraph",))
            continue

        if block_type == "callout":
            variant = block.get("variant")
            if variant is not None and not isinstance(variant, str):
                report.add("virhe", "lohko", f"Calloutin {index} 'variant' pitää olla teksti.", rel_path)
            title = block.get("title")
            if title is not None and not isinstance(title, str):
                report.add("virhe", "lohko", f"Calloutin {index} 'title' pitää olla teksti.", rel_path)
            signature.append(("callout", variant or ""))
            continue

        # Taulukko.
        headers = block.get("headers")
        rows = block.get("rows")
        if not isinstance(headers, list) or not headers:
            report.add("virhe", "lohko", f"Taulukkolohkolta {index} puuttuu 'headers'.", rel_path)
            signature.append(("table", 0, 0))
            continue
        if not all(isinstance(cell, str) and cell.strip() for cell in headers):
            report.add("virhe", "lohko", f"Taulukon {index} otsikkosolu ei saa olla tyhjä.", rel_path)
        if not isinstance(rows, list):
            report.add("virhe", "lohko", f"Taulukkolohkon {index} 'rows' pitää olla lista.", rel_path)
            signature.append(("table", len(headers), 0))
            continue
        if not rows:
            report.add("varoitus", "lohko", f"Taulukossa {index} ei ole yhtään riviä.", rel_path)
        for row_index, row in enumerate(rows, start=1):
            if not isinstance(row, list):
                report.add("virhe", "lohko", f"Taulukon {index} rivi {row_index} ei ole lista.", rel_path)
                continue
            if len(row) != len(headers):
                report.add(
                    "virhe",
                    "lohko",
                    f"Taulukon {index} rivillä {row_index} on {len(row)} solua, odotettiin {len(headers)}.",
                    rel_path,
                )
            if not all(isinstance(cell, str) for cell in row):
                report.add("virhe", "lohko", f"Taulukon {index} rivin {row_index} solujen pitää olla tekstiä.", rel_path)
        signature.append(("table", len(headers), len(rows)))

    return signature


def validate_lesson_detail(
    data: object,
    lesson_id: str,
    language: str,
    rel_path: str,
    report: Report,
) -> list[tuple]:
    """Tarkista yksi kielikohtainen oppituntitiedosto."""
    if not isinstance(data, dict):
        report.add("virhe", "oppitunti", "Oppituntitiedoston juuren pitää olla JSON-objekti.", rel_path)
        return []

    data_lesson_id = require_text_field(data, "lesson_id", rel_path, report, "oppitunti")
    if data_lesson_id is not None and data_lesson_id != lesson_id:
        report.add(
            "virhe",
            "oppitunti",
            f"Tiedoston lesson_id on {data_lesson_id!r}, manifestissa {lesson_id!r}.",
            rel_path,
        )

    data_language = require_text_field(data, "language", rel_path, report, "oppitunti")
    if data_language is not None and data_language != language:
        report.add(
            "virhe",
            "oppitunti",
            f"Tiedoston kieli on {data_language!r}, polun kieli {language!r}.",
            rel_path,
        )

    require_text_field(data, "title", rel_path, report, "oppitunti")
    require_positive_int(data, "estimated_minutes", rel_path, report, "oppitunti")
    return validate_json_blocks(data.get("blocks"), rel_path, report)


def validate_against_schema(
    instance: object,
    schema_path: Path,
    rel_instance: str,
    report: Report,
) -> None:
    """Validoi JSON Schemaa vasten, jos skeema ja kirjasto ovat saatavilla."""
    if not schema_path.is_file():
        return
    if jsonschema is None:
        report.add(
            "huomio",
            "skeema",
            "jsonschema ei ole asennettu; JSON Schema -validointi ohitettiin.",
            rel_instance,
        )
        return

    try:
        schema = read_json_file(schema_path)
    except ValueError as exc:
        report.add("virhe", "skeema", str(exc), relative(schema_path.parent, schema_path))
        return

    try:
        validator_class = jsonschema.validators.validator_for(schema)
        validator_class.check_schema(schema)
        validator = validator_class(schema)
    except jsonschema.exceptions.SchemaError as exc:
        report.add("virhe", "skeema", f"Skeema ei ole kelvollinen: {exc.message}", relative(schema_path.parent, schema_path))
        return

    errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.path))
    for error in errors:
        location = "/".join(str(part) for part in error.path) or "(juuri)"
        report.add("virhe", "skeema", f"{location}: {error.message}", rel_instance)


def validate_json(course: Course, report: Report) -> None:
    """Validoi rakennetun app-JSONin."""
    content_dir = course.prod_dir / CONTENT_DIR
    manifest_path = content_dir / "course.json"
    if not manifest_path.is_file():
        raise ValueError(
            f"Kurssin course.json puuttuu: {manifest_path}. Aja ensin build_course_json.py."
        )

    rel_manifest = relative(course.root, manifest_path)
    manifest = safe_read_json(manifest_path, rel_manifest, report)
    if not isinstance(manifest, dict):
        if manifest is not None:
            report.add("virhe", "manifesti", "course.jsonin juuren pitää olla JSON-objekti.", rel_manifest)
        return

    validate_against_schema(
        manifest,
        course.root / SCHEMA_DIR / "course.schema.json",
        rel_manifest,
        report,
    )

    manifest_id = require_text_field(manifest, "course_id", rel_manifest, report, "manifesti")
    if manifest_id is not None and manifest_id != course.course_id:
        report.add(
            "virhe",
            "manifesti",
            f"course.jsonin course_id on {manifest_id!r}, odotettiin {course.course_id!r}.",
            rel_manifest,
        )

    languages: list[str] = []
    raw_languages = manifest.get("available_languages")
    if not isinstance(raw_languages, list) or not raw_languages:
        report.add("virhe", "manifesti", "Kentän 'available_languages' pitää olla ei-tyhjä lista.", rel_manifest)
    else:
        for item in raw_languages:
            if not isinstance(item, str) or not item.strip():
                report.add("virhe", "manifesti", "Kielten pitää olla ei-tyhjiä tekstejä.", rel_manifest)
            elif item.strip() in languages:
                report.add("virhe", "manifesti", f"Kieli {item.strip()!r} toistuu.", rel_manifest)
            else:
                languages.append(item.strip())
    if not languages:
        languages = list(course.languages)
    declared_languages = set(course.languages)
    if languages and declared_languages and set(languages) != declared_languages:
        report.add(
            "varoitus",
            "manifesti",
            f"Manifestin kielet {languages!r} eroavat tuotanto.jsonin kielistä {course.languages!r}.",
            rel_manifest,
        )

    default_language = require_text_field(manifest, "default_language", rel_manifest, report, "manifesti")
    if default_language is not None and default_language not in languages:
        report.add(
            "virhe",
            "manifesti",
            f"Oletuskieli {default_language!r} ei ole kielilistassa.",
            rel_manifest,
        )

    validate_language_dict(manifest, "titles", languages, rel_manifest, report, "manifesti")
    validate_language_dict(manifest, "descriptions", languages, rel_manifest, report, "manifesti")
    require_positive_int(manifest, "estimated_hours", rel_manifest, report, "manifesti")

    modules = manifest.get("modules")
    if not isinstance(modules, list) or not modules:
        report.add("virhe", "manifesti", "Kentän 'modules' pitää olla ei-tyhjä lista.", rel_manifest)
        return

    module_ids: set[str] = set()
    module_orders: set[int] = set()
    lesson_ids: set[str] = set()
    lesson_files: list[tuple[str, str, Path, str]] = []

    for module_index, module in enumerate(modules, start=1):
        if not isinstance(module, dict):
            report.add("virhe", "moduuli", f"Moduuli {module_index} ei ole JSON-objekti.", rel_manifest)
            continue

        module_id = require_text_field(module, "module_id", rel_manifest, report, "moduuli")
        if module_id is not None:
            if module_id in module_ids:
                report.add("virhe", "moduuli", f"Moduulin tunnus {module_id!r} toistuu.", rel_manifest)
            module_ids.add(module_id)

        order = require_positive_int(module, "order", rel_manifest, report, "moduuli")
        if order is not None:
            if order in module_orders:
                report.add("virhe", "moduuli", f"Moduulin järjestysnumero {order} toistuu.", rel_manifest)
            module_orders.add(order)

        validate_language_dict(module, "titles", languages, rel_manifest, report, "moduuli")

        lessons = module.get("lessons")
        if not isinstance(lessons, list):
            report.add("virhe", "moduuli", f"Moduulin {module_id or module_index} 'lessons' pitää olla lista.", rel_manifest)
            continue

        lesson_orders: set[int] = set()
        for lesson_index, lesson in enumerate(lessons, start=1):
            if not isinstance(lesson, dict):
                report.add("virhe", "oppitunti", f"Oppitunti {lesson_index} ei ole JSON-objekti.", rel_manifest)
                continue

            lesson_id = require_text_field(lesson, "lesson_id", rel_manifest, report, "oppitunti")
            if lesson_id is not None:
                if lesson_id in lesson_ids:
                    report.add("virhe", "oppitunti", f"Oppituntitunnus {lesson_id!r} toistuu.", rel_manifest)
                lesson_ids.add(lesson_id)
                if module_id is not None:
                    module_prefix = module_id.split("-", 1)[0]
                    lesson_prefix = lesson_id.split("-", 1)[0]
                    if module_prefix != lesson_prefix:
                        report.add(
                            "varoitus",
                            "oppitunti",
                            f"Oppitunti {lesson_id!r} ei näytä kuuluvan moduuliin {module_id!r}.",
                            rel_manifest,
                        )

            lesson_order = require_positive_int(lesson, "order", rel_manifest, report, "oppitunti")
            if lesson_order is not None:
                if lesson_order in lesson_orders:
                    report.add("virhe", "oppitunti", f"Oppitunnin järjestysnumero {lesson_order} toistuu moduulissa.", rel_manifest)
                lesson_orders.add(lesson_order)

            validate_language_dict(lesson, "titles", languages, rel_manifest, report, "oppitunti")
            require_positive_int(lesson, "estimated_minutes", rel_manifest, report, "oppitunti")

            files = lesson.get("files")
            if not isinstance(files, dict):
                report.add("virhe", "oppitunti", f"Oppitunnilta {lesson_id or lesson_index} puuttuu 'files'-objekti.", rel_manifest)
                continue

            for language in languages:
                file_value = files.get(language)
                if not isinstance(file_value, str) or not file_value.strip():
                    report.add(
                        "virhe",
                        "oppitunti",
                        f"Oppitunnilta {lesson_id or lesson_index} puuttuu kielen {language!r} tiedosto.",
                        rel_manifest,
                    )
                    continue
                file_value = file_value.strip()
                file_path = Path(file_value)
                if file_path.is_absolute() or ".." in file_path.parts:
                    report.add(
                        "virhe",
                        "polku",
                        f"Oppituntitiedoston polku {file_value!r} ei ole turvallinen.",
                        rel_manifest,
                    )
                    continue
                if file_path.parts and file_path.parts[0] != language:
                    report.add(
                        "virhe",
                        "polku",
                        f"Tiedostopolun {file_value!r} pitää alkaa kielellä {language!r}.",
                        rel_manifest,
                    )
                full_path = content_dir / file_path
                if not is_within(full_path, content_dir):
                    report.add("virhe", "polku", f"Tiedostopolku {file_value!r} osoittaa sisalto-kansion ulkopuolelle.", rel_manifest)
                    continue
                if not full_path.is_file():
                    report.add("virhe", "polku", f"Oppituntitiedostoa ei löytynyt: {file_value}.", rel_manifest)
                    continue
                lesson_files.append((lesson_id or str(lesson_index), language, full_path, file_value))

    # Kielikohtaisten tiedostojen validointi ja rakennevertailu.
    details: dict[str, dict[str, tuple[dict, list[tuple], str]]] = {}
    for lesson_id, language, full_path, rel_file in lesson_files:
        rel_path = relative(course.root, full_path)
        data = safe_read_json(full_path, rel_path, report)
        if data is None:
            continue
        validate_against_schema(
            data,
            course.root / SCHEMA_DIR / "lesson-detail.schema.json",
            rel_path,
            report,
        )
        signature = validate_lesson_detail(data, lesson_id, language, rel_path, report)
        details.setdefault(lesson_id, {})[language] = (data, signature, rel_path)

    if len(languages) < 2:
        return

    for lesson_id, versions in sorted(details.items()):
        if len(versions) < 2:
            continue
        reference_language = default_language if default_language in versions else sorted(versions)[0]
        reference_signature = versions[reference_language][1]
        for language, (_, signature, rel_path) in sorted(versions.items()):
            if language == reference_language:
                continue
            for index in range(max(len(reference_signature), len(signature))):
                left = reference_signature[index] if index < len(reference_signature) else None
                right = signature[index] if index < len(signature) else None
                if left != right:
                    report.add(
                        "virhe",
                        "kieliversio",
                        f"Oppitunnin {lesson_id} lohko {index + 1} eroaa: {reference_language}={left!r}, {language}={right!r}.",
                        rel_path,
                    )
                    break


def git_command(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Aja git-komento repossa ja palauta tulos."""
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def git_root(path: Path) -> Path | None:
    """Etsi git-repon juuri annetusta kansiosta."""
    result = git_command(path, "rev-parse", "--show-toplevel")
    if result.returncode != 0:
        return None
    value = result.stdout.strip()
    return Path(value) if value else None


def check_approval_page(course: Course, report: Report) -> None:
    """Varmista, että hyväksyntäsivu kirjaa saman hyväksyjän ja commitin."""
    page = course.docs_dir / "hyvaksynta.md"
    rel_page = relative(course.root, page)
    if not page.is_file():
        report.add(
            "esto",
            "hyväksyntä",
            "Hyväksyntäsivu puuttuu: docs/kurssit/<id>/hyvaksynta.md.",
            rel_page,
        )
        return

    try:
        text = page.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        report.add("esto", "hyväksyntä", f"Hyväksyntäsivua ei voitu lukea: {exc}", rel_page)
        return

    approved_by = non_empty_text(course.metadata.get("approved_by"))
    approved_commit = non_empty_text(course.metadata.get("approved_commit"))
    if approved_by is not None and approved_by not in text:
        report.add(
            "esto",
            "hyväksyntä",
            f"Hyväksyntäsivulla ei mainita hyväksyjää {approved_by!r}.",
            rel_page,
        )
    if approved_commit is not None and approved_commit not in text:
        report.add(
            "esto",
            "hyväksyntä",
            f"Hyväksyntäsivulla ei mainita committia {approved_commit!r}.",
            rel_page,
        )


def check_approval_history(course: Course, report: Report, commit: str) -> None:
    """Tarkista, että hyväksyntäcommit on ihmisen tekemä ja historiassa."""
    rel_path = relative(course.root, course.prod_dir / "tuotanto.json")
    repo = git_root(course.root)
    if repo is None:
        report.add(
            "esto",
            "hyväksyntä",
            "Git-historiaa ei voitu tarkistaa: repo puuttuu.",
            rel_path,
        )
        return

    resolved = git_command(repo, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}")
    if resolved.returncode != 0:
        report.add(
            "esto",
            "hyväksyntä",
            f"Hyväksyntäcommittia {commit!r} ei löydy git-historiasta.",
            rel_path,
        )
        return
    full_commit = resolved.stdout.strip()

    ancestor = git_command(repo, "merge-base", "--is-ancestor", full_commit, "HEAD")
    if ancestor.returncode != 0:
        report.add(
            "esto",
            "hyväksyntä",
            f"Hyväksyntäcommit {commit!r} ei ole nykyisen HEADin historiassa.",
            rel_path,
        )

    details = git_command(
        repo, "show", "-s", "--format=%an%x00%ae%x00%cn%x00%ce%x00%B", full_commit
    )
    if details.returncode != 0:
        report.add(
            "esto",
            "hyväksyntä",
            f"Hyväksyntäcommitin {commit!r} tietoja ei voitu lukea.",
            rel_path,
        )
        return

    parts = details.stdout.split("\x00", 4)
    identities = parts[:4]
    body = parts[4] if len(parts) == 5 else ""
    for identity in identities:
        if AUTOMATION_RE.search(identity):
            report.add(
                "esto",
                "hyväksyntä",
                f"Hyväksyntäcommit {commit!r} näyttää automaation tekemältä: {identity!r}.",
                rel_path,
            )
            break

    for match in CO_AUTHOR_RE.finditer(body):
        if AUTOMATION_RE.search(match.group(1)):
            report.add(
                "esto",
                "hyväksyntä",
                f"Hyväksyntäcommitin {commit!r} tekijöissä on automaatio: {match.group(1).strip()!r}.",
                rel_path,
            )
            break

    changed = git_command(repo, "show", "--name-only", "--format=", full_commit)
    if changed.returncode != 0:
        report.add(
            "esto",
            "hyväksyntä",
            f"Hyväksyntäcommitin {commit!r} tiedostolistaa ei voitu lukea.",
            rel_path,
        )
        return

    touched = {line.strip() for line in changed.stdout.splitlines() if line.strip()}
    expected = {
        relative(course.root, course.docs_dir / "hyvaksynta.md"),
        relative(course.root, course.prod_dir / "tuotanto.json"),
    }
    if not touched & expected:
        report.add(
            "esto",
            "hyväksyntä",
            "Hyväksyntäcommit ei muuta hyvaksynta.md- eikä tuotanto.json-tiedostoa.",
            rel_path,
        )


def check_approval_claims(
    course: Course,
    report: Report,
    *,
    history: bool = False,
) -> None:
    """Tarkista hyväksyntätiedot, jos kurssi väittää olevansa hyväksytty."""
    metadata = course.metadata
    rel_path = relative(course.root, course.prod_dir / "tuotanto.json")
    status = metadata.get("status")
    approved_by = non_empty_text(metadata.get("approved_by"))
    approved_commit = non_empty_text(metadata.get("approved_commit"))

    if status not in APPROVAL_STATUSES and approved_by is None and approved_commit is None:
        return

    if status not in APPROVAL_STATUSES:
        report.add(
            "varoitus",
            "hyväksyntä",
            "Kurssilla on hyväksyntätietoja, mutta tila ei ole hyväksytty tai sen jälkeen.",
            rel_path,
        )

    if approved_by is None:
        report.add("esto", "hyväksyntä", "Kenttä 'approved_by' puuttuu tai on tyhjä.", rel_path)
    elif AUTOMATION_RE.search(approved_by):
        report.add(
            "esto",
            "hyväksyntä",
            f"Hyväksyjä {approved_by!r} näyttää automaatiolta; hyväksynnän tekee ihminen.",
            rel_path,
        )

    if approved_commit is None:
        report.add(
            "esto", "hyväksyntä", "Kenttä 'approved_commit' puuttuu tai on tyhjä.", rel_path
        )
    elif not COMMIT_RE.match(approved_commit):
        report.add(
            "esto",
            "hyväksyntä",
            f"Kentän 'approved_commit' pitää olla 7–40 merkin pieni hex-tiiviste, ei {approved_commit!r}.",
            rel_path,
        )

    check_approval_page(course, report)

    if history and approved_commit is not None and COMMIT_RE.match(approved_commit):
        check_approval_history(course, report, approved_commit)


def check_course_status(course: Course, report: Report) -> None:
    """Vaadi, että kurssin tila on hyväksytty."""
    rel_path = relative(course.root, course.prod_dir / "tuotanto.json")
    status = course.metadata.get("status")
    if status != "hyväksytty":
        report.add(
            "esto",
            "hyväksyntä",
            f"Kurssin tila on {status!r}, mutta --require-approved vaatii tilan 'hyväksytty'.",
            rel_path,
        )


def check_course_approval(course: Course, report: Report, *, history: bool = False) -> None:
    """Vaadi, että kurssi on hyväksytty ja hyväksyntä on kirjattu."""
    check_course_status(course, report)
    check_approval_claims(course, report, history=history)


# --- RAPORTOINTI ---


def print_report(course: Course, report: Report, drafts: bool, strict: bool) -> int:
    """Tulosta löydökset ja palauta vientikoodi."""
    mode = "luonnokset" if drafts else "JSON"
    print(f"Validointi: {course.course_id} ({mode})")

    findings = report.sorted_findings()
    if not findings:
        print("Ei löydöksiä.")
        print("Validointi onnistui.")
        return 0

    print(f"Löydöksiä: {len(findings)}")
    for finding in findings:
        print(finding.format())

    summary = ", ".join(
        f"{severity} {report.count(severity)}" for severity in SEVERITIES
    )
    print("")
    print(f"Yhteenveto: {summary}")

    if report.failed(strict):
        if strict and not (report.count("esto") or report.count("virhe")):
            print("Validointi epäonnistui (--strict): varoitukset käsitellään virheinä.")
        else:
            print("Validointi epäonnistui.")
        return 1

    if report.count("varoitus"):
        print("Validointi onnistui, mutta varoituksia on.")
    else:
        print("Validointi onnistui.")
    return 0


# --- PÄÄOHJELMA ---


def run(args: argparse.Namespace) -> tuple[Course, Report]:
    """Suorita validointi ja palauta kurssi sekä raportti."""
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    course = load_course(root, args.course_id)
    report = Report()

    validate_metadata(course, report)
    check_approval_claims(course, report, history=args.approval_history)

    if args.drafts:
        registry = load_registry(course, report)
        modules = load_plan_modules(course, report)
        drafts: list[Draft] = []
        for path, expected_language in collect_draft_paths(course, report):
            draft = validate_draft(
                course,
                path,
                expected_language,
                registry,
                modules,
                report,
            )
            if draft is not None:
                drafts.append(draft)
        if not drafts:
            report.add(
                "huomio",
                "luonnokset",
                "Kansiosta ei löytynyt oppituntiluonnoksia. Vain index.md on sallittu.",
                relative(course.root, course.docs_dir / "luonnos"),
            )
        check_draft_parity(course, drafts, report)
        if args.require_approved:
            check_course_status(course, report)
            check_draft_approval(drafts, report)
    else:
        validate_json(course, report)
        if args.require_approved:
            check_course_status(course, report)

    return course, report


def main(argv: list[str] | None = None) -> int:
    """Komentorivin pääohjelma."""
    try:
        args = parse_args(argv)
        course, report = run(args)
    except ValueError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2

    return print_report(course, report, args.drafts, args.strict)


if __name__ == "__main__":
    raise SystemExit(main())


