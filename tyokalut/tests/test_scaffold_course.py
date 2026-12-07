"""Testit scaffold_course.py-työkalulle.

Testit ajetaan väliaikaisessa kansiossa, joten ne eivät kosketa oikeaa repoa.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scaffold_course.py"


class ScaffoldCourseTest(unittest.TestCase):
    """Varmistaa, että kurssin runko syntyy ja pysyy idempotenttina."""

    def run_tool(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja työkalu väliaikaisessa juuressa."""
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        command = [sys.executable, str(SCRIPT), "--root", str(root), *args]
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            check=False,
        )

    def test_creates_course_skeleton(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_tool(root, "--id", "test-course", "--title", "Testikurssi")

            self.assertEqual(result.returncode, 0, result.stderr)

            expected = [
                "docs/kurssit/test-course/index.md",
                "docs/kurssit/test-course/todo.md",
                "docs/kurssit/test-course/suunnitelma.md",
                "docs/kurssit/test-course/lahteet.md",
                "docs/kurssit/test-course/hyvaksynta.md",
                "docs/kurssit/test-course/paatokset.md",
                "docs/kurssit/test-course/luonnos/index.md",
                "docs/kurssit/test-course/luonnos/en/.gitkeep",
                "tuotanto/kurssit/test-course/tuotanto.json",
                "tuotanto/kurssit/test-course/lahteet/lahderekisteri.json",
                "tuotanto/kurssit/test-course/lahteet/urlit.txt",
                "tuotanto/kurssit/test-course/lahteet/alkuperaiset/.gitkeep",
                "tuotanto/kurssit/test-course/sisalto/fi/.gitkeep",
            ]
            for relative in expected:
                self.assertTrue((root / relative).is_file(), relative)

            manifest = json.loads(
                (root / "tuotanto/kurssit/test-course/tuotanto.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["course_id"], "test-course")
            self.assertEqual(manifest["status"], "luonnos")
            self.assertEqual(manifest["languages"], ["fi", "en"])
            self.assertEqual(manifest["titles"], {"fi": "Testikurssi"})
            self.assertEqual(manifest["descriptions"], {})
            self.assertEqual(manifest["modules"], [])

            registry = json.loads(
                (root / "tuotanto/kurssit/test-course/lahteet/lahderekisteri.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(registry["sources"], [])

    def test_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = self.run_tool(root, "--id", "test-course", "--title", "Testikurssi")
            self.assertEqual(first.returncode, 0, first.stderr)

            index_path = root / "docs/kurssit/test-course/index.md"
            before = index_path.read_text(encoding="utf-8")

            second = self.run_tool(root, "--id", "test-course", "--title", "Testikurssi")
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(index_path.read_text(encoding="utf-8"), before)
            self.assertIn("Säilytetty", second.stdout)
            self.assertIn("Luotu:     0", second.stdout)

    def test_force_overwrites_changed_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(
                self.run_tool(root, "--id", "test-course", "--title", "Testikurssi").returncode,
                0,
            )

            index_path = root / "docs/kurssit/test-course/index.md"
            index_path.write_text("muokattu\n", encoding="utf-8")

            forced = self.run_tool(
                root, "--id", "test-course", "--title", "Testikurssi", "--force"
            )
            self.assertEqual(forced.returncode, 0, forced.stderr)
            self.assertIn("# Testikurssi", index_path.read_text(encoding="utf-8"))

    def test_rejects_invalid_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_tool(Path(tmp), "--id", "Ei Sallittu!", "--title", "Testi")
            self.assertEqual(result.returncode, 2)
            self.assertIn("Virhe", result.stderr)

    def test_derives_task_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_tool(root, "--id", "fast-english-b1-c2", "--title", "Fast English")
            self.assertEqual(result.returncode, 0, result.stderr)
            todo = (root / "docs/kurssit/fast-english-b1-c2/todo.md").read_text(encoding="utf-8")
            self.assertIn("| FEC-001 |", todo)

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_tool(
                root, "--id", "test-course", "--title", "Testikurssi", "--dry-run"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("DRY RUN", result.stdout)
            self.assertFalse((root / "docs").exists())


if __name__ == "__main__":
    unittest.main()
