"""Testit extract_sources.py-työkalun verkkonoudolle.

Testit käynnistävät paikallisen fixture-palvelimen localhost-osoitteeseen.
Ulkoista verkkoa ei käytetä, joten testit toimivat CI:ssä.
"""

from __future__ import annotations

import http.server
import json
import os
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.parse import urlsplit

SCRIPT = Path(__file__).resolve().parents[1] / "extract_sources.py"
COURSE = "test-course"

DEFAULT_PAGE = (
    "<html><head><title>Testisivu</title><style>.x{color:red}</style></head>"
    "<body><h1>Otsikko</h1>"
    "<p>Testisivun sisältö on riittävän pitkä, jotta poiminta onnistuu.</p>"
    "<script>salainen skripti</script></body></html>"
)
NEW_PAGE = (
    "<html><head><title>Uusi versio</title></head>"
    "<body><p>Toinen versio korvaa ensimmäisen sisällön kokonaan.</p></body></html>"
)


class _DualStackServer(http.server.ThreadingHTTPServer):
    """Kuuntele sekä IPv6- että IPv4-loopbackia, jotta localhost toimii nopeasti."""

    address_family = socket.AF_INET6

    def server_bind(self) -> None:
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        socketserver.TCPServer.server_bind(self)
        self.server_name = "localhost"
        self.server_port = self.server_address[1]


class _FixtureHandler(http.server.BaseHTTPRequestHandler):
    """Tarjoilee testisivut, robots.txt-tiedoston ja virhetilanteet."""

    robots = "User-agent: *\nDisallow: /blocked\n"
    robots_status = 200
    page_html = DEFAULT_PAGE
    page_requests = 0
    robots_requests = 0

    def log_message(self, *args) -> None:  # noqa: ANN002
        """Älä tulosta access-lokia testiajoon."""
        return

    def do_GET(self) -> None:  # noqa: N802
        path = urlsplit(self.path).path
        if path == "/robots.txt":
            type(self).robots_requests += 1
            self._send(type(self).robots_status, type(self).robots, "text/plain; charset=utf-8")
        elif path == "/page.html":
            type(self).page_requests += 1
            self._send(200, type(self).page_html, "text/html; charset=utf-8")
        elif path == "/plain.txt":
            type(self).page_requests += 1
            self._send(200, "Pelkkää tekstiä verkosta. Tämä riittää poimintaan.", "text/plain; charset=utf-8")
        elif path == "/empty.html":
            type(self).page_requests += 1
            self._send(200, "<html><head></head><body></body></html>", "text/html; charset=utf-8")
        elif path == "/data.json":
            type(self).page_requests += 1
            self._send(200, '{"avain": "arvo"}', "application/json; charset=utf-8")
        elif path == "/blocked":
            type(self).page_requests += 1
            self._send(200, "<html><title>Estetty</title><body>Ei pitäisi noutaa.</body></html>", "text/html; charset=utf-8")
        elif path == "/missing":
            type(self).page_requests += 1
            self._send(404, "ei löydy", "text/plain; charset=utf-8")
        elif path == "/error":
            type(self).page_requests += 1
            self._send(500, "palvelinvirhe", "text/plain; charset=utf-8")
        elif path == "/redirect":
            type(self).page_requests += 1
            self.send_response(302)
            self.send_header("Location", "/page.html")
            self.end_headers()
        else:
            self._send(404, "tuntematon polku", "text/plain; charset=utf-8")

    def _send(self, status: int, body: str, content_type: str) -> None:
        """Kirjoita yksinkertainen vastaus."""
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class WebFetchTest(unittest.TestCase):
    """Varmistaa verkkolähteiden noudon, robots-tarkistuksen ja snapshotit."""

    @classmethod
    def setUpClass(cls) -> None:
        try:
            cls.server = _DualStackServer(("::", 0), _FixtureHandler)
        except OSError:
            cls.server = http.server.ThreadingHTTPServer(("localhost", 0), _FixtureHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def setUp(self) -> None:
        _FixtureHandler.robots = "User-agent: *\nDisallow: /blocked\n"
        _FixtureHandler.robots_status = 200
        _FixtureHandler.page_html = DEFAULT_PAGE
        _FixtureHandler.page_requests = 0
        _FixtureHandler.robots_requests = 0

        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.course_dir = self.root / "tuotanto" / "kurssit" / COURSE
        self.originals = self.course_dir / "lahteet" / "alkuperaiset"
        self.originals.mkdir(parents=True)
        self.registry_path = self.course_dir / "lahteet" / "lahderekisteri.json"
        self.snapshots = self.course_dir / "lahteet" / "snapshots"
        self.extracted_dir = self.course_dir / "lahteet" / "kasitellyt"
        self.base_url = f"http://localhost:{self.port}"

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

    def read_registry(self) -> dict:
        """Lue lähderekisteri."""
        return json.loads(self.registry_path.read_text(encoding="utf-8"))

    def source(self, source_id: str = "SRC-0001") -> dict:
        """Hae rekisteristä yksi lähde."""
        for source in self.read_registry()["sources"]:
            if source["source_id"] == source_id:
                return source
        self.fail(f"Lähdettä {source_id} ei löytynyt rekisteristä")

    def test_fetches_page_and_saves_snapshot(self) -> None:
        url = f"{self.base_url}/page.html"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Verkkolähteitä:  1", result.stdout)

        source = self.source()
        self.assertEqual(source["type"], "web")
        self.assertEqual(source["format"], "html")
        self.assertEqual(source["title"], "Testisivu")
        self.assertEqual(source["original_location"], url)
        self.assertEqual(source["extraction_status"], "onnistui")
        self.assertEqual(len(source["original_sha256"]), 64)
        self.assertIn("robots.txt sallii noudon", source["quality_notes"])

        snapshot = self.course_dir / source["snapshot_local"]
        self.assertTrue(snapshot.is_file())
        self.assertIn("Testisivun sisältö", snapshot.read_text(encoding="utf-8"))

        extracted = self.course_dir / source["extracted_local"]
        self.assertTrue(extracted.is_file())
        text = extracted.read_text(encoding="utf-8")
        self.assertIn("Testisivun sisältö", text)
        self.assertNotIn("salainen skripti", text)

    def test_reads_urls_from_urlit_file(self) -> None:
        url = f"{self.base_url}/page.html"
        urls_path = self.course_dir / "lahteet" / "urlit.txt"
        urls_path.write_text("# kommentti\n\n" + url + "\n", encoding="utf-8")

        result = self.run_tool("--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.source()["original_location"], url)

    def test_duplicate_url_is_fetched_once(self) -> None:
        url = f"{self.base_url}/page.html"
        result = self.run_tool("--url", url, "--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.read_registry()["sources"]), 1)
        self.assertEqual(_FixtureHandler.page_requests, 1)

    def test_robots_disallow_blocks_fetch(self) -> None:
        url = f"{self.base_url}/blocked"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertIn("robots.txt kieltää noudon", source["quality_notes"])
        self.assertEqual(_FixtureHandler.page_requests, 0)
        self.assertEqual(list(self.snapshots.glob("SRC-0001-*")), [])

    def test_robots_server_error_blocks_fetch(self) -> None:
        _FixtureHandler.robots_status = 500
        url = f"{self.base_url}/page.html"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertIn("robots.txt ei saatavilla", source["quality_notes"])
        self.assertEqual(_FixtureHandler.page_requests, 0)

    def test_missing_robots_allows_fetch(self) -> None:
        _FixtureHandler.robots_status = 404
        url = f"{self.base_url}/page.html"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "onnistui")
        self.assertIn("robots.txt ei löytynyt", source["quality_notes"])
        self.assertEqual(_FixtureHandler.page_requests, 1)

    def test_http_error_is_reported(self) -> None:
        url = f"{self.base_url}/missing"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertIn("HTTP 404", source["quality_notes"])
        self.assertIsNone(source["original_sha256"])
        self.assertIsNone(source["snapshot_local"])
        self.assertIn("Epäonnistuneita: 1", result.stdout)

    def test_server_error_is_reported(self) -> None:
        url = f"{self.base_url}/error"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertIn("HTTP 500", source["quality_notes"])

    def test_unsupported_content_type_is_reported(self) -> None:
        url = f"{self.base_url}/data.json"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertIn("sisältötyyppiä", source["quality_notes"])
        self.assertEqual(list(self.snapshots.glob("SRC-0001-*")), [])

    def test_redirect_is_followed_and_reported(self) -> None:
        url = f"{self.base_url}/redirect"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "onnistui")
        self.assertEqual(source["title"], "Testisivu")
        self.assertIn("uudelleenohjattu osoitteeseen", source["quality_notes"])

    def test_web_source_is_idempotent(self) -> None:
        url = f"{self.base_url}/page.html"
        first = self.run_tool("--url", url, "--allow-private")
        self.assertEqual(first.returncode, 0, first.stderr)
        before = self.registry_path.read_text(encoding="utf-8")
        self.assertEqual(_FixtureHandler.page_requests, 1)

        second = self.run_tool("--url", url, "--allow-private")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("Säilytettyjä:    1", second.stdout)
        self.assertEqual(self.registry_path.read_text(encoding="utf-8"), before)
        self.assertEqual(_FixtureHandler.page_requests, 1)
        self.assertEqual(_FixtureHandler.robots_requests, 1)

    def test_force_refetches_and_keeps_snapshot_versions(self) -> None:
        url = f"{self.base_url}/page.html"
        first = self.run_tool("--url", url, "--allow-private")
        self.assertEqual(first.returncode, 0, first.stderr)
        old_sha256 = self.source()["original_sha256"]

        _FixtureHandler.page_html = NEW_PAGE
        second = self.run_tool("--url", url, "--allow-private", "--force")

        self.assertEqual(second.returncode, 0, second.stderr)
        source = self.source()
        self.assertEqual(source["title"], "Uusi versio")
        self.assertNotEqual(source["original_sha256"], old_sha256)

        snapshots = sorted(self.snapshots.glob("SRC-0001-*.html"))
        self.assertEqual(len(snapshots), 2)

        archive = self.extracted_dir / "versiot" / f"SRC-0001-{old_sha256[:8]}.txt"
        self.assertTrue(archive.is_file())
        self.assertIn("Testisivun sisältö", archive.read_text(encoding="utf-8"))
        self.assertIn("Toinen versio", (self.course_dir / source["extracted_local"]).read_text(encoding="utf-8"))

    def test_plain_text_url(self) -> None:
        url = f"{self.base_url}/plain.txt"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["format"], "txt")
        self.assertEqual(source["extraction_status"], "onnistui")
        self.assertTrue(source["snapshot_local"].endswith(".txt"))
        self.assertIn("Pelkkää tekstiä", (self.course_dir / source["extracted_local"]).read_text(encoding="utf-8"))

    def test_empty_page_requires_review(self) -> None:
        url = f"{self.base_url}/empty.html"
        result = self.run_tool("--url", url, "--allow-private")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "vaatii_tarkistuksen")
        self.assertIsNone(source["extracted_local"])
        self.assertTrue((self.course_dir / source["snapshot_local"]).is_file())

    def test_private_url_is_rejected_without_test_flag(self) -> None:
        url = f"{self.base_url}/page.html"
        result = self.run_tool("--url", url)

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertIn("localhost", source["quality_notes"])
        self.assertEqual(_FixtureHandler.page_requests, 0)

    def test_invalid_scheme_is_rejected(self) -> None:
        result = self.run_tool("--url", "file:///etc/passwd")

        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.source()
        self.assertEqual(source["extraction_status"], "epaonnistui")
        self.assertIn("vain http", source["quality_notes"])


if __name__ == "__main__":
    unittest.main()
