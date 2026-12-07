"""Golden-testi build_course_json.py-työkalulle (HUB-052).

Testi kopioi tunnetun fixture-kurssin väliaikaiseen juureen, ajaa
JSON-rakentamisen ja vertaa jokaista generoitua tiedostoa committed
odotusarvoon. Lisäksi testi validoi tuloksen oikeita JSON-skeemoja
vasten, jos ``jsonschema`` on asennettu.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import jsonschema
except ImportError:  # pragma: no cover - riippuu ympäristöstä
    jsonschema = None  # type: ignore[assignment]

SCRIPT = Path(__file__).resolve().parents[1] / "build_course_json.py"
REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "build_course_json"
COURSE = "golden-course"


class BuildCourseJsonGoldenTest(unittest.TestCase):
    """Varmistaa, että tunnettu syöte tuottaa täsmälleen odotetun JSONin."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copytree(
            FIXTURE,
            self.root,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("expected"),
        )
        self.prod = self.root / "tuotanto" / "kurssit" / COURSE

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_tool(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja työkalu fixture-juuressa."""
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

    def generated_files(self) -> dict[str, Path]:
        """Kerää generoidut tiedostot suhteellisina polkuina."""
        result: dict[str, Path] = {}
        for folder in ("sisalto", "validointi"):
            base = self.prod / folder
            if not base.is_dir():
                continue
            for path in sorted(base.rglob("*")):
                if path.is_file():
                    result[path.relative_to(self.prod).as_posix()] = path
        return result

    def expected_files(self) -> dict[str, Path]:
        """Kerää committed odotusarvot suhteellisina polkuina."""
        result: dict[str, Path] = {}
        for folder in ("sisalto", "validointi"):
            base = FIXTURE / "expected" / folder
            for path in sorted(base.rglob("*")):
                if path.is_file():
                    result[path.relative_to(FIXTURE / "expected").as_posix()] = path
        return result

    def test_golden_output_matches_committed_expectation(self) -> None:
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        generated = self.generated_files()
        expected = self.expected_files()
        self.assertEqual(sorted(generated), sorted(expected))

        for relative, expected_path in expected.items():
            self.assertEqual(
                generated[relative].read_bytes(),
                expected_path.read_bytes(),
                f"Tiedosto {relative} eroaa odotetusta.",
            )

    def test_golden_output_is_deterministic(self) -> None:
        first = self.run_tool()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        before = {
            relative: path.read_bytes()
            for relative, path in self.generated_files().items()
        }

        second = self.run_tool()

        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("Ei muutoksia", second.stdout)
        after = {
            relative: path.read_bytes()
            for relative, path in self.generated_files().items()
        }
        self.assertEqual(before, after)

    def test_check_passes_on_golden_output(self) -> None:
        generated = self.run_tool()
        self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ajan tasalla", result.stdout)

    @unittest.skipUnless(jsonschema is not None, "jsonschema ei ole asennettu")
    def test_golden_course_validates_against_actual_schemas(self) -> None:
        generated = self.run_tool()
        self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)

        course_schema = json.loads(
            (REPO_ROOT / "skeemat" / "course.schema.json").read_text(encoding="utf-8")
        )
        lesson_schema = json.loads(
            (REPO_ROOT / "skeemat" / "lesson-detail.schema.json").read_text(encoding="utf-8")
        )

        manifest = json.loads((self.prod / "sisalto" / "course.json").read_text(encoding="utf-8"))
        jsonschema.validate(instance=manifest, schema=course_schema)

        lesson_path = (
            self.prod
            / "sisalto"
            / "fi"
            / "01-perusrakenteet"
            / "01-01-sanajarjestys.json"
        )
        lesson = json.loads(lesson_path.read_text(encoding="utf-8"))
        jsonschema.validate(instance=lesson, schema=lesson_schema)


if __name__ == "__main__":
    unittest.main()
