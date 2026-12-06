#!/usr/bin/env python3
"""Purkaa kurssin lähdetiedostot tekstiksi ja täyttää lähderekisterin.

Tuetut formaatit MVP:ssä: PDF, TXT, Markdown, DOCX, paikallinen HTML ja
verkkosivut. Verkkolähteet luetaan tiedostosta ``lahteet/urlit.txt`` tai
``--url``-lipulla. Noudossa kunnioitetaan robots.txt-tiedostoa, rajoitetaan
vastauksen kokoa ja estetään sisäverkkoon osoittavat URLit.

Käyttö:
    py -3 tyokalut/extract_sources.py --course fast-english-b1-c2
    py -3 tyokalut/extract_sources.py --course fast-english-b1-c2 --dry-run
    py -3 tyokalut/extract_sources.py --course fast-english-b1-c2 --url https://example.com/sivu
"""

from __future__ import annotations

import argparse
import hashlib
import html as html_module
import ipaddress
import json
import re
import shutil
import socket
import sys
from collections import Counter
from datetime import date
from html.parser import HTMLParser
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser

TOOL_VERSION = "1.1"

USER_AGENT = (
    "LearningPlatformCourseBot/1.0 "
    "(+https://github.com/MipoRepo/00-learning-platform-course-materials)"
)
HTTP_TIMEOUT = 20
MAX_DOWNLOAD_BYTES = 10 * 1024 * 1024
MAX_ROBOTS_BYTES = 512 * 1024
MAX_REDIRECTS = 5
URLS_FILE = "lahteet/urlit.txt"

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

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)


class ExtractionResult:
    """Yhden lähteen poiminnan tulos."""

    def __init__(self) -> None:
        self.text = ""
        self.pages = 0
        self.empty_pages: list[int] = []
        self.notes: list[str] = []
        self.status = "onnistui"
        self.extractor = ""


class WebResult:
    """Yhden verkkolähteen noudon ja poiminnan tulos."""

    def __init__(self) -> None:
        self.status = "epaonnistui"
        self.notes: list[str] = []
        self.text = ""
        self.title: str | None = None
        self.data = b""
        self.sha256 = ""
        self.format = "html"
        self.suffix = ".html"
        self.extractor = ""
        self.charset: str | None = None
        self.final_url: str | None = None
        self.pages = 1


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


class _SafeRedirectHandler(HTTPRedirectHandler):
    """Rajoittaa uudelleenohjaukset ja tarkistaa jokaisen kohde-URLin."""

    def __init__(self, allow_private: bool) -> None:
        super().__init__()
        self.allow_private = allow_private
        self.count = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        self.count += 1
        if self.count > MAX_REDIRECTS:
            raise HTTPError(newurl, code, "liian monta uudelleenohjausta", headers, fp)
        validate_public_url(newurl, self.allow_private)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Pura kurssin lähdetiedostot tekstiksi ja täytä lähderekisteri.",
    )
    parser.add_argument("--course", required=True, help="Kurssin tunnus, esim. fast-english-b1-c2")
    parser.add_argument("--root", default=None, help="Repon juurikansio (oletus: skriptin yläkansio)")
    parser.add_argument(
        "--url",
        action="append",
        default=None,
        help="Nouda verkkolähde (voi toistaa). Myös lahteet/urlit.txt luetaan.",
    )
    parser.add_argument(
        "--allow-private",
        action="store_true",
        help="Salli yksityisverkkoon osoittavat URLit (vain testaukseen)",
    )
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


def sha256_bytes(data: bytes) -> str:
    """Laske tavujoukon SHA-256."""
    return hashlib.sha256(data).hexdigest()


def decode_text(data: bytes, charset_hint: str | None = None) -> tuple[str, str]:
    """Pura tavut tekstiksi ja palauta myös käytetty koodaus."""
    encodings: list[str] = []
    if charset_hint:
        encodings.append(charset_hint)
    encodings.extend(["utf-8-sig", "utf-8", "cp1252", "latin-1"])

    for encoding in dict.fromkeys(encodings):
        try:
            return data.decode(encoding), encoding
        except (LookupError, UnicodeDecodeError):
            continue
    return data.decode("latin-1", errors="replace"), "latin-1"


def read_text_with_fallback(path: Path, charset_hint: str | None = None) -> tuple[str, str]:
    """Lue tekstitiedosto ja palauta myös käytetty koodaus."""
    return decode_text(path.read_bytes(), charset_hint)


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


def title_from_html(text: str) -> str | None:
    """Poimi HTML-sivun title-elementin sisältö."""
    match = TITLE_RE.search(text)
    if not match:
        return None
    title = re.sub(r"<[^>]+>", " ", match.group(1))
    title = html_module.unescape(title)
    title = re.sub(r"\s+", " ", title).strip()
    return title or None


def title_from_url(url: str) -> str:
    """Johda varaltsikko verkkolähteen osoitteesta."""
    parts = urlsplit(url)
    path = parts.path.rstrip("/")
    name = path.rsplit("/", 1)[-1] if path else ""
    if name:
        name = re.sub(r"\.[A-Za-z0-9]+$", "", name)
        name = name.replace("-", " ").replace("_", " ").strip()
        if name:
            return f"{parts.hostname} – {name}"
    return parts.hostname or url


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


def extract_html_text(raw: str, encoding: str) -> ExtractionResult:
    """Poimi teksti jo puretusta HTML-merkkijonosta."""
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


def extract_html(path: Path, charset_hint: str | None = None) -> ExtractionResult:
    """Poimi teksti paikallisesta HTML-tiedostosta."""
    raw, encoding = read_text_with_fallback(path, charset_hint)
    return extract_html_text(raw, encoding)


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


def validate_public_url(url: str, allow_private: bool = False) -> None:
    """Tarkista, että URL on http(s) eikä osoita sisäverkkoon."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        raise ValueError(f"vain http- ja https-URLit sallitaan: {url!r}")
    if not parts.hostname:
        raise ValueError(f"URL:sta puuttuu verkkotunnus: {url!r}")
    if parts.username or parts.password:
        raise ValueError("URL ei saa sisältää käyttäjätunnusta tai salasanaa.")

    if allow_private:
        return

    try:
        port = parts.port or (443 if parts.scheme == "https" else 80)
    except ValueError as exc:
        raise ValueError(f"URL:n portti on virheellinen: {url!r}") from exc

    try:
        infos = socket.getaddrinfo(parts.hostname, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise ValueError(f"Verkkotunnusta ei voitu selvittää: {parts.hostname} ({exc})") from exc

    for info in infos:
        address = info[4][0]
        try:
            ip = ipaddress.ip_address(address)
        except ValueError as exc:
            raise ValueError(f"URL:n IP-osoitetta ei voitu tarkistaa: {address}") from exc
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
        if not ip.is_global:
            raise ValueError(f"URL osoittaa sisäverkkoon ({address}): {url!r}")


def make_opener(allow_private: bool):
    """Luo urllib-opener, joka tarkistaa myös uudelleenohjaukset."""
    return build_opener(_SafeRedirectHandler(allow_private))


def _http_get(
    url: str,
    allow_private: bool,
    max_bytes: int,
    timeout: int = HTTP_TIMEOUT,
) -> tuple[int, str, object, bytes]:
    """Hae URL ja palauta tila, lopullinen URL, otsakkeet ja tavut.

    Jokainen pyyntö saa oman openerin, jotta uudelleenohjausten laskuri
    nollautuu eikä robots.txt-pyyntö kuluta sivun pyynnön kiintiötä.
    """
    opener = make_opener(allow_private)
    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.1",
            "Accept-Language": "fi,en;q=0.8",
        },
    )
    with opener.open(request, timeout=timeout) as response:
        status = getattr(response, "status", None) or response.getcode()
        final_url = response.geturl()
        headers = response.headers
        data = response.read(max_bytes + 1)

    if len(data) > max_bytes:
        raise ValueError(f"vastaus ylittää kokorajan {max_bytes // (1024 * 1024)} Mt")
    return status, final_url, headers, data


def _content_type(headers) -> tuple[str, str | None]:
    """Pura Content-Type-otsakkeen tyyppi ja merkistö."""
    raw = headers.get("Content-Type")
    if not raw:
        return "text/html", headers.get_content_charset()

    parts = [part.strip() for part in raw.split(";")]
    content_type = parts[0].lower()
    charset = None
    for part in parts[1:]:
        if part.lower().startswith("charset="):
            charset = part.split("=", 1)[1].strip().strip("\"'")
    if not charset:
        charset = headers.get_content_charset()
    return content_type, charset


def check_robots(url: str, allow_private: bool) -> tuple[bool, str]:
    """Tarkista robots.txt ja palauta sallitaanko nouto."""
    parts = urlsplit(url)
    robots_url = urlunsplit((parts.scheme, parts.netloc, "/robots.txt", "", ""))

    try:
        _, _, headers, data = _http_get(robots_url, allow_private, MAX_ROBOTS_BYTES)
    except HTTPError as exc:
        if exc.code in (401, 403):
            return False, f"robots.txt kieltää noudon (HTTP {exc.code})"
        if 400 <= exc.code < 500:
            return True, f"robots.txt ei löytynyt (HTTP {exc.code})"
        return False, f"robots.txt ei saatavilla (HTTP {exc.code}); nouto ohitettu varmuuden vuoksi"
    except ValueError as exc:
        return False, f"robots.txt nouto estetty: {exc}"
    except (URLError, TimeoutError, OSError) as exc:
        return False, f"robots.txt ei saatavilla ({exc}); nouto ohitettu varmuuden vuoksi"

    text, _ = decode_text(data, headers.get_content_charset())
    parser = RobotFileParser()
    parser.parse(text.splitlines())
    if parser.can_fetch(USER_AGENT, url):
        return True, "robots.txt sallii noudon"
    return False, "robots.txt kieltää noudon"


def _fail_web(result: WebResult, note: str) -> WebResult:
    """Merkitse verkkonouto epäonnistuneeksi."""
    result.status = "epaonnistui"
    result.notes.append(note)
    return result


def fetch_web(url: str, allow_private: bool = False) -> WebResult:
    """Nouda verkkolähde, tarkista robots.txt ja pura teksti."""
    result = WebResult()

    try:
        validate_public_url(url, allow_private)
    except ValueError as exc:
        return _fail_web(result, str(exc))

    allowed, robots_note = check_robots(url, allow_private)
    result.notes.append(robots_note)
    if not allowed:
        result.status = "epaonnistui"
        return result

    try:
        _, final_url, headers, data = _http_get(url, allow_private, MAX_DOWNLOAD_BYTES)
    except HTTPError as exc:
        note = f"HTTP {exc.code} {exc.reason}"
        if exc.code in (401, 403):
            note += " (kirjautuminen tai pääsy estetty)"
        return _fail_web(result, note)
    except ValueError as exc:
        return _fail_web(result, str(exc))
    except (URLError, TimeoutError, OSError) as exc:
        return _fail_web(result, f"noutovirhe: {exc}")

    content_type, charset = _content_type(headers)
    if content_type in ("text/html", "application/xhtml+xml"):
        result.format = "html"
        result.suffix = ".html"
    elif content_type == "text/plain":
        result.format = "txt"
        result.suffix = ".txt"
    else:
        return _fail_web(result, f"sisältötyyppiä {content_type!r} ei tueta")

    result.final_url = final_url
    if final_url.rstrip("/") != url.rstrip("/"):
        result.notes.append(f"uudelleenohjattu osoitteeseen {final_url}")

    result.data = data
    result.sha256 = sha256_bytes(data)
    result.charset = charset

    text, encoding = decode_text(data, charset)
    if result.format == "html":
        extraction = extract_html_text(text, encoding)
        result.title = title_from_html(text)
    else:
        extraction = ExtractionResult()
        extraction.text = normalize_text(text)
        extraction.pages = 1
        extraction.extractor = f"urllib ({encoding})"
        extraction.status = _status_for_text(extraction.text, extraction.notes)

    result.text = extraction.text
    result.status = extraction.status
    result.extractor = f"urllib + {extraction.extractor}"
    result.notes.extend(extraction.notes)
    return result


def read_urls(path: Path) -> list[str]:
    """Lue URL-luettelo, ohita tyhjät rivit ja kommentit."""
    if not path.is_file():
        return []
    text, _ = read_text_with_fallback(path)
    urls = []
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            urls.append(line)
    return urls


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
    """Muodosta tai päivitä yksi tiedostolähteen rekisterimerkintä."""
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


def make_web_entry(
    existing: dict | None,
    source_id: str,
    url: str,
    web: WebResult,
    snapshot_local: str | None,
    extracted_local: str | None,
    today: str,
) -> dict:
    """Muodosta tai päivitä yksi verkkolähteen rekisterimerkintä."""
    existing = existing or {}
    changed = not existing or existing.get("original_sha256") != web.sha256

    entry = {
        "source_id": source_id,
        "type": "web",
        "format": web.format,
        "title": web.title or existing.get("title") or title_from_url(url),
        "author": existing.get("author"),
        "publisher": existing.get("publisher"),
        "license": existing.get("license"),
        "original_location": url,
        "retrieved_at": today if changed else existing.get("retrieved_at"),
        "published_at": existing.get("published_at"),
        "original_sha256": web.sha256,
        "snapshot_local": snapshot_local,
        "extracted_local": extracted_local,
        "extractor": web.extractor,
        "extraction_status": web.status,
        "quality_notes": merge_notes(existing.get("quality_notes"), web.notes),
        "review_status": "tarkistamatta" if changed else existing.get("review_status", "tarkistamatta"),
        "public_citation": bool(existing.get("public_citation", False)),
    }

    for key, value in existing.items():
        if key not in SOURCE_FIELDS:
            entry[key] = value

    return entry


def make_web_failure_entry(
    existing: dict | None,
    source_id: str,
    url: str,
    notes: list[str],
    today: str,
) -> dict:
    """Muodosta epäonnistunut verkkolähde tai päivitä olemassa olevaa."""
    existing = existing or {}
    if existing:
        existing["extraction_status"] = "epaonnistui"
        existing["quality_notes"] = merge_notes(existing.get("quality_notes"), notes)
        return existing

    return {
        "source_id": source_id,
        "type": "web",
        "format": "html",
        "title": title_from_url(url),
        "author": None,
        "publisher": None,
        "license": None,
        "original_location": url,
        "retrieved_at": today,
        "published_at": None,
        "original_sha256": None,
        "snapshot_local": None,
        "extracted_local": None,
        "extractor": "",
        "extraction_status": "epaonnistui",
        "quality_notes": merge_notes(None, notes),
        "review_status": "tarkistamatta",
        "public_citation": False,
    }


def write_text_atomic(path: Path, content: str) -> None:
    """Kirjoita tiedosto atomisesti."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    temporary.replace(path)


def write_bytes_atomic(path: Path, data: bytes) -> None:
    """Kirjoita tavut tiedostoon atomisesti."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)


def archive_extracted(path: Path, source_id: str, old_sha256: str) -> Path:
    """Arkistoi edellinen purettu teksti ennen ylikirjoitusta."""
    archive_dir = path.parent / "versiot"
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_path = archive_dir / f"{source_id}-{old_sha256[:8]}.txt"
    if path.exists() and not archive_path.exists():
        shutil.copy2(path, archive_path)
    return archive_path


def _local_exists(course_dir: Path, relative: str | None) -> bool:
    """Tarkista, onko rekisteriin merkitty paikallinen tiedosto olemassa."""
    if not relative:
        return False
    return (course_dir / relative).is_file()


def extractor_versions() -> list[str]:
    """Kerää poimijoiden versiot raporttia varten.

    Versiot luetaan pakettien metatiedoista, jotta raskaita kirjastoja
    (pypdf, python-docx) ei tarvitse ladata pelkän raportin takia.
    """
    versions = [f"extract_sources.py {TOOL_VERSION}", "urllib (stdlib)"]
    for package, label in (("pypdf", "pypdf"), ("python-docx", "python-docx")):
        try:
            versions.append(f"{label} {version(package)}")
        except PackageNotFoundError:
            versions.append(f"{label} puuttuu")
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
    web_count = sum(1 for result in results if result.get("kind") == "web")
    lines = [
        f"# Poimintaraportti – {course_id}",
        "",
        f"- Päiväys: {today}",
        f"- Työkalu: {', '.join(versions)}",
        f"- Tila: {'DRY RUN – ei kirjoitettu' if dry_run else 'ajettu'}",
        f"- Lähteitä: {len(results)}",
        f"- Verkkolähteitä: {web_count}",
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
                "| ID | Tyyppi | Kohde | Formaatti | Sivut | Merkit | Tila | Toimenpide |",
                "| :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |",
            ]
        )
        for result in results:
            lines.append(
                "| {source_id} | {kind} | `{location}` | {format} | {pages} | {chars} | `{status}` | {action} |".format(
                    **result
                )
            )
    else:
        lines.append("Ei lähteitä kansiossa `lahteet/alkuperaiset/` eikä `lahteet/urlit.txt`-tiedostossa.")

    lines.extend(["", "## Yksityiskohdat", ""])
    for result in results:
        lines.extend(
            [
                f"### {result['source_id']} – {result['location']}",
                "",
                f"- Tyyppi: {result.get('kind', 'file')}",
                f"- Kohde: `{result['location']}`",
                f"- Snapshot: {('`' + result['snapshot']) + '`' if result.get('snapshot') else '–'}",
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
            "Tämä raportti, purettu teksti ja snapshotit ovat yksityisiä. Ne eivät kuulu julkiseen sivustoon eivätkä git-repoon.",
            "",
        ]
    )
    return "\n".join(lines)


def _file_result(
    source_id: str,
    location: str,
    format_name: str,
    pages: int,
    chars: int,
    status: str,
    action: str,
    notes: str,
    extracted: str,
) -> dict:
    """Muodosta raportin tulosrivi tiedostolähteelle."""
    return {
        "source_id": source_id,
        "kind": "file",
        "location": location,
        "format": format_name,
        "pages": pages,
        "chars": chars,
        "status": status,
        "action": action,
        "notes": notes,
        "extracted": extracted,
        "snapshot": "",
    }


def _web_result(
    entry: dict,
    action: str,
    pages: int = 0,
    chars: int = 0,
    notes: str | None = None,
) -> dict:
    """Muodosta raportin tulosrivi verkkolähteelle."""
    return {
        "source_id": entry.get("source_id", "?"),
        "kind": "web",
        "location": entry.get("original_location", ""),
        "format": entry.get("format", "html"),
        "pages": pages,
        "chars": chars,
        "status": entry.get("extraction_status", "tuntematon"),
        "action": action,
        "notes": entry.get("quality_notes", "") if notes is None else notes,
        "extracted": entry.get("extracted_local") or "",
        "snapshot": entry.get("snapshot_local") or "",
    }


def process_web_sources(
    urls: list[str],
    sources: list[dict],
    course_dir: Path,
    extracted_dir: Path,
    today: str,
    force: bool,
    dry_run: bool,
    allow_private: bool,
) -> tuple[list[dict], bool]:
    """Nouda ja rekisteröi verkkolähteet."""
    results: list[dict] = []
    changed = False
    seen: set[str] = set()

    for raw_url in urls:
        url = raw_url.strip()
        if not url or url in seen:
            continue
        seen.add(url)

        existing = find_source(sources, url)
        if existing and existing.get("type") != "web":
            continue

        # Säilytä jo onnistunut nouto ilman --force-lipun pakottamaa uutta pyyntöä.
        if (
            existing
            and not force
            and existing.get("extraction_status") != "epaonnistui"
            and _local_exists(course_dir, existing.get("snapshot_local"))
        ):
            text = ""
            if _local_exists(course_dir, existing.get("extracted_local")):
                try:
                    text = (course_dir / existing["extracted_local"]).read_text(encoding="utf-8")
                except OSError:
                    text = ""
            results.append(
                _web_result(
                    existing,
                    action="säilytetty",
                    pages=_count_pages(text),
                    chars=len(text),
                )
            )
            continue

        source_id = existing["source_id"] if existing else f"SRC-{next_source_number(sources):04d}"

        try:
            web = fetch_web(url, allow_private)
        except Exception as exc:  # yksi epäonnistunut URL ei kaada koko ajoa
            web = WebResult()
            web.notes.append(f"noutovirhe: {exc}")

        if web.status == "epaonnistui":
            entry = make_web_failure_entry(existing, source_id, url, web.notes, today)
            if existing is None:
                sources.append(entry)
            else:
                sources[sources.index(existing)] = entry
            changed = True
            results.append(_web_result(entry, action="virhe"))
            continue

        snapshot_local = f"lahteet/snapshots/{source_id}-{web.sha256[:8]}{web.suffix}"
        snapshot_path = course_dir / snapshot_local
        extracted_path = extracted_dir / f"{source_id}.txt"
        extracted_local = extracted_path.relative_to(course_dir).as_posix() if web.text else None

        old_sha256 = existing.get("original_sha256") if existing else None
        if (
            not dry_run
            and old_sha256
            and old_sha256 != web.sha256
            and extracted_path.is_file()
        ):
            archive_extracted(extracted_path, source_id, old_sha256)

        if not dry_run:
            write_bytes_atomic(snapshot_path, web.data)
            if web.text:
                write_text_atomic(extracted_path, web.text + "\n")

        entry = make_web_entry(
            existing=existing,
            source_id=source_id,
            url=url,
            web=web,
            snapshot_local=snapshot_local if web.data else None,
            extracted_local=extracted_local,
            today=today,
        )

        if existing is None:
            sources.append(entry)
            action = "uusi"
        else:
            sources[sources.index(existing)] = entry
            if force and old_sha256 == web.sha256:
                action = "uudelleenpoimittu"
            else:
                action = "päivitetty"

        changed = True
        results.append(
            _web_result(
                entry,
                action=action,
                pages=web.pages,
                chars=len(web.text),
            )
        )

    return results, changed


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
                    _file_result(
                        source_id=source_id,
                        location=relative,
                        format_name=format_name,
                        pages=_count_pages(text),
                        chars=len(text),
                        status=existing.get("extraction_status", "tuntematon"),
                        action="säilytetty",
                        notes=existing.get("quality_notes", ""),
                        extracted=existing.get("extracted_local", ""),
                    )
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
            _file_result(
                source_id=source_id,
                location=relative,
                format_name=entry["format"],
                pages=result.pages,
                chars=len(result.text),
                status=result.status,
                action=action,
                notes=entry["quality_notes"],
                extracted=extracted_relative or "",
            )
        )

    urls_path = course_dir / URLS_FILE
    urls = read_urls(urls_path)
    urls.extend(getattr(args, "url", None) or [])
    web_results, web_changed = process_web_sources(
        urls=urls,
        sources=sources,
        course_dir=course_dir,
        extracted_dir=extracted_dir,
        today=today,
        force=args.force,
        dry_run=args.dry_run,
        allow_private=bool(getattr(args, "allow_private", False)),
    )
    results.extend(web_results)
    changed = changed or web_changed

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
            _file_result(
                source_id=source.get("source_id", "?"),
                location=location,
                format_name=source.get("format", "?"),
                pages=0,
                chars=0,
                status="epaonnistui",
                action="puuttuu",
                notes="alkuperäinen tiedosto puuttuu",
                extracted=source.get("extracted_local") or "",
            )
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
        "web": sum(1 for result in results if result.get("kind") == "web"),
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
    print(f"  Verkkolähteitä:  {summary['web']}")
    print(f"  Uusia:           {summary['new']}")
    print(f"  Päivitettyjä:    {summary['updated']}")
    print(f"  Säilytettyjä:    {summary['kept']}")
    print(f"  Puuttuvia:       {summary['missing']}")
    print(f"  Epäonnistuneita: {summary['failed']}")
    print(f"  Raportti:        {summary['report']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
