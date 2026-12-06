#!/usr/bin/env python3
"""Purkaa kurssin lähdetiedostot tekstiksi ja täyttää lähderekisterin.

Tuetut formaatit MVP:ssä: PDF, TXT, Markdown, DOCX ja paikallinen HTML.
Web-nouto on erillinen työkalu (HUB-032).

Käyttö:
    py -3 tyokalut/extract_sources.py --course fast-english-b1-c2
    py -3 tyokalut/extract_sources.py --course fast-english-b1-c2 --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from datetime import date, datetime
from html.parser import HTMLParser
from pathlib import Path

TOOL_VERSION = "1.0"

FORMAT_BY_SUFFIX = {
    ".pdf": "pdf",
    ".txt": "txt",
    ".md": "md",
    ".markdown": "md",
    ".docx": "docx",
    ".html": "html",
    ".htm": "html",
}

SOURCE_FIELDS = [
    "source_id",
    "type",
    "format",
    "title",
    "author",
    "publisher",
    "license",
    "original_location",
    "retrieved_at",
    "published_at",
    "original_sha256",
    "snapshot_local",
    "extracted_local",
    "extractor",
    "extraction_status",
    "quality_notes",
    "review_status",
    "public_citation",
]

STATUS_LABELS = {
    "onnistui": "onnistui",
    "osittainen": "osittainen",
    "vaatii_tarkistuksen": "vaatii tarkistuksen",
    "epaonnistui": "epäonnistui",
}


class ExtractionResult:
    """Yhden lähteen poiminnan tulos."""

    def __init__(self) -> None:
        self.text = ""
        self.pages = 0
        self.empty_pages: list[int] = []
        self.notes: list[str] = []
        self.status = "onnistui"
        self.extractor = ""


class _HtmlTextExtractor(HTMLParser):
    """Muuntaa HTML:n luettavaksi tekstiksi ilman ulkoisia kirjastoja."""

    SKIP_TAGS = {"script", "style", "noscript", "svg", "template"}
    BLOCK_TAGS = {
        "p",
        "div",
        "br",
        "li",
        "tr",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "section",
        "article",
        "header",
        "footer",
        "table",
        "blockquote",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.SKIP_TAGS:
            self.skip_depth += 1
        elif tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP_TAGS:
            if self.skip_depth:
                self.skip_depth -= 1
        elif tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.parts.append(data)

    def text(self) -> str:
        return "".join(self.parts)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Pura kurssin lähdetiedostot tekstiksi ja täytä lähderekisteri.",
    )
    parser.add_argument("--course", required=True, help="Kurssin tunnus, esim. fast-english-b1-c2")
    parser.add_argument("--root", default=None, help="Repon juurikansio (oletus: skriptin yläkansio)")
    parser.add_argument("--force", action="store_true", help="Poimi uudelleen, vaikka tiedosto ei olisi muuttunut")
    parser.add_argument("--dry-run", action="store_true", help="Näytä toimenpiteet ilman kirjoituksia")
    return parser.parse_args(argv)


def sha256_file(path: Path) -> str:
    """Laske tiedoston SHA-256 paloina."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_text_with_fallback(path: Path) -> tuple[str, str]:
    """Lue tekstitiedosto ja palauta myös käytetty koodaus."""
    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return path.read_text(encoding=encoding), encoding
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("utf-8", b"", 0, 1, "tiedostoa ei voitu lukea tuetulla koodauksella")


def normalize_text(text: str) -> str:
    """Siisti rivinvaihdot ja ylimääräiset tyhjät rivit."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def title_from_filename(path: Path) -> str:
    """Johda lähteen otsikko tiedostonimestä."""
    return path.stem.replace("_", " ").replace("-", " ").strip() or path.stem


def extract_txt(path: Path, format_name: str = "txt") -> ExtractionResult:
    """Lue TXT- tai Markdown-tiedosto."""
    result = ExtractionResult()
    raw, encoding = read_text_with_fallback(path)
    result.text = normalize_text(raw)
    if encoding not in ("utf-8", "utf-8-sig"):
        result.notes.append(f"teksti luettu {encoding}-koodauksella")
    result.extractor = f"{format_name} ({encoding})"
    result.pages = 1
    result.status = _status_for_text(result.text, result.notes)
    return result


def extract_pdf(path: Path) -> ExtractionResult:
    """Poimi teksti PDF:stä pypdf-kirjastolla."""
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("pypdf puuttuu. Asenna se: pip install pypdf") from exc

    result = ExtractionResult()
    result.extractor = f"pypdf {getattr(__import__('pypdf'), '__version__', '?')}"
    reader = PdfReader(str(path))
    result.pages = len(reader.pages)
    page_texts: list[str] = []

    for number, page in enumerate(reader.pages, start=1):
        try:
            text = (page.extract_text() or "").strip()
        except Exception as exc:  # pypdf voi kaatua yksittäiseen sivuun
            result.notes.append(f"sivu {number}: poimintavirhe ({exc})")
            text = ""
        if text:
            page_texts.append(f"--- sivu {number} ---\n{text}")
        else:
            result.empty_pages.append(number)

    result.text = normalize_text("\n\n".join(page_texts))

    if not result.pages:
        result.status = "vaatii_tarkistuksen"
        result.notes.append("PDF:ssä ei ole sivuja")
    elif not result.text:
        result.status = "vaatii_tarkistuksen"
        result.notes.append("tekstiä ei löytynyt; PDF voi olla skannattu kuva")
    elif result.empty_pages:
        result.status = "osittainen"
        result.notes.append(_empty_pages_note(result.empty_pages, result.pages))
    else:
        result.status = _status_for_text(result.text, result.notes)

    return result


def extract_docx(path: Path) -> ExtractionResult:
    """Poimi teksti DOCX-tiedostosta python-docx-kirjastolla."""
    try:
        import docx
    except ImportError as exc:
        raise RuntimeError("python-docx puuttuu. Asenna se: pip install python-docx") from exc

    result = ExtractionResult()
    result.extractor = f"python-docx {getattr(docx, '__version__', '?')}"
    document = docx.Document(str(path))

    parts = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            parts.append(text)

    if document.tables:
        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
                if any(cells):
                    parts.append(" | ".join(cells))
        result.notes.append("taulukot purettu rivitekstinä")

    result.text = normalize_text("\n\n".join(parts))
    result.pages = 1
    result.status = _status_for_text(result.text, result.notes)
    return result


def extract_html(path: Path) -> ExtractionResult:
    """Poimi teksti paikallisesta HTML-tiedostosta."""
    raw, encoding = read_text_with_fallback(path)
    parser = _HtmlTextExtractor()
    parser.feed(raw)
    parser.close()

    result = ExtractionResult()
    result.text = normalize_text(parser.text())
    result.extractor = f"html.parser ({encoding})"
    result.pages = 1
    result.notes.append("skriptit ja tyylit poistettu")
    if encoding not in ("utf-8", "utf-8-sig"):
        result.notes.append(f"teksti luettu {encoding}-koodauksella")
    result.status = _status_for_text(result.text, result.notes)
    return result


def _empty_pages_note(empty_pages: list[int], total_pages: int) -> str:
    """Muodosta selkeä huomio tyhjistä sivuista."""
    shown = ", ".join(str(page) for page in empty_pages[:10])
    if len(empty_pages) > 10:
        shown += ", …"
    return f"{len(empty_pages)}/{total_pages} sivua ilman tekstiä (sivut {shown})"


def _status_for_text(text: str, notes: list[str]) -> str:
    """Päättele poiminnan tila tekstin pituuden perusteella."""
    if not text:
        notes.append("tekstiä ei löytynyt")
        return "vaatii_tarkistuksen"
    if len(text) < 20:
        notes.append("poimittu teksti on hyvin lyhyt")
        return "vaatii_tarkistuksen"
    return "onnistui"


def extract_source(path: Path, format_name: str) -> ExtractionResult:
    """Valitse poimija tiedostomuodon perusteella."""
    if format_name == "pdf":
        return extract_pdf(path)
    if format_name == "docx":
        return extract_docx(path)
    if format_name == "html":
        return extract_html(path)
    if format_name in ("txt", "md"):
        return extract_txt(path, format_name)
    raise ValueError(f"Tuntematon formaatti: {format_name}")


def load_registry(path: Path, course_id: str, today: str) -> dict:
    """Lue lähderekisteri tai luo tyhjä rekisteri."""
    if not path.exists():
        return {
            "registry_version": "1.0",
            "course_id": course_id,
            "updated": today,
            "sources": [],
        }

    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("course_id") != course_id:
        raise ValueError(
            f"Rekisterin course_id on {data.get('course_id')!r}, odotettiin {course_id!r}."
        )
    if not isinstance(data.get("sources"), list):
        raise ValueError("Rekisterin sources-kentän pitää olla lista.")
    return data


def next_source_number(sources: list[dict]) -> int:
    """Etsi seuraava vapaa SRC-numero."""
    numbers = []
    for source in sources:
        match = re.fullmatch(r"SRC-(\d{4,})", str(source.get("source_id", "")))
        if match:
            numbers.append(int(match.group(1)))
    return max(numbers, default=0) + 1


def find_source(sources: list[dict], location: str) -> dict | None:
    """Etsi lähde alkuperäisen sijainnin perusteella."""
    for source in sources:
        if source.get("original_location") == location:
            return source
    return None


def merge_notes(existing: str | None, new_notes: list[str]) -> str:
    """Säilytä ihmisen lisäämät huomiot ja päivitä poiminnan huomiot."""
    kept = []
    for part in (existing or "").split("; "):
        part = part.strip()
        if part and not part.startswith("[poiminta]"):
            kept.append(part)
    kept.extend(f"[poiminta] {note}" for note in new_notes if note)
    return "; ".join(kept)


def make_entry(
    existing: dict | None,
    source_id: str,
    format_name: str,
    original_location: str,
    sha256: str,
    result: ExtractionResult | None,
    extracted_local: str | None,
    today: str,
) -> dict:
    """Muodosta tai päivitä yksi rekisterimerkintä."""
    existing = existing or {}
    hash_changed = existing.get("original_sha256") not in (None, sha256)

    if result is None:
        status = "epaonnistui"
        notes = ["alkuperäinen tiedosto puuttuu"]
        extractor = existing.get("extractor")
        result_notes: list[str] = notes
    else:
        status = result.status
        extractor = result.extractor
        result_notes = result.notes

    entry = {
        "source_id": source_id,
        "type": "file",
        "format": format_name,
        "title": existing.get("title") or title_from_filename(Path(original_location)),
        "author": existing.get("author"),
        "publisher": existing.get("publisher"),
        "license": existing.get("license"),
        "original_location": original_location,
        "retrieved_at": today if (not existing or hash_changed) else existing.get("retrieved_at"),
        "published_at": existing.get("published_at"),
        "original_sha256": sha256,
        "snapshot_local": existing.get("snapshot_local"),
        "extracted_local": extracted_local,
        "extractor": extractor,
        "extraction_status": status,
        "quality_notes": merge_notes(existing.get("quality_notes"), result_notes),
        "review_status": "tarkistamatta" if (not existing or hash_changed) else existing.get("review_status", "tarkistamatta"),
        "public_citation": bool(existing.get("public_citation", False)),
    }

    for key, value in existing.items():
        if key not in SOURCE_FIELDS:
            entry[key] = value

    return entry


def write_text_atomic(path: Path, content: str) -> None:
    """Kirjoita tiedosto atomisesti."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    temporary.replace(path)


def archive_extracted(path: Path, source_id: str, old_sha256: str) -> Path:
    """Arkistoi edellinen purettu teksti ennen ylikirjoitusta."""
    archive_dir = path.parent / "versiot"
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_path = archive_dir / f"{source_id}-{old_sha256[:8]}.txt"
    if path.exists() and not archive_path.exists():
        shutil.copy2(path, archive_path)
    return archive_path


def extractor_versions() -> list[str]:
    """Kerää poimijoiden versiot raporttia varten."""
    versions = [f"extract_sources.py {TOOL_VERSION}"]
    try:
        import pypdf

        versions.append(f"pypdf {getattr(pypdf, '__version__', '?')}")
    except ImportError:
        versions.append("pypdf puuttuu")
    try:
        import docx

        versions.append(f"python-docx {getattr(docx, '__version__', '?')}")
    except ImportError:
        versions.append("python-docx puuttuu")
    return versions


def build_report(
    course_id: str,
    results: list[dict],
    today: str,
    versions: list[str],
    dry_run: bool,
) -> str:
    """Muodosta ihmisluettava poimintaraportti."""
    counts = Counter(result["status"] for result in results)
    lines = [
        f"# Poimintaraportti – {course_id}",
        "",
        f"- Päiväys: {today}",
        f"- Työkalu: {', '.join(versions)}",
        f"- Tila: {'DRY RUN – ei kirjoitettu' if dry_run else 'ajettu'}",
        f"- Lähteitä: {len(results)}",
        f"- Onnistui: {counts.get('onnistui', 0)}",
        f"- Osittainen: {counts.get('osittainen', 0)}",
        f"- Vaatii tarkistuksen: {counts.get('vaatii_tarkistuksen', 0)}",
        f"- Epäonnistui: {counts.get('epaonnistui', 0)}",
        "",
        "## Yhteenveto",
        "",
    ]

    if results:
        lines.extend(
            [
                "| ID | Tiedosto | Formaatti | Sivut | Merkit | Tila | Toimenpide |",
                "| :--- | :--- | :--- | ---: | ---: | :--- | :--- |",
            ]
        )
        for result in results:
            lines.append(
                "| {source_id} | `{location}` | {format} | {pages} | {chars} | `{status}` | {action} |".format(
                    **result
                )
            )
    else:
        lines.append("Ei lähteitä kansiossa `lahteet/alkuperaiset/`.")

    lines.extend(["", "## Yksityiskohdat", ""])
    for result in results:
        lines.extend(
            [
                f"### {result['source_id']} – {result['location']}",
                "",
                f"- Alkuperäinen: `{result['location']}`",
                f"- Purettu teksti: {('`' + result['extracted']) + '`' if result.get('extracted') else '–'}",
                f"- Sivuja: {result['pages']}",
                f"- Merkkejä: {result['chars']}",
                f"- Tila: `{result['status']}`",
                f"- Toimenpide: {result['action']}",
                f"- Huomiot: {result['notes'] or '–'}",
                "",
            ]
        )

    lines.extend(
        [
            "## Muistutus",
            "",
            "Tämä raportti ja purettu teksti ovat yksityisiä. Ne eivät kuulu julkiseen sivustoon eivätkä git-repoon.",
            "",
        ]
    )
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict:
    """Suorita poiminta ja palauta yhteenveto."""
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    course_id = args.course
    today = date.today().isoformat()

    course_dir = root / "tuotanto" / "kurssit" / course_id
    if not course_dir.is_dir():
        raise ValueError(
            f"Kurssin tuotantokansiota ei löytynyt: {course_dir}. Aja ensin scaffold_course.py."
        )

    originals_dir = course_dir / "lahteet" / "alkuperaiset"
    extracted_dir = course_dir / "lahteet" / "kasitellyt"
    registry_path = course_dir / "lahteet" / "lahderekisteri.json"
    report_path = extracted_dir / "poimintaraportti.md"

    registry = load_registry(registry_path, course_id, today)
    sources: list[dict] = registry["sources"]
    next_number = next_source_number(sources)

    files = sorted(
        (
            path
            for path in originals_dir.rglob("*")
            if path.is_file() and not any(part.startswith(".") for part in path.relative_to(originals_dir).parts)
        ),
        key=lambda path: path.relative_to(originals_dir).as_posix().lower(),
    ) if originals_dir.is_dir() else []

    results: list[dict] = []
    seen_locations: set[str] = set()
    changed = False

    for path in files:
        relative = path.relative_to(course_dir).as_posix()
        seen_locations.add(relative)
        existing = find_source(sources, relative)
        source_id = existing["source_id"] if existing else f"SRC-{next_number:04d}"
        if existing is None:
            next_number += 1

        sha256 = sha256_file(path)
        format_name = FORMAT_BY_SUFFIX.get(path.suffix.lower())

        if format_name is None:
            suffix = path.suffix or "(ei tiedostopäätettä)"
            result = ExtractionResult()
            result.status = "epaonnistui"
            result.notes = [f"formaattia {suffix} ei tueta MVP:ssä"]
            result.extractor = ""
            extracted_relative = None
        else:
            extracted_path = extracted_dir / f"{source_id}.txt"
            same_hash = bool(existing and existing.get("original_sha256") == sha256)
            needs_extraction = args.force or not same_hash or not extracted_path.is_file()

            if not needs_extraction:
                try:
                    text = extracted_path.read_text(encoding="utf-8")
                except OSError:
                    text = ""
                results.append(
                    {
                        "source_id": source_id,
                        "location": relative,
                        "format": format_name,
                        "pages": _count_pages(text),
                        "chars": len(text),
                        "status": existing.get("extraction_status", "tuntematon"),
                        "action": "säilytetty",
                        "notes": existing.get("quality_notes", ""),
                        "extracted": existing.get("extracted_local", ""),
                    }
                )
                continue

            if (
                not args.dry_run
                and extracted_path.is_file()
                and existing
                and existing.get("original_sha256")
                and not same_hash
            ):
                archive_extracted(extracted_path, source_id, existing["original_sha256"])

            try:
                result = extract_source(path, format_name)
                if not result.text:
                    extracted_relative = None
                else:
                    extracted_relative = extracted_path.relative_to(course_dir).as_posix()
                    if not args.dry_run:
                        write_text_atomic(extracted_path, result.text + "\n")
            except Exception as exc:  # tallenna virhe rekisteriin, älä kaada koko ajoa
                result = ExtractionResult()
                result.status = "epaonnistui"
                result.notes = [f"poimintavirhe: {exc}"]
                result.extractor = ""
                extracted_relative = None

        entry = make_entry(
            existing=existing,
            source_id=source_id,
            format_name=format_name or (path.suffix.lstrip(".") or "tuntematon"),
            original_location=relative,
            sha256=sha256,
            result=result,
            extracted_local=extracted_relative,
            today=today,
        )

        if existing is None:
            sources.append(entry)
            action = "uusi"
        else:
            index = sources.index(existing)
            sources[index] = entry
            action = "päivitetty"

        if args.force and existing is not None and existing.get("original_sha256") == sha256:
            action = "uudelleenpoimittu"
        if existing is not None and existing.get("original_sha256") != sha256 and extracted_relative:
            action = "päivitetty"

        changed = True
        results.append(
            {
                "source_id": source_id,
                "location": relative,
                "format": entry["format"],
                "pages": result.pages,
                "chars": len(result.text),
                "status": result.status,
                "action": action,
                "notes": entry["quality_notes"],
                "extracted": extracted_relative or "",
            }
        )

    # Merkitse kadonneet tiedostot virheeksi, mutta älä poista merkintää.
    for source in sources:
        location = source.get("original_location", "")
        if source.get("type") != "file":
            continue
        if not location.startswith("lahteet/alkuperaiset/"):
            continue
        if location in seen_locations:
            continue

        source["extraction_status"] = "epaonnistui"
        source["quality_notes"] = merge_notes(source.get("quality_notes"), ["alkuperäinen tiedosto puuttuu"])
        changed = True
        results.append(
            {
                "source_id": source.get("source_id", "?"),
                "location": location,
                "format": source.get("format", "?"),
                "pages": 0,
                "chars": 0,
                "status": "epaonnistui",
                "action": "puuttuu",
                "notes": "alkuperäinen tiedosto puuttuu",
                "extracted": source.get("extracted_local") or "",
            }
        )

    if changed:
        registry["updated"] = today
    elif not registry.get("updated"):
        registry["updated"] = today

    if not args.dry_run:
        write_text_atomic(
            registry_path,
            json.dumps(registry, ensure_ascii=False, indent=2) + "\n",
        )
        write_text_atomic(
            report_path,
            build_report(course_id, results, today, extractor_versions(), args.dry_run),
        )

    counts = Counter(result["status"] for result in results)
    actions = Counter(result["action"] for result in results)
    return {
        "total": len(results),
        "new": actions.get("uusi", 0),
        "updated": actions.get("päivitetty", 0) + actions.get("uudelleenpoimittu", 0),
        "kept": actions.get("säilytetty", 0),
        "missing": actions.get("puuttuu", 0),
        "failed": counts.get("epaonnistui", 0),
        "report": report_path.relative_to(root).as_posix(),
    }


def _count_pages(text: str) -> int:
    """Laske sivumerkintöjen määrä puretusta tekstistä."""
    pages = len(re.findall(r"^--- sivu \d+ ---$", text, flags=re.MULTILINE))
    return pages or (1 if text.strip() else 0)


def main(argv: list[str] | None = None) -> int:
    """Komentorivin pääohjelma."""
    try:
        args = parse_args(argv)
        summary = run(args)
    except ValueError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 1

    mode = "DRY RUN – ei kirjoitettu" if args.dry_run else "Poiminta valmis"
    print(f"{mode}: {args.course}")
    print(f"  Lähteitä:        {summary['total']}")
    print(f"  Uusia:           {summary['new']}")
    print(f"  Päivitettyjä:    {summary['updated']}")
    print(f"  Säilytettyjä:    {summary['kept']}")
    print(f"  Puuttuvia:       {summary['missing']}")
    print(f"  Epäonnistuneita: {summary['failed']}")
    print(f"  Raportti:        {summary['report']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
