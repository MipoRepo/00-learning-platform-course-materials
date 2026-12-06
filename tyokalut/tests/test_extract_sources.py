"""Testit extract_sources.py-työkalulle.

Testit rakentavat väliaikaisen kurssikansion ja ajavat työkalun
aliprosessina, jotta komentorivin käyttäytyminen tulee testattua.

PDF-fixture rakennetaan käsin, jotta testit eivät tarvitse verkkoa
eivätkä raskaita PDF-kirjastoja.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "extract_sources.py"
COURSE = "test-course"


def build_minimal_pdf(text: str) -> bytes:
    """Rakenna pieni yksisivuinen PDF, jossa on tekstiä."""
    content = f"BT /F1 24 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"\nendstream",
    ]

    out = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = []
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode("ascii") + obj + b"\nendobj\n"

    xref_position = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode("ascii")
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode("ascii")
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_position}\n%%EOF\n"
    ).encode("ascii")
    return bytes(out)


class ExtractSourcesTest(unittest.TestCase):
    """Varmistaa lähdeputken rekisterin ja puretun tekstin."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.course_dir = self.root / "tuotanto" / "kurssit" / COURSE
        self.originals = self.course_dir / "lahteet" / "alkuperaiset"
        self.originals.mkdir(parents=True)
        self.registry_path = self.course_dir / "lahteet" / "lahderekisteri.json"
        self.extracted_dir = self.course_dir / "lahteet" / "kasitellyt"

    def tearDown(self) -> None:
        self.tmp.cleanup()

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
            "--course",
            COURSE,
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

    def write_original(self, name: str, content: str | bytes) -> Path:
        """Kirjoita lähdetiedosto alkuperaiset-kansioon."""
        path = self.originals / name
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def read_registry(self) -> dict:
        """Lue lähderekisteri."""
        return json.loads(self.registry_path.read_text(encoding="utf-8"))

    def source(self, source_id: str = "SRC-0001") -> dict:
        """Hae rekisteristä yksi lähde."""
        for source in self.read_registry()["sources"]:
            if source["source_id"] == source_id:
                return source
        self.fail(f"Lähdettä {source_id} ei löytynyt rekisteristä")

    def test_extracts_txt_and_registers_source(self) -> None:
        self.write_original("muistiinpanot.txt", "Ensimmäinen rivi.\nToinen rivi.\n")
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Poiminta valmis", result.stdout)

        registry = self.read_registry()
        self.assertEqual(registry["course_id"], COURSE)
        self.assertEqual(len(registry["sources"]), 1)

        source = self.source()
        self.assertEqual(source["source_id"], "SRC-0001")
        self.assertEqual(source["type"], "file")
        self.assertEqual(source["format"], "txt")
        self.assertEqual(source["extraction_status"], "onnistui")
        self.assertEqual(source["review_status"], "tarkistamatta")
        self.assertFalse(source["public_citation"])
        self.assertEqual(len(source["original_sha256"]), 64)

        extracted = self.extracted_dir / "SRC-0001.txt"
        self.assertTrue(extracted.is_file())
        self.assertIn("Ensimmäinen rivi.", extracted.read_text(encoding="utf-8"))

        report = self.extracted_dir / "poimintaraportti.md"
        self.assertTrue(report.is_file())
        self.assertIn("SRC-0001", report.read_text(encoding="utf-8"))

    def test_extracts_markdown(self) -> None:
        self.write_original("ohje.md", "# Otsikko\n\nLeipätekstiä markdownista.\n")
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["format"], "md")
        self.assertEqual(source["extraction_status"], "onnistui")
        extracted = (self.extracted_dir / "SRC-0001.txt").read_text(encoding="utf-8")
        self.assertIn("# Otsikko", extracted)

    def test_extracts_pdf_with_pages(self) -> None:
        self.write_original("artikkeli.pdf", build_minimal_pdf("Hello PDF text"))
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["format"], "pdf")
        self.assertEqual(source["extraction_status"], "onnistui")
        self.assertIn("pypdf", source["extractor"])

        extracted = (self.extracted_dir / "SRC-0001.txt").read_text(encoding="utf-8")
        self.assertIn("--- sivu 1 ---", extracted)
        self.assertIn("Hello PDF text", extracted)

    def test_extracts_docx(self) -> None:
        import docx

        document = docx.Document()
        document.add_paragraph("DOCX-dokumentin ensimmäinen kappale.")
        document.add_paragraph("Toinen kappale.")
        path = self.originals / "muistio.docx"
        document.save(str(path))

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["format"], "docx")
        self.assertEqual(source["extraction_status"], "onnistui")
        self.assertIn("python-docx", source["extractor"])

        extracted = (self.extracted_dir / "SRC-0001.txt").read_text(encoding="utf-8")
        self.assertIn("DOCX-dokumentin ensimmäinen kappale.", extracted)

    def test_extracts_local_html(self) -> None:
        self.write_original(
            "sivu.html",
            "<html><head><style>p{color:red}</style></head>"
            "<body><h1>Otsikko</h1><p>HTML-sivun teksti.</p>"
            "<script>alert('älä näy')</script></body></html>",
        )
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["format"], "html")
        self.assertEqual(source["extraction_status"], "onnistui")
        extracted = (self.extracted_dir / "SRC-0001.txt").read_text(encoding="utf-8")
        self.assertIn("HTML-sivun teksti.", extracted)
        self.assertNotIn("älä näy", extracted)

    def test_unsupported_format_is_marked_failed(self) -> None:
        self.write_original("esitys.rtf", "{\\rtf1 epätuettu}")
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertEqual(source["format"], "rtf")
        self.assertIn("ei tueta", source["quality_notes"])
        self.assertIn("Epäonnistuneita: 1", result.stdout)

    def test_missing_file_is_marked_missing(self) -> None:
        path = self.write_original("katoava.txt", "Tämä tiedosto poistetaan myöhemmin.")
        self.assertEqual(self.run_tool().returncode, 0)
        path.unlink()

        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertIn("alkuperäinen tiedosto puuttuu", source["quality_notes"])
        self.assertIn("Puuttuvia:       1", result.stdout)

    def test_second_run_keeps_unchanged_source(self) -> None:
        self.write_original("pysyva.txt", "Sisältö pysyy samana toisella ajolla.")
        first = self.run_tool()
        self.assertEqual(first.returncode, 0, first.stderr)
        before = self.registry_path.read_text(encoding="utf-8")

        second = self.run_tool()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("Säilytettyjä:    1", second.stdout)
        self.assertEqual(self.registry_path.read_text(encoding="utf-8"), before)

    def test_force_reextracts_unchanged_source(self) -> None:
        self.write_original("pakko.txt", "Sisältö poimitaan uudelleen pakolla.")
        self.assertEqual(self.run_tool().returncode, 0)

        result = self.run_tool("--force")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Päivitettyjä:    1", result.stdout)
        self.assertFalse((self.extracted_dir / "versiot").exists())

    def test_dry_run_writes_nothing(self) -> None:
        self.write_original("kuiva.txt", "Dry run ei saa kirjoittaa tiedostoja.")

        result = self.run_tool("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("DRY RUN", result.stdout)
        self.assertFalse(self.registry_path.exists())
        self.assertFalse((self.extracted_dir / "SRC-0001.txt").exists())
        self.assertFalse((self.extracted_dir / "poimintaraportti.md").exists())

    def test_dry_run_does_not_archive_previous_version(self) -> None:
        path = self.write_original("muuttuva.txt", "Ensimmäinen versio tekstistä.")
        self.assertEqual(self.run_tool().returncode, 0)
        before = self.registry_path.read_text(encoding="utf-8")

        path.write_text("Toinen versio tekstistä.", encoding="utf-8")
        result = self.run_tool("--dry-run")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.extracted_dir / "versiot").exists())
        self.assertEqual(self.registry_path.read_text(encoding="utf-8"), before)

    def test_preserves_manual_metadata_and_archives_old_version(self) -> None:
        path = self.write_original("muokattava.txt", "Ensimmäinen versio tekstistä.")
        self.assertEqual(self.run_tool().returncode, 0)

        registry = self.read_registry()
        entry = registry["sources"][0]
        old_sha256 = entry["original_sha256"]
        entry["license"] = "CC BY 4.0"
        entry["author"] = "Testaaja"
        entry["public_citation"] = True
        entry["review_status"] = "ihminen_tarkistanut"
        entry["erillinen_kentta"] = "säilyy"
        self.registry_path.write_text(
            json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        path.write_text("Toinen versio tekstistä, pidempi kuin ensimmäinen.", encoding="utf-8")
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["license"], "CC BY 4.0")
        self.assertEqual(source["author"], "Testaaja")
        self.assertTrue(source["public_citation"])
        self.assertEqual(source["review_status"], "tarkistamatta")
        self.assertEqual(source["erillinen_kentta"], "säilyy")
        self.assertNotEqual(source["original_sha256"], old_sha256)

        archive = self.extracted_dir / "versiot" / f"SRC-0001-{old_sha256[:8]}.txt"
        self.assertTrue(archive.is_file())
        self.assertIn("Ensimmäinen versio", archive.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
