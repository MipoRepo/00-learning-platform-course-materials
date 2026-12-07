"""Testit export_course.py-työkalulle.

Testit rakentavat väliaikaisen hub-repon golden-fixturesta ja app-repon,
johon vienti kohdistuu. Build ja export ajetaan aliprosesseina, jotta
komentorivi, tiedostopolut ja git-toiminnot tulevat testatuiksi oikeasti.
Testit eivät käytä verkkoa eivätkä oikeaa gh-työkalua.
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

SCRIPT = Path(__file__).resolve().parents[1] / "export_course.py"
BUILD_SCRIPT = Path(__file__).resolve().parents[1] / "build_course_json.py"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "build_course_json"
COURSE = "golden-course"
MODULE = "01-perusrakenteet"
LESSON = "01-01-sanajarjestys"


class ExportCourseTest(unittest.TestCase):
    """Varmistaa viennin, raportin, tarkistuksen ja virhetilat."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root = self.base / "hub"
        shutil.copytree(
            FIXTURE,
            self.root,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("expected"),
        )
        self.app = self.base / "app"
        (self.app / "content-modules" / COURSE).mkdir(parents=True)
        self.prod = self.root / "tuotanto" / "kurssit" / COURSE
        self.docs = self.root / "docs" / "kurssit" / COURSE
        self.build()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    # --- FIXTURET ---

    def env(self) -> dict[str, str]:
        """Palauta aliprosessien ympäristö."""
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        return env

    def run_python(self, script: Path, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja Python-työkalu aliprosessina."""
        return subprocess.run(
            [sys.executable, str(script), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=self.env(),
            check=False,
        )

    def build(self) -> None:
        """Rakenna lähde-JSON golden-fixturesta."""
        result = self.run_python(BUILD_SCRIPT, "--root", str(self.root), "--course", COURSE)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def run_export(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja vienti väliaikaisilla juurilla."""
        return self.run_python(
            SCRIPT,
            "--root",
            str(self.root),
            "--course",
            COURSE,
            "--app-root",
            str(self.app),
            *args,
        )

    def metadata(self) -> dict:
        """Lue tuotanto.json."""
        return json.loads((self.prod / "tuotanto.json").read_text(encoding="utf-8"))

    def write_metadata(self, data: dict) -> None:
        """Kirjoita tuotanto.json."""
        (self.prod / "tuotanto.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    def update_metadata(self, **changes: object) -> None:
        """Päivitä tuotanto.jsonin kenttiä."""
        data = self.metadata()
        data.update(changes)
        self.write_metadata(data)

    def destination(self, relative: str) -> Path:
        """Palauta app-repon kohdetiedoston polku."""
        return self.app / "content-modules" / COURSE / relative

    def source(self, relative: str) -> Path:
        """Palauta hubin lähdetiedoston polku."""
        return self.prod / "sisalto" / relative

    def report_path(self) -> Path:
        """Palauta vientiraportin polku."""
        return self.prod / "vienti" / "export.json"

    def read_report(self) -> dict:
        """Lue vientiraportti."""
        return json.loads(self.report_path().read_text(encoding="utf-8"))

    # --- VIENTI ---

    def test_exports_all_generated_files_byte_for_byte(self) -> None:
        result = self.run_export()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for relative in ("course.json", f"fi/{MODULE}/{LESSON}.json", f"en/{MODULE}/{LESSON}.json"):
            self.assertTrue(self.destination(relative).is_file(), relative)
            self.assertEqual(
                self.destination(relative).read_bytes(),
                self.source(relative).read_bytes(),
                relative,
            )

    def test_export_report_contains_plan_fields(self) -> None:
        result = self.run_export("--exported-at", "2026-12-07T00:00:00Z")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = self.read_report()
        for key in (
            "course_id",
            "version",
            "schema_version",
            "source_commit",
            "exported_at",
            "approved_by",
            "app_repo_commit",
        ):
            self.assertIn(key, report)
        self.assertEqual(report["course_id"], COURSE)
        self.assertEqual(report["version"], "1.0.0")
        self.assertEqual(report["schema_version"], "0.1.0")
        self.assertEqual(report["exported_at"], "2026-12-07T00:00:00Z")
        self.assertEqual(report["approved_by"], "MP")
        self.assertEqual(report["app_content_path"], f"content-modules/{COURSE}")
        self.assertEqual(report["files"], sorted(report["files"]))
        self.assertIn("fi/01-perusrakenteet/01-01-sanajarjestys.json", report["files"])

    def test_report_contains_no_absolute_paths(self) -> None:
        self.run_export()

        text = self.report_path().read_text(encoding="utf-8")
        self.assertNotIn(str(self.base), text)
        self.assertNotIn("C:\\", text)
        self.assertNotIn("/Users/", text)
        self.assertNotIn("/home/", text)

    def test_second_export_is_noop_and_keeps_report(self) -> None:
        first = self.run_export("--exported-at", "2026-12-07T00:00:00Z")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        before = self.report_path().read_bytes()

        second = self.run_export("--exported-at", "2026-12-07T00:00:00Z")

        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("Ei muutoksia", second.stdout)
        self.assertEqual(self.report_path().read_bytes(), before)

    def test_stale_json_is_pruned_but_other_files_are_kept(self) -> None:
        stale = self.destination(f"fi/{MODULE}/09-99-vanha.json")
        stale.parent.mkdir(parents=True, exist_ok=True)
        stale.write_text("{}\n", encoding="utf-8")
        keep = self.destination("fi/muistiinpanot.txt")
        keep.write_text("säilyy\n", encoding="utf-8")

        result = self.run_export()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Poistetaan", result.stdout)
        self.assertFalse(stale.exists())
        self.assertTrue(keep.is_file())

    def test_dry_run_does_not_write(self) -> None:
        result = self.run_export("--dry-run")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("DRY RUN", result.stdout)
        self.assertFalse(self.destination("course.json").exists())
        self.assertFalse(self.report_path().exists())

    def test_default_content_path_when_app_metadata_is_missing(self) -> None:
        data = self.metadata()
        data.pop("app", None)
        self.write_metadata(data)

        result = self.run_export()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.app / "content-modules" / COURSE / "course.json").is_file())
        self.assertEqual(self.read_report()["app_content_path"], f"content-modules/{COURSE}")

    def test_custom_app_content_path_and_repo_are_used(self) -> None:
        data = self.metadata()
        data["app"] = {
            "repo": "MipoRepo/learning-platform-app",
            "content_path": "content-modules/custom-dir",
        }
        self.write_metadata(data)

        result = self.run_export()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.app / "content-modules" / "custom-dir" / "course.json").is_file())
        report = self.read_report()
        self.assertEqual(report["app_content_path"], "content-modules/custom-dir")
        self.assertEqual(report["app_repo"], "MipoRepo/learning-platform-app")

    # --- CHECK ---

    def test_check_fails_before_export(self) -> None:
        result = self.run_export("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("vanhentunut", result.stderr)
        self.assertIn("päivitettävä", result.stderr)
        self.assertFalse(self.destination("course.json").exists())
        self.assertFalse(self.report_path().exists())

    def test_check_passes_after_export(self) -> None:
        exported = self.run_export()
        self.assertEqual(exported.returncode, 0, exported.stdout + exported.stderr)

        result = self.run_export("--check")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ajan tasalla", result.stdout)

    def test_check_detects_changed_destination_file(self) -> None:
        self.run_export()
        path = self.destination(f"fi/{MODULE}/{LESSON}.json")
        path.write_text("{}\n", encoding="utf-8")

        result = self.run_export("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("päivitettävä", result.stderr)

    def test_check_detects_stale_json(self) -> None:
        self.run_export()
        stale = self.destination(f"fi/{MODULE}/09-99-vanha.json")
        stale.write_text("{}\n", encoding="utf-8")

        result = self.run_export("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("poistettava", result.stderr)

    def test_check_detects_missing_report(self) -> None:
        self.run_export()
        self.report_path().unlink()

        result = self.run_export("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("export.json", result.stderr)

    def test_check_ignores_exported_at_difference(self) -> None:
        self.run_export("--exported-at", "2026-12-07T00:00:00Z")
        report = self.read_report()
        report["exported_at"] = "2027-01-01T00:00:00Z"
        self.report_path().write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

        result = self.run_export("--check")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    # --- HYVÄKSYNTÄ JA METADATA ---

    def test_unapproved_course_is_rejected_without_writes(self) -> None:
        self.update_metadata(status="luonnos", approved_by=None, approved_commit=None)

        result = self.run_export()

        self.assertEqual(result.returncode, 1)
        self.assertIn("hyväksytty", result.stdout)
        self.assertFalse(self.destination("course.json").exists())
        self.assertFalse(self.report_path().exists())

    def test_missing_approved_by_is_rejected(self) -> None:
        self.update_metadata(approved_by=None)

        result = self.run_export()

        self.assertEqual(result.returncode, 1)
        self.assertIn("approved_by", result.stdout)

    def test_missing_version_metadata_is_rejected(self) -> None:
        self.update_metadata(version=None)

        result = self.run_export()

        self.assertEqual(result.returncode, 1)
        self.assertIn("version", result.stdout)

    def test_invalid_exported_at_is_rejected(self) -> None:
        result = self.run_export("--exported-at", "7.12.2026")

        self.assertEqual(result.returncode, 2)
        self.assertIn("YYYY-MM-DDTHH:MM:SSZ", result.stderr)

    def test_unsafe_content_path_is_rejected(self) -> None:
        data = self.metadata()
        data["app"] = {"repo": "MipoRepo/learning-platform-app", "content_path": "../ulkona"}
        self.write_metadata(data)

        result = self.run_export()

        self.assertEqual(result.returncode, 1)
        self.assertIn("ei ole turvallinen", result.stdout)
        self.assertFalse((self.app / "ulkona").exists())

    # --- LÄHDEAINEISTON VIRHETILAT ---

    def test_missing_generated_json_is_rejected(self) -> None:
        (self.prod / "sisalto" / "course.json").unlink()

        result = self.run_export()

        self.assertEqual(result.returncode, 2)
        self.assertIn("build_course_json.py", result.stderr)
        self.assertFalse(self.destination("course.json").exists())

    def test_invalid_generated_json_is_rejected(self) -> None:
        path = self.source(f"fi/{MODULE}/{LESSON}.json")
        path.write_text("{}\n", encoding="utf-8")

        result = self.run_export()

        self.assertEqual(result.returncode, 1)
        self.assertFalse(self.destination("course.json").exists())

    def test_missing_app_root_exits_2(self) -> None:
        result = self.run_python(
            SCRIPT,
            "--root",
            str(self.root),
            "--course",
            COURSE,
            "--app-root",
            str(self.base / "olematon"),
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("App-repon juurikansiota ei löytynyt", result.stderr)

    # --- BRANCH JA COMMIT ---

    def init_git(self) -> None:
        """Alusta app-repo git-repoksi ja aseta identiteetti."""
        subprocess.run(
            ["git", "init", "-q"],
            cwd=str(self.app),
            env=self.env(),
            check=True,
            capture_output=True,
        )
        for key, value in (("user.name", "Testi Tekijä"), ("user.email", "testi@example.invalid")):
            subprocess.run(
                ["git", "config", key, value],
                cwd=str(self.app),
                env=self.env(),
                check=True,
                capture_output=True,
            )

    def git_head(self) -> str:
        """Palauta app-repon HEAD."""
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(self.app),
            env=self.env(),
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return result.stdout.strip()

    def git_branch(self) -> str:
        """Palauttaa app-repon nykyisen branchin."""
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=str(self.app),
            env=self.env(),
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return result.stdout.strip()

    def test_branch_creates_commit_and_records_commit_in_report(self) -> None:
        self.init_git()

        result = self.run_export("--branch", "vie/golden-course")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.git_branch(), "vie/golden-course")
        head = self.git_head()
        self.assertEqual(self.read_report()["app_repo_commit"], head)
        tracked = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", "HEAD"],
            cwd=str(self.app),
            env=self.env(),
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout
        self.assertIn(f"content-modules/{COURSE}/course.json", tracked)

    def test_second_branch_export_does_not_create_empty_commit(self) -> None:
        self.init_git()
        first = self.run_export("--branch", "vie/golden-course")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        head = self.git_head()

        second = self.run_export("--branch", "vie/golden-course")

        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("Ei committoitavia muutoksia", second.stdout)
        self.assertEqual(self.git_head(), head)

    def test_push_without_branch_is_rejected(self) -> None:
        result = self.run_export("--push")

        self.assertEqual(result.returncode, 2)
        self.assertIn("--branch", result.stderr)

    def test_pr_without_branch_is_rejected(self) -> None:
        result = self.run_export("--pr")

        self.assertEqual(result.returncode, 2)
        self.assertIn("--branch", result.stderr)


if __name__ == "__main__":
    unittest.main()
