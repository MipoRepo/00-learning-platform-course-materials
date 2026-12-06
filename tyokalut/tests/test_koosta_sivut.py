"""Testit koosta_sivut.py-työkalulle.

Testit rakentavat väliaikaisen hub-rakenteen ja ajavat työkalun
aliprosessina. Ne eivät käytä verkkoa.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "koosta_sivut.py"
HASH = "a" * 64


def make_source(
    source_id: str,
    *,
    public: bool = False,
    title: str | None = None,
    source_type: str = "web",
    location: str | None = None,
    review_status: str = "tarkistamatta",
    license_text: str | None = "CC BY 4.0",
) -> dict:
    """Muodosta yksi lähderekisterin merkintä."""
    return {
        "source_id": source_id,
        "type": source_type,
        "format": "html" if source_type == "web" else "pdf",
        "title": title if title is not None else f"Lähde {source_id}",
        "author": "Tekijä",
        "publisher": "Julkaisija",
        "license": license_text,
        "original_location": location
        if location is not None
        else f"https://example.com/{source_id.lower()}",
        "retrieved_at": "2026-12-06",
        "published_at": None,
        "original_sha256": HASH,
        "snapshot_local": f"lahteet/snapshots/{source_id}.html",
        "extracted_local": f"lahteet/kasitellyt/{source_id}.txt",
        "extractor": "testi",
        "extraction_status": "onnistui",
        "quality_notes": "yksityinen huomio",
        "review_status": review_status,
        "public_citation": public,
    }


class KoostaSivutTest(unittest.TestCase):
    """Varmistaa katalogin, julkiset lähdeluettelot ja check-tilan."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.courses_root = self.root / "tuotanto" / "kurssit"
        self.public_root = self.root / "docs" / "kurssit"
        self.courses_root.mkdir(parents=True)
        self.public_root.mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write_course(
        self,
        course_id: str,
        *,
        title: str = "Testikurssi",
        status: str = "luonnos",
        level: str = "B1-C2",
        languages: list[str] | None = None,
        updated: str = "2026-12-06",
        sources: list[dict] | None = None,
        registry_updated: str = "2026-12-06",
        public_index: bool = True,
    ) -> Path:
        """Luo kurssin metadata-, rekisteri- ja julkisen sivun."""
        course_dir = self.courses_root / course_id
        sources_dir = course_dir / "lahteet"
        sources_dir.mkdir(parents=True)

        metadata = {
            "course_id": course_id,
            "title": title,
            "status": status,
            "language": "fi",
            "languages": languages if languages is not None else ["fi", "en"],
            "default_language": "fi",
            "level": level,
            "updated": updated,
            "source_registry": "lahteet/lahderekisteri.json",
        }
        (course_dir / "tuotanto.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        registry = {
            "registry_version": "1.0",
            "course_id": course_id,
            "updated": registry_updated,
            "sources": sources or [],
        }
        (sources_dir / "lahderekisteri.json").write_text(
            json.dumps(registry, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        if public_index:
            public_dir = self.public_root / course_id
            public_dir.mkdir(parents=True, exist_ok=True)
            (public_dir / "index.md").write_text(
                f"# {title}\n\nKurssisivu.\n",
                encoding="utf-8",
            )

        return course_dir

    def run_tool(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja työkalu väliaikaisessa juuressa."""
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        command = [
            sys.executable,
            str(SCRIPT),
            "--root",
            str(self.root),
            *args,
        ]
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            check=False,
        )

    def catalog_path(self) -> Path:
        """Katalogisivun polku."""
        return self.public_root / "index.md"

    def sources_path(self, course_id: str = "alpha") -> Path:
        """Kurssin julkisen lähdeluettelon polku."""
        return self.public_root / course_id / "lahteet.md"

    def test_generates_catalog_and_public_sources(self) -> None:
        self.write_course(
            "alpha",
            title="Testikurssi",
            sources=[
                make_source(
                    "SRC-0002",
                    public=True,
                    title="Web lähde",
                    location="https://example.com/julkinen?sivu=1",
                    review_status="ihminen_tarkistanut",
                ),
                make_source(
                    "SRC-0001",
                    public=True,
                    title="Tiedosto lähde",
                    source_type="file",
                    location="lahteet/alkuperaiset/salainen.pdf",
                    review_status="ihminen_tarkistanut",
                ),
                make_source(
                    "SRC-0003",
                    public=False,
                    title="Yksityinen lähde",
                    location="https://example.com/yksityinen",
                ),
            ],
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Päivitetty 2 sivua", result.stdout)

        catalog = self.catalog_path().read_text(encoding="utf-8")
        self.assertIn("# Kurssit", catalog)
        self.assertIn("[Testikurssi](alpha/index.md)", catalog)
        self.assertIn("| B1-C2 | fi, en | [2 kpl](alpha/lahteet.md) | `luonnos` | 6.12.2026 |", catalog)

        public_page = self.sources_path().read_text(encoding="utf-8")
        self.assertIn("# Julkinen lähdeluettelo", public_page)
        self.assertIn("| Lähteitä | 3 |", public_page)
        self.assertIn("| Ihmisen tarkistamia | 2 |", public_page)
        self.assertIn("| Julkisesti viitattavia | 2 |", public_page)
        self.assertIn("Web lähde", public_page)
        self.assertIn("Tiedosto lähde", public_page)
        self.assertIn("[example.com](https://example.com/julkinen?sivu=1)", public_page)
        self.assertNotIn("Yksityinen lähde", public_page)

        # Yksityiset tiedot eivät saa näkyä julkisella sivulla.
        self.assertNotIn("lahteet/alkuperaiset/salainen.pdf", public_page)
        self.assertNotIn(HASH, public_page)
        self.assertNotIn("snapshots/", public_page)
        self.assertNotIn("yksityinen huomio", public_page)

        # Lähteet järjestyvät SRC-numeron mukaan.
        self.assertLess(public_page.index("SRC-0001"), public_page.index("SRC-0002"))

    def test_zero_sources_shows_empty_state(self) -> None:
        self.write_course("alpha")

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        catalog = self.catalog_path().read_text(encoding="utf-8")
        self.assertIn("[0 kpl](alpha/lahteet.md)", catalog)

        public_page = self.sources_path().read_text(encoding="utf-8")
        self.assertIn("| Lähteitä | 0 |", public_page)
        self.assertIn("Ei julkisia lähteitä vielä", public_page)

    def test_public_citation_must_be_boolean_true(self) -> None:
        source = make_source("SRC-0001", public=False, title="Ei julkinen")
        source["public_citation"] = "true"
        self.write_course("alpha", sources=[source])

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        public_page = self.sources_path().read_text(encoding="utf-8")
        self.assertIn("| Julkisesti viitattavia | 0 |", public_page)
        self.assertNotIn("Ei julkinen", public_page)

    def test_is_idempotent(self) -> None:
        self.write_course("alpha", sources=[make_source("SRC-0001", public=True)])

        first = self.run_tool()
        self.assertEqual(first.returncode, 0, first.stderr)

        catalog_before = self.catalog_path().read_bytes()
        sources_before = self.sources_path().read_bytes()

        second = self.run_tool()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("Ei muutoksia.", second.stdout)
        self.assertEqual(self.catalog_path().read_bytes(), catalog_before)
        self.assertEqual(self.sources_path().read_bytes(), sources_before)

    def test_check_passes_when_generated_pages_are_current(self) -> None:
        self.write_course("alpha")

        self.assertEqual(self.run_tool().returncode, 0)
        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ajan tasalla", result.stdout)

    def test_check_detects_manual_change_without_overwriting(self) -> None:
        self.write_course("alpha")
        self.assertEqual(self.run_tool().returncode, 0)

        self.catalog_path().write_text(
            self.catalog_path().read_text(encoding="utf-8") + "\nKäsin lisätty rivi.\n",
            encoding="utf-8",
        )

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("index.md", result.stderr)
        self.assertIn("Käsin lisätty rivi.", self.catalog_path().read_text(encoding="utf-8"))

    def test_check_detects_missing_generated_page(self) -> None:
        self.write_course("alpha")
        self.assertEqual(self.run_tool().returncode, 0)
        self.sources_path().unlink()

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("lahteet.md", result.stderr)
        self.assertFalse(self.sources_path().exists())

    def test_multiple_courses_are_sorted_by_id(self) -> None:
        self.write_course("beta", title="Beta kurssi")
        self.write_course("alpha", title="Alpha kurssi")

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        catalog = self.catalog_path().read_text(encoding="utf-8")
        self.assertLess(catalog.index("Alpha kurssi"), catalog.index("Beta kurssi"))

    def test_markdown_is_escaped(self) -> None:
        self.write_course(
            "alpha",
            title='Kurssi | putki & <tag> "Lainaus"',
            level="A|B",
            sources=[
                make_source(
                    "SRC-0001",
                    public=True,
                    title="Lähde | putki & <b>",
                    location="https://example.com/a(b)|c",
                )
            ],
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        catalog = self.catalog_path().read_text(encoding="utf-8")
        self.assertIn("Kurssi \\| putki &amp; &lt;tag&gt;", catalog)
        self.assertIn("A\\|B", catalog)
        self.assertNotIn("<tag>", catalog)

        public_page = self.sources_path().read_text(encoding="utf-8")
        self.assertIn("Lähde \\| putki &amp; &lt;b&gt;", public_page)
        self.assertIn("%28b%29%7Cc", public_page)
        self.assertNotIn("|c)", public_page)

    def test_missing_title_fails_with_clear_error(self) -> None:
        course_dir = self.write_course("alpha")
        metadata_path = course_dir / "tuotanto.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        del metadata["title"]
        metadata_path.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("title", result.stderr)
        self.assertFalse(self.catalog_path().exists())

    def test_course_id_mismatch_fails(self) -> None:
        course_dir = self.write_course("alpha")
        metadata_path = course_dir / "tuotanto.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata["course_id"] = "beta"
        metadata_path.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("eroavat", result.stderr)

    def test_unknown_status_fails(self) -> None:
        self.write_course("alpha", status="kesken")

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("Tuntematon tila", result.stderr)

    def test_missing_registry_fails(self) -> None:
        course_dir = self.write_course("alpha")
        (course_dir / "lahteet" / "lahderekisteri.json").unlink()

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("Lähderekisteriä ei löytynyt", result.stderr)


if __name__ == "__main__":
    unittest.main()
